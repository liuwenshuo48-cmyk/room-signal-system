r"""接收端：标准WAV解码、参考载荷BER、每次试验账本与分组汇总。

运行：.venv\Scripts\python.exe -m C_modem.rx 录音.wav --reference 发送参考.json
输出：C_modem/results/field_trials/中的唯一JSON及重建CSV/summary.json。
"""

import argparse
import json
from pathlib import Path

import numpy as np

from common.constants import FS, FC1, BAUD
from C_modem.sync import receive_packet
from C_modem.field_trials import (TRIALS, evaluate_payload, file_digest, load_standard_wav,
                                  new_id, rebuild_index, write_json)


def analyze_file(path, reference=None, fc=None, baud=None, *, source="file_unverified",
                 distance_m=None, volume_percent=None, room="unknown", phone="unknown",
                 microphone=None, directory=TRIALS):
    """参考文字仅传给事后evaluate_payload，不参与接收或硬判决。"""
    path = Path(path).resolve()
    expected, reference_digest = None, None
    if reference is not None:
        reference = Path(reference).resolve()
        manifest = json.loads(reference.read_text(encoding="utf-8"))
        if manifest.get("schema") != "C_tx_v1" or manifest.get("fs_hz") != FS:
            raise ValueError("Unsupported transmission reference or sample rate")
        for supplied, key in ((fc, "carrier_hz"), (baud, "baud")):
            if supplied is not None and supplied != manifest[key]:
                raise ValueError(f"Receiver {key} does not match transmission reference")
        fc, baud, expected = manifest["carrier_hz"], manifest["baud"], manifest["text"]
        reference_digest = file_digest(reference)
    fc = FC1 if fc is None else fc
    baud = BAUD if baud is None else baud
    signal = load_standard_wav(path)
    capture = {}
    sidecar = path.with_suffix(".json")
    if sidecar.exists():
        candidate = json.loads(sidecar.read_text(encoding="utf-8"))
        if candidate.get("schema") == "C_capture_v1":
            capture = candidate
    receiver = receive_packet(signal, fc, baud, diagnostics=True)
    stats = evaluate_payload(receiver, expected)
    trial_id = new_id("rx")
    row = dict(trial_id=trial_id, source=source, input_file=str(path),
               reference_digest=reference_digest, carrier_hz=fc, baud=baud,
               distance_m=distance_m, volume_percent=volume_percent, room=room, phone=phone,
               microphone=microphone or capture.get("device_name", "unknown"),
               duration_s=signal.size / FS, peak=float(np.max(np.abs(signal), initial=0)),
               near_full_scale_fraction=float(np.mean(np.abs(signal) >= 0.999)) if signal.size else 0.0,
               input_overflow=capture.get("input_overflow"),
               crc_ok=receiver["ok"], reason=receiver["reason"], **stats)
    result = dict(schema="C_field_rx_v1", trial=row, receiver=receiver,
                  input_sha256=file_digest(path), reference_file=str(reference) if reference else None,
                  recording_metadata=capture)
    output = Path(directory) / f"{trial_id}_rx.json"
    write_json(output, result)
    rebuild_index(directory)
    return result, output


def main():
    parser = argparse.ArgumentParser(description="Decode one WAV and log CRC, conditional payload BER and trial metadata")
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--reference", type=Path, help="JSON created by C_modem.tx; used for post-decode evaluation")
    parser.add_argument("--fc", type=float)
    parser.add_argument("--baud", type=float)
    parser.add_argument("--source", choices=("synthetic", "acoustic", "file_unverified"), default="file_unverified")
    parser.add_argument("--distance-m", type=float)
    parser.add_argument("--volume-percent", type=float)
    parser.add_argument("--room", default="unknown")
    parser.add_argument("--phone", default="unknown")
    parser.add_argument("--microphone")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.summary:
        print(json.dumps(rebuild_index(), indent=2, ensure_ascii=True))
        return
    if args.input is None:
        parser.error("Provide an input WAV, or use --summary")
    if args.distance_m is not None and (not np.isfinite(args.distance_m) or args.distance_m < 0):
        parser.error("Distance must be finite and nonnegative")
    if args.volume_percent is not None and not 0 <= args.volume_percent <= 100:
        parser.error("Volume must be between 0 and 100")
    try:
        result, output = analyze_file(args.input, args.reference, args.fc, args.baud,
                                      source=args.source, distance_m=args.distance_m,
                                      volume_percent=args.volume_percent, room=args.room,
                                      phone=args.phone, microphone=args.microphone)
    except (ValueError, OSError, RuntimeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(dict(result_file=str(output), trial=result["trial"],
                         recovered_text=result["receiver"]["text"]), indent=2, ensure_ascii=True))
    if not result["receiver"]["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
