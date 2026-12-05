r"""用途：验证自动起点/相位同步、噪声条件及错误录音拒绝。

运行：.venv\Scripts\python.exe -W error -m C_modem.check_sync
输出：materials/C/03_sync/sync_cases.csv及sync_checks.json。
"""

import csv
import json
from pathlib import Path

import numpy as np

from common.constants import BAUD, FC1, FC2, FRAME_SILENCE, FS, PREAMBLE_DURATION, SYNC_WORD, LENGTH_BITS
from C_modem.sync import make_packet, receive_packet
from C_modem.sync_demo import SEED, simulate_recording


def main():
    rng = np.random.default_rng(SEED)
    text = "同步 OK!"
    rows = []
    offset = round((PREAMBLE_DURATION + FRAME_SILENCE) * FS)
    for fc in (FC1, FC2):
        packet = make_packet(text, fc=fc)
        for delay in (0, 1, 6577):
            for phase in (0, 45, 90, 180, 270):
                for snr in (None, 0, 10):
                    gain = float(rng.uniform(0.1, 0.8))
                    recording = simulate_recording(packet, delay, phase, snr, gain, rng)
                    result = receive_packet(recording, fc=fc)
                    found = result["frame_start_sample"]
                    timing_error = found - delay - offset if found is not None else None
                    estimated_phase = result["phase_deg"]
                    phase_error = None
                    if estimated_phase is not None:
                        expected = phase + 360 * fc * timing_error / FS
                        phase_error = (estimated_phase - expected + 180) % 360 - 180
                    rows.append(dict(carrier_hz=fc, delay_samples=delay, phase_deg=phase,
                                     packet_snr_db="no_noise" if snr is None else snr,
                                     gain=gain, crc_ok=result["ok"],
                                     text_matches=result["text"] == text,
                                     timing_error_samples=timing_error,
                                     phase_error_deg=phase_error,
                                     detection_score=result["detection_score"], reason=result["reason"]))

    packet = make_packet(text)
    sps = FS // BAUD
    corrupt_crc = packet.copy()
    payload_start = offset + (len(SYNC_WORD) + LENGTH_BITS) * sps
    corrupt_crc[payload_start:payload_start + sps] *= -1
    corrupt_sync = packet.copy()
    corrupt_sync[offset:offset + sps] *= -1
    negatives = {
        "silence": np.zeros(packet.size),
        "noise_only": rng.normal(0, 0.2, packet.size),
        "short_recording": packet[:100],
        "preamble_only": packet[:offset],
        "truncated_payload": packet[:-sps // 2],
        "bad_payload_crc": corrupt_crc,
        "bad_sync_word": corrupt_sync,
    }
    negative_results = []
    for name, recording in negatives.items():
        result = receive_packet(recording)
        negative_results.append(dict(case=name, rejected=not result["ok"],
                                     no_text=result["text"] == "", reason=result["reason"]))
    empty_result = receive_packet(make_packet(""))
    empty_ok = empty_result["ok"] and empty_result["text"] == ""
    invalid_input_checks = 0
    for invalid in (np.array([[0.0]]), np.array([np.nan])):
        try:
            receive_packet(invalid)
        except ValueError:
            invalid_input_checks += 1

    output = Path(__file__).resolve().parents[1] / "materials" / "C" / "03_sync"
    output.mkdir(parents=True, exist_ok=True)
    with (output / "sync_cases.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(row["crc_ok"] and row["text_matches"] for row in rows)
    summary = dict(seed=SEED, positive_cases=len(rows), positive_passed=passed,
                   max_abs_timing_error_samples=max(abs(row["timing_error_samples"])
                                                     for row in rows if row["timing_error_samples"] is not None),
                   max_abs_phase_error_deg=max(abs(row["phase_error_deg"])
                                               for row in rows if row["phase_error_deg"] is not None),
                   negative_cases=negative_results, empty_payload_ok=empty_ok,
                   invalid_inputs_rejected=invalid_input_checks,
                   scope="Predeclared synthetic grid: 2 carriers x 3 delays x 5 phases x 3 SNR settings")
    (output / "sync_checks.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=True))
    assert passed == len(rows), "Some predefined cases failed; inspect CSV, do not omit them"
    assert all(row["rejected"] and row["no_text"] for row in negative_results)
    assert empty_ok and invalid_input_checks == 2
    print("PASS: all synchronization grid cases and rejection checks")


if __name__ == "__main__":
    main()
