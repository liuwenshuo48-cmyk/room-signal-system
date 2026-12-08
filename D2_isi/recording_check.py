"""复核 C 归档的声学录音并生成 D2 实测对照表。

在仓库根目录运行 python -m D2_isi.recording_check。
默认使用约 50% 音量下 0.3 m 和 2 m 的原批次录音。输出 D2 的 CSV。
"""

import argparse
import csv
import json
from pathlib import Path

from C_modem.field_trials import evaluate_payload, file_digest, load_standard_wav
from C_modem.sync import DETECTION_THRESHOLD, receive_packet
from common.constants import FS


ROOT = Path(__file__).resolve().parents[1]
RECORDINGS = ROOT / "data" / "raw" / "C"
REFERENCE = ROOT / "materials" / "C" / "06_tools" / "tx" / "1204_C_OUC_v1.json"
DEFAULT_RECORDINGS = ("1204_C_d03_v2.wav", "1204_C_d20_v1.wav")
OUTPUT_DIR = ROOT / "materials" / "D2" / "05_recording_check"


def review_recordings(recording_names: list[str] | tuple[str, ...]) -> list[dict]:
    with (RECORDINGS / "recordings_manifest.csv").open(encoding="utf-8-sig", newline="") as source:
        manifest = {row["wav"]: row for row in csv.DictReader(source)}
    reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
    if reference.get("schema") != "C_tx_v1" or reference.get("fs_hz") != FS:
        raise ValueError("Unsupported C transmission manifest.")
    if file_digest(REFERENCE.with_suffix(".wav")) != reference["wav_sha256"]:
        raise ValueError("The archived transmit WAV does not match its reference digest.")
    reference_digest = file_digest(REFERENCE)
    fc, baud, expected_text = reference["carrier_hz"], reference["baud"], reference["text"]

    rows = []
    for name in recording_names:
        if name not in manifest:
            raise ValueError(f"{name} is not registered in C's recording manifest.")
        source = manifest[name]
        path = RECORDINGS / name
        digest = file_digest(path)
        if digest != source["sha256"]:
            raise ValueError(f"{name} does not match its archived SHA-256 digest.")

        signal = load_standard_wav(path)
        receiver = receive_packet(signal, fc, baud, diagnostics=True)
        payload = evaluate_payload(receiver, expected_text)
        sync_word_ok = receiver.get("diagnostics", {}).get("sync_word_ok")
        preamble_start = receiver["preamble_start_sample"]
        crc_status = "passed" if receiver["ok"] else "not_reached"
        if receiver["reason"] == "frame CRC failed":
            crc_status = "failed"
        rows.append({
            "recording": name,
            "recording_sha256": digest,
            "reference_sha256": reference_digest,
            "batch": source["batch"],
            "room": source["room"],
            "reported_distance_m": source["distance_m"],
            "estimated_volume_percent": source["volume_percent_estimate"],
            "distance_status": source["distance_status"],
            "fs_hz": FS,
            "carrier_hz": fc,
            "baud": baud,
            "duration_s": signal.size / FS,
            "preamble_score": receiver["detection_score"],
            "preamble_threshold": DETECTION_THRESHOLD,
            "preamble_detected": preamble_start is not None,
            "preamble_start_sample": preamble_start,
            "frame_start_sample": receiver["frame_start_sample"],
            "sync_word_status": {True: "matched", False: "mismatch", None: "not_reached"}[sync_word_ok],
            "phase_deg": receiver["phase_deg"],
            "crc_status": crc_status,
            "decoded_text": receiver["text"],
            "expected_text": expected_text,
            "bit_errors": payload["payload_bit_errors"],
            "bits_compared": payload["payload_bits_compared"],
            "payload_ber": payload["payload_ber"],
            "receiver_reason": receiver["reason"],
            "ber_reason": payload["ber_reason"],
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recordings", nargs="+", default=DEFAULT_RECORDINGS,
                        help="WAV filenames registered in C's recording manifest")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    rows = review_recordings(args.recordings)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "result_D2_recording_check_v1.csv").open(
        "w", encoding="utf-8", newline="",
    ) as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        ber = row["payload_ber"]
        ber_text = f"{ber:.2%} ({row['bit_errors']}/{row['bits_compared']})" if ber is not None else "unavailable"
        print(f"{row['recording']} | CRC={row['crc_status']} | "
              f"decoded={row['decoded_text']!r} | payload BER={ber_text} | {row['receiver_reason']}")


if __name__ == "__main__":
    main()
