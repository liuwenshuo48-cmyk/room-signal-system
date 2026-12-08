"""One-case offline packet demo; English by default, optional Chinese and pauses."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from C_modem.joint_integration import MESSAGES, ROOT, receive
from C_modem.sync import make_packet
from common.constants import BAUD, FC1, FC2, FS
from common.fdm import fdm_mix
from common.sim import add_noise, apply_channel, equalize


def status(result, chinese):
    reasons = {"CRC passed": "CRC 通过", "sync word mismatch": "同步字不匹配",
               "no reliable preamble": "未检测到可靠前导", "frame CRC failed": "CRC 失败"}
    reason = reasons.get(result["reason"], result["reason"]) if chinese else result["reason"]
    return f"{result['text'] or '—'} | {reason}"


def compute_case(ir_path="default", snr_db=None, seed=20261208):
    """Return actual receiver results and three waveforms for CLI and GUI."""
    packaged = ROOT / "materials/D2/inputs/classroom_pos1_new_take1_aligned_ir.npy"
    ir_path = packaged if ir_path == "default" else ir_path
    if ir_path is None:
        ir, digest, name = np.array([1.0]), None, "unit"
    else:
        ir_path = Path(ir_path)
        digest = hashlib.sha256(ir_path.read_bytes()).hexdigest()
        if ir_path == packaged and digest != "339d8d42dd495464e2b4de60736ec8e3ff3cbbf8e7931a273497781960cc64ea":
            raise ValueError("The packaged classroom IR changed; review the input.")
        ir = np.load(ir_path, allow_pickle=False)
        name = ir_path.name
        if ir.ndim != 1 or np.iscomplexobj(ir) or not ir.size or not np.isfinite(ir).all() or not np.any(ir):
            raise ValueError("Expected a finite nonzero real IR sampled at 48 kHz.")
        archived = ROOT / "materials/C/12_joint_integration/results.json"
        if archived.exists():
            known = {x['name']: x['sha256'] for x in json.loads(archived.read_text(encoding='utf-8'))['measured_irs']}
            if ir_path.stem in known and known[ir_path.stem] != digest:
                raise ValueError("IR differs from the previously verified integration input.")
    packets = [make_packet(text, fc) for text, fc in zip(MESSAGES, (FC1, FC2))]
    mixed = np.pad(fdm_mix(packets), FS // 2)
    received = apply_channel(np.pad(mixed, (0, ir.size - 1)), ir)
    if snr_db is not None:
        if not np.isfinite(snr_db):
            raise ValueError("SNR must be finite, or None for no added noise.")
        received = add_noise(received, snr_db, np.random.default_rng(seed))
    before = [receive(received, fc) for fc in (FC1, FC2)]
    corrected = equalize(received, ir, eps=0.01)
    after = [receive(corrected, fc) for fc in (FC1, FC2)]
    data = dict(ir=name, ir_sha256=digest, fs_hz=FS, baud=BAUD,
                noise="none added" if snr_db is None else "AWGN", snr_db=snr_db, seed=seed,
                snr_definition="mean power of entire padded received dual-packet waveform",
                equalizer_eps=0.01,
                description="Offline channel simulation; equalizer knows exact IR",
                channels=[dict(fc_hz=fc, expected_text=text,
                               before={k: b[k] for k in ("ok", "text", "reason", "frame_start_sample", "detection_score")},
                               after={k: a[k] for k in ("ok", "text", "reason", "frame_start_sample", "detection_score")})
                          for fc, text, b, a in zip((FC1, FC2), MESSAGES, before, after)])
    return data, (mixed, received, corrected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("en", "zh-CN"), default="en")
    parser.add_argument("--step", action="store_true", help="Pause before showing each result")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "materials/C/13_joint_demo")
    args = parser.parse_args()
    chinese = args.lang == "zh-CN"
    data, _ = compute_case()
    before = [c["before"] for c in data["channels"]]
    after = [c["after"] for c in data["channels"]]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "demo_result.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    for zh in (False, True):
        lines = ["# 双路均衡演示" if zh else "# Dual-channel equalization demo", "",
                 "实测教室 IR 的离线仿真；不加额外噪声；均衡器精确已知 IR。不是现场空气实测。" if zh else
                 "Offline measured classroom-IR simulation; no added noise; exact known IR. Not a live over-air test.", "",
                 "48 kHz; 50 baud; 4/7 kHz; epsilon=0.01.", "",
                 "| 载波 | 发送文字 | 均衡前 | 均衡后 |" if zh else "| Carrier | Sent | Before | After |",
                 "|---|---|---|---|"]
        for fc, text, b, a in zip((FC1, FC2), MESSAGES, before, after):
            # A slash keeps the status separator inside the Markdown table cell.
            lines.append(f"| {fc} Hz | {text} | {status(b, zh).replace('|', '/')} | {status(a, zh).replace('|', '/')} |")
        lines += ["", "本例仅展示一组短消息，不能推断普遍成功率。完整条件和失败记录见 ../12_joint_integration/。" if zh else
                  "One short-message example does not establish general reliability. See ../12_joint_integration/ for the full conditions and failures.", ""]
        (args.output_dir / ("README.zh-CN.md" if zh else "README.md")).write_text("\n".join(lines), encoding="utf-8")

    print("\n双路离线均衡演示" if chinese else "\nDual-channel offline equalization demo")
    print("实测教室 IR；精确已知信道；无附加噪声；不是现场空气实测。" if chinese else
          "Measured classroom IR; exact known channel; no added noise; not a live over-air test.")
    print("48 kHz | 50 baud | 4000 Hz: OUC | 7000 Hz: HELLO | epsilon=0.01")
    for index, (label, results) in enumerate((("均衡前" if chinese else "BEFORE", before),
                                              ("均衡后" if chinese else "AFTER", after)), 1):
        if args.step:
            input(f"\n按回车显示{label}结果……" if chinese else f"\nPress Enter to show {label} results...")
        print(f"\n{index}. {label}")
        for fc, result in zip((FC1, FC2), results):
            print(f"  {fc} Hz: {status(result, chinese)}")
    print("\n对比 / Comparison")
    for fc, b, a in zip((FC1, FC2), before, after):
        print(f"  {fc} Hz: [{status(b, chinese)}] -> [{status(a, chinese)}]")
    print(f"\n{args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
