"""Local HTTP/decoder checks using synthetic and archived audio; never opens a mic."""
import json
from pathlib import Path
import tempfile
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from urllib.parse import quote

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from C_modem.live_demo_server import ROOT, Handler, create_server


def main():
    parent = ROOT.parent / "work/live_demo_v5_check"
    parent.mkdir(parents=True, exist_ok=True)
    Handler.log_message = lambda *args: None
    with tempfile.TemporaryDirectory(dir=parent, prefix="http-test-") as tmp:
        server = create_server(0, Path(tmp))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        def call(path, data=None, headers=None):
            req = Request(origin + path, data=data, headers=headers or {})
            try:
                with urlopen(req, timeout=15) as response:
                    return response.status, response.read(), dict(response.headers)
            except HTTPError as error:
                return error.code, error.read(), dict(error.headers)
        try:
            status, body, headers = call("/api/status")
            assert status == 200 and "Access-Control-Allow-Origin" not in headers
            token = json.loads(body)["token"]
            checks = []
            samples = [
                ("clean_tx", ROOT / "materials/C/06_tools/tx/1204_C_OUC_v1.wav", "single", True),
                ("archived_C_success", ROOT / "data/raw/C/1204_C_d03_v2.wav", "single", True),
                ("archived_C_failure", ROOT / "data/raw/C/1204_C_d20_v1.wav", "single", False),
                ("archived_D1_dual", ROOT / "materials/D1/01_双路频分复用_v3/field/trial2.wav", "dual", True),
            ]
            for name, path, mode, expected in samples:
                wave, fs = sf.read(path)
                code, response, _ = call("/api/decode", wave.astype("<f4").tobytes(),
                    {"Content-Type": "application/octet-stream", "Origin": origin,
                     "X-Demo-Token": token, "X-Sample-Rate": str(fs), "X-Receiver-Mode": mode,
                     "X-Capture-Metadata": quote(json.dumps({"test_source": name}))})
                assert code == 200, response
                result = json.loads(response)
                assert result["all_crc_pass"] is expected, result
                assert not result["physical_air_path_independently_verified"]
                if expected:
                    assert [r["text"] for r in result["channels"]] == (["OUC"] if mode == "single" else ["OUC", "HELLO"])
                else:
                    assert not result["channels"][0]["text"]
                saved, saved_fs = sf.read(Path(tmp) / (result["id"] + ".wav"))
                assert saved_fs == 48000 and saved.ndim == 1
                assert call(result["wav_url"])[0] == call(result["json_url"])[0] == 200
                checks.append(dict(name=name, status=result["all_crc_pass"], text=[r["text"] for r in result["channels"]]))
                if name == "archived_C_success":
                    (parent / "api_result_fixture.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
            wave, fs = sf.read(samples[0][1]);at_44100 = resample_poly(wave, 147, 160)
            h = {"X-Demo-Token": token, "X-Sample-Rate": "44100", "X-Receiver-Mode": "single"}
            code, response, _ = call("/api/decode", at_44100.astype("<f4").tobytes(), h)
            result = json.loads(response)
            assert code == 200 and result["resampled"] and result["all_crc_pass"], result
            # Invalid captures and access checks must not create a successful result.
            assert call("/api/decode", b"x", {"X-Sample-Rate": "48000"})[0] == 403
            assert call("/api/status", headers={"Origin": "https://unrelated.invalid"})[0] == 403
            assert call("/api/status", headers={"Host": "unrelated.invalid"})[0] == 403
            h["X-Sample-Rate"] = "48000"
            bad = np.zeros(48000, dtype="<f4");bad[0] = np.nan
            assert call("/api/decode", bad.tobytes(), h)[0] == 400
            assert call("/api/decode", np.zeros(100, dtype="<f4").tobytes(), h)[0] == 400
            assert call("/api/capture/../../private.json")[0] == 404
            assert call("/")[0] == call("/assets/capture-worklet.js")[0] == 200
            report = dict(decoder_cases=checks, resampling_44100_to_48000=True,
                          origin_host_and_token_checks=True, invalid_audio_rejected=True,
                          microphone_opened=False, captures_saved_to_user_output=False)
            (parent / "server_checks.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            print("PASS: clean TX, archived single success/failure, dual success, resampling, saved WAV/JSON, access and invalid-input checks; no mic used")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    main()
