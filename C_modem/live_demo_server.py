"""Loopback-only server for browser microphone capture and real packet decoding."""
import argparse
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from math import gcd
from pathlib import Path
import re
import secrets
import sys
import tempfile
from urllib.parse import unquote, urlsplit
import uuid
import webbrowser

import numpy as np
from scipy.signal import resample_poly

from C_modem.field_trials import load_standard_wav, save_pcm16
from C_modem.sync import receive_packet
from common.constants import BAUD, FC1, FC2, FS


APP_VERSION = "5.0.0"
FROZEN = bool(getattr(sys, "frozen", False))
ROOT = Path(sys._MEIPASS) if FROZEN else Path(__file__).resolve().parents[1]
SITE = ROOT / "demo/Room_Signal_Project_v5"
OUTPUT = (Path("E:/信号与系统/outputs/C_live_demo") if Path("E:/").exists()
          else Path.home() / "Documents/RoomSignal/recordings") if FROZEN else ROOT.parent / "outputs/C_live_demo"
MAX_BYTES = 192000 * 31 * 4


def receive_dual(signal, fc):
    """D1's two-stage receiver, without importing its plotting/demo dependencies."""
    from common.fdm import bandpass
    from D1_fdm.fdm_v3.d1_sync import receive_packet as d1_receive
    wide = bandpass(signal, fc, 2300, 4)
    first = d1_receive(wide, fc)
    start = first["frame_start_sample"]
    if start is None:
        return first
    narrow = bandpass(signal, fc, 250, 4)
    wide[start:] = narrow[start:]
    return d1_receive(wide, fc)


def decode_capture(raw, sample_rate, mode, metadata, output):
    """Decode saved PCM16 audio, not expected text. No previous trial is overwritten."""
    if mode not in ("single", "dual"):
        raise ValueError("Unknown receiver mode")
    if not 8000 <= sample_rate <= 192000 or len(raw) % 4:
        raise ValueError("Invalid float32 capture format")
    signal = np.frombuffer(raw, dtype="<f4").astype(np.float64)
    seconds = signal.size / sample_rate
    if not 1 <= seconds <= 30.5 or not np.isfinite(signal).all():
        raise ValueError("Expected 1–30 seconds of finite mono samples")
    peak = float(np.max(np.abs(signal), initial=0))
    full_scale_fraction = float(np.mean(np.abs(signal) >= .999))
    if sample_rate != FS:
        factor = gcd(sample_rate, FS)
        signal = resample_poly(signal, FS // factor, sample_rate // factor)
    saved_input_peak = float(np.max(np.abs(signal), initial=0))
    pcm_clipped_fraction = float(np.mean(np.abs(signal) > 1))
    output.mkdir(parents=True, exist_ok=True)
    capture_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:12]
    wav = output / (capture_id + ".wav")
    save_pcm16(wav, np.clip(signal, -1, 1))
    saved = load_standard_wav(wav)
    capture = dict(id=capture_id, source="browser_audio_upload", mode=mode,
                   timestamp_utc=datetime.now(timezone.utc).isoformat(),
                   browser_sample_rate_hz=sample_rate, saved_sample_rate_hz=FS,
                   duration_s=seconds, input_peak=peak,
                   input_near_full_scale_fraction=full_scale_fraction,
                   resampled=sample_rate != FS, client_metadata=metadata,
                   pre_pcm_peak=saved_input_peak, pcm_clipped_fraction=pcm_clipped_fraction,
                   peak_normalization_applied=False,
                   physical_air_path_independently_verified=False,
                   decoder_input="Saved mono PCM16 WAV; no known payload supplied to receiver")
    # Save capture provenance before decoding so unexpected receiver errors also retain evidence.
    json_path = output / (capture_id + ".json")
    json_path.write_bytes((json.dumps(capture, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    if mode == "dual":
        results = [(fc, receive_dual(saved, fc)) for fc in (FC1, FC2)]
    else:
        results = [(FC1, receive_packet(saved, FC1, BAUD))]
    keys = ("ok", "text", "reason", "preamble_start_sample", "frame_start_sample", "phase_deg", "detection_score")
    capture["channels"] = [dict(fc_hz=fc, **{key: result.get(key) for key in keys}) for fc, result in results]
    capture["all_crc_pass"] = all(row["ok"] for row in capture["channels"])
    capture["wav_url"] = f"/api/capture/{capture_id}.wav"
    capture["json_url"] = f"/api/capture/{capture_id}.json"
    json_path.write_bytes((json.dumps(capture, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return capture


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def allowed_request(self):
        authority = self.headers.get("Host")
        allowed = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
        if authority not in allowed:
            self.send_error(403, "Unexpected host")
            return False
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + authority:
            self.send_error(403, "Cross-origin access denied")
            return False
        return True

    def json_reply(self, status, body):
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def list_directory(self, path):
        self.send_error(404)
        return None

    def do_GET(self):
        if not self.allowed_request():
            return
        route = urlsplit(self.path).path
        if route == "/api/status":
            self.json_reply(200, dict(ready=True, app="RoomSignal", version=APP_VERSION, sample_rate_hz=FS, baud=BAUD,
                                     token=self.server.session_token, capture_seconds=15,
                                     capture_directory=str(self.server.output),
                                     modes=["single", "dual"]))
        elif route.startswith("/api/capture/"):
            name = route.removeprefix("/api/capture/")
            if not re.fullmatch(r"\d{8}T\d{6}_[0-9a-f]{12}\.(wav|json)", name) or name.rsplit(".", 1)[0] not in self.server.captures:
                self.send_error(404)
                return
            file = self.server.output / name
            data = file.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav" if file.suffix == ".wav" else "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        else:
            super().do_GET()

    def do_POST(self):
        if not self.allowed_request():
            return
        if urlsplit(self.path).path != "/api/decode":
            self.send_error(404)
            return
        if not secrets.compare_digest(self.headers.get("X-Demo-Token", ""), self.server.session_token):
            self.send_error(403, "Session token required")
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BYTES:
                self.json_reply(413, dict(error="Capture is empty or too large"))
                return
            rate = int(self.headers.get("X-Sample-Rate", "0"))
            metadata = json.loads(unquote(self.headers.get("X-Capture-Metadata", "{}")))
            if not isinstance(metadata, dict):
                raise ValueError("Invalid metadata")
            raw = self.rfile.read(size)
            if len(raw) != size:
                raise ValueError("Incomplete capture upload")
            result = decode_capture(raw, rate, self.headers.get("X-Receiver-Mode", "single"), metadata, self.server.output)
            self.server.captures.add(result["id"])
            self.json_reply(200, result)
        except (ValueError, json.JSONDecodeError) as error:
            self.json_reply(400, dict(error=str(error)))
        except Exception:
            self.json_reply(500, dict(error="Receiver failed; any saved capture remains in the output folder"))


def create_server(port=8767, output=OUTPUT):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    server.session_token = secrets.token_urlsafe(24)
    server.output = Path(output)
    server.captures = set()
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--self-test", action="store_true", help="Check bundled WAVs/decoders without microphone or browser")
    parser.add_argument("--version", action="version", version=APP_VERSION)
    args = parser.parse_args()
    if not (SITE / "index.html").exists():
        parser.error("Build v5 first: python -m C_modem.build_live_v5")
    if args.self_test:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="selftest-", dir=args.output_dir) as temporary:
            tests = []
            for mode in ("single", "dual"):
                signal = load_standard_wav(SITE / f"assets/phone_tx_{mode}.wav")
                result = decode_capture(signal.astype("<f4").tobytes(), FS, mode,
                                        {"test_source": "bundled_transmit_WAV"}, Path(temporary))
                expected = ["OUC"] if mode == "single" else ["OUC", "HELLO"]
                if not result["all_crc_pass"] or [r["text"] for r in result["channels"]] != expected:
                    raise RuntimeError("Bundled decoder self-test failed")
                tests.append(dict(mode=mode, recovered=expected, ok=True))
        print(json.dumps(dict(version=APP_VERSION, frozen=FROZEN, tests=tests, microphone_used=False)))
        return
    try:
        server = create_server(args.port if args.port is not None else 8767, args.output_dir)
    except OSError:
        if args.port is not None:
            raise
        server = create_server(0, args.output_dir)
    with server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"Room Signal live receiver: {url}\nCapture output: {server.output}\nCtrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
