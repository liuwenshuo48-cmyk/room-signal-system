"""C实测辅助：版本命名、标准WAV、参考载荷评估与试验账本汇总。"""

from datetime import datetime, timedelta, timezone
import csv
import hashlib
import json
from pathlib import Path
import uuid

import numpy as np
import soundfile as sf

from common.constants import FS, LENGTH_BITS, SYNC_WORD
from common.modem import text_to_bits


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "materials" / "C" / "06_tools"
TRIALS = ROOT / "C_modem" / "results" / "field_trials"


def new_id(role):
    now = datetime.now(timezone(timedelta(hours=8)))
    return now.strftime("%Y%m%d_%H%M%S_%f") + f"_C_{role}_" + uuid.uuid4().hex[:6]


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_pcm16(path, signal):
    """仅处理已知FS的单声道数组；不转换采样率、不做隐式归一化。"""
    path = Path(path)
    signal = np.asarray(signal)
    if signal.ndim != 1 or not np.isfinite(signal).all() or np.max(np.abs(signal), initial=0) > 1:
        raise ValueError("Expected finite mono samples within [-1, 1]")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        sf.write(handle, signal, FS, format="WAV", subtype="PCM_16")


def load_standard_wav(path):
    info = sf.info(path)
    if info.format != "WAV" or info.samplerate != FS or info.channels != 1:
        raise ValueError("Expected 48000 Hz mono WAV; use the group's conversion tool first")
    signal, _ = sf.read(path, dtype="float64")
    if not np.isfinite(signal).all():
        raise ValueError("WAV contains nonfinite samples")
    return signal


def evaluate_payload(receiver, expected_text):
    stats = dict(reference_available=expected_text is not None, text_matches=None,
                 payload_bit_errors=None, payload_bits_compared=0,
                 payload_ber=None, ber_reason="no reference")
    if expected_text is None:
        return stats
    stats["text_matches"] = bool(receiver["ok"] and receiver["text"] == expected_text)
    expected = text_to_bits(expected_text)
    diagnostic = receiver.get("diagnostics", {})
    if not diagnostic.get("sync_word_ok", False):
        stats["ber_reason"] = "synchronization unavailable"
        return stats
    if expected.size == 0:
        stats["ber_reason"] = "empty reference payload"
        return stats
    bits = np.asarray(diagnostic["hard_bits"], dtype=np.int8)
    start = len(SYNC_WORD) + LENGTH_BITS
    if bits.size < start + expected.size:
        stats["ber_reason"] = "incomplete reference payload window"
        return stats
    errors = int(np.count_nonzero(bits[start:start + expected.size] != expected))
    stats.update(payload_bit_errors=errors, payload_bits_compared=int(expected.size),
                 payload_ber=errors / expected.size, ber_reason="reference-aligned payload; conditional on sync")
    return stats


def rebuild_index(directory=TRIALS):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    rows = []
    unique_trials = {}
    for path in sorted(directory.glob("*_rx.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") == "C_field_rx_v1":
            rows.append(value["trial"])
            row = value["trial"]
            # 同一音频重复解码属于重分析，不当作新的独立录音试次。
            key = (value.get("input_sha256", row["input_file"]), row["reference_digest"],
                   row["carrier_hz"], row["baud"], row["source"])
            unique_trials[key] = row  # 同一输入采用最近一次分析的条件记录。
    if rows:
        with (directory / "trials.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    groups = {}
    keys = ("source", "reference_digest", "carrier_hz", "baud", "distance_m",
            "volume_percent", "room", "phone", "microphone")
    for row in unique_trials.values():
        key = tuple(row[k] for k in keys)
        group = groups.setdefault(key, {**{k: row[k] for k in keys}, "trials": 0,
                                       "crc_passes": 0, "reference_trials": 0,
                                       "message_successes": 0, "ber_evaluable_trials": 0,
                                       "payload_bit_errors": 0, "payload_bits_compared": 0})
        group["trials"] += 1
        group["crc_passes"] += int(row["crc_ok"])
        group["reference_trials"] += int(row["reference_available"])
        group["message_successes"] += int(row["text_matches"] is True)
        if row["payload_ber"] is not None:
            group["ber_evaluable_trials"] += 1
            group["payload_bit_errors"] += row["payload_bit_errors"]
            group["payload_bits_compared"] += row["payload_bits_compared"]
    for group in groups.values():
        group["crc_pass_rate"] = group["crc_passes"] / group["trials"]
        group["reference_message_success_rate"] = (group["message_successes"] / group["reference_trials"]
                                                   if group["reference_trials"] else None)
        group["conditional_payload_ber"] = (group["payload_bit_errors"] / group["payload_bits_compared"]
                                             if group["payload_bits_compared"] else None)
        group["ber_unavailable_trials"] = group["trials"] - group["ber_evaluable_trials"]
    summary = dict(total_trials=len(unique_trials), decode_attempts=len(rows), groups=list(groups.values()),
                   note="Same input/reference/receiver/source is counted once using latest metadata. BER is conditional on sync and complete reference payload; CRC failures are not excluded")
    (directory / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary
