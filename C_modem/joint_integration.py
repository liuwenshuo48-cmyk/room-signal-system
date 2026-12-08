"""Reproduce dual-channel C/D1/D2 packet integration with measured room IRs."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from C_modem.field_trials import evaluate_payload
from C_modem.sync import make_packet
from D1_fdm.fdm_v3.d1_sync import receive_packet
from common.constants import BAUD, FC1, FC2, FS
from common.fdm import bandpass, fdm_mix
from common.sim import add_noise, apply_channel, equalize


ROOT = Path(__file__).resolve().parents[1]
MESSAGES = ("OUC", "HELLO")
SEED = 20261208


def receive(signal, fc):
    """D1's two-stage receiver, using its public full-bandwidth interface."""
    wide = bandpass(signal, fc, 2300)
    acquired = receive_packet(wide, fc, diagnostics=True)
    start = acquired["frame_start_sample"]
    if start is None:
        return acquired
    narrow = bandpass(signal, fc, 250)
    wide[start:] = narrow[start:]
    return receive_packet(wide, fc, diagnostics=True)


def run(ir_paths, output):
    packets = [make_packet(text, fc) for text, fc in zip(MESSAGES, (FC1, FC2))]
    mixed = np.pad(fdm_mix(packets), FS // 2)
    # Public filtering must reproduce D1's reference receiver on the same input.
    from D1_fdm.fdm_v3.demo import receive as d1_receive
    for fc, text in zip((FC1, FC2), MESSAGES):
        result, reference = receive(mixed, fc), d1_receive(mixed, fc)
        assert result["ok"] and result["text"] == text
        for key in ("ok", "text", "reason", "frame_start_sample"):
            assert result[key] == reference[key], (fc, key)

    sources = [("unit", np.array([1.0]), None)]
    manifest = []
    for path in ir_paths:
        ir = np.load(path, allow_pickle=False)
        if ir.ndim != 1 or np.iscomplexobj(ir) or not ir.size or not np.isfinite(ir).all() or not np.any(ir):
            raise ValueError(f"Invalid real impulse response: {path}")
        name = path.stem
        sources.append((name, ir, path))
        manifest.append(dict(name=name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                             samples=int(ir.size), peak_sample=int(np.argmax(abs(ir)))))

    rows = []
    for name, ir, _ in sources:
        # apply_channel truncates to input length: explicitly preserve the full tail.
        padded = np.pad(mixed, (0, ir.size - 1))
        channel = apply_channel(padded, ir)
        for snr in (None, 30, 15):
            for trial in range(1 if snr is None else 3):
                rng = np.random.default_rng([SEED, 0 if snr is None else snr, trial])
                # SNR is measured on this entire padded dual-packet waveform.
                noisy = channel.copy() if snr is None else add_noise(channel, snr, rng)
                for method in ("raw", "known_ir_equalizer"):
                    restored = noisy if method == "raw" else equalize(noisy, ir, eps=0.01)
                    for fc, expected in zip((FC1, FC2), MESSAGES):
                        decoded = receive(restored, fc)
                        stats = evaluate_payload(decoded, expected)
                        rows.append(dict(ir=name, snr_db="no_added_noise" if snr is None else snr,
                                         trial=trial + 1, method=method, fc_hz=fc,
                                         ok=decoded["ok"], decoded_text=decoded["text"],
                                         reason=decoded["reason"],
                                         preamble_start_sample=decoded["preamble_start_sample"],
                                         frame_start_sample=decoded["frame_start_sample"],
                                         detection_score=decoded["detection_score"],
                                         sync_word_ok=decoded.get("diagnostics", {}).get("sync_word_ok"),
                                         payload_bit_errors=stats["payload_bit_errors"],
                                         payload_bits_compared=stats["payload_bits_compared"],
                                         payload_ber=stats["payload_ber"], ber_reason=stats["ber_reason"]))
    output.mkdir(parents=True, exist_ok=True)
    with (output / "trials.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = []
    for name, _, _ in sources:
        for snr in ("no_added_noise", 30, 15):
            for method in ("raw", "known_ir_equalizer"):
                selected = [r for r in rows if r["ir"] == name and r["snr_db"] == snr and r["method"] == method]
                pairs = [all(r["ok"] for r in selected if r["trial"] == t)
                         for t in sorted({r["trial"] for r in selected})]
                summary.append(dict(ir=name, snr_db=snr, method=method,
                                    dual_pass=sum(pairs), trials=len(pairs),
                                    channel_pass=sum(r["ok"] for r in selected), channels=len(selected)))
    metadata = dict(fs_hz=FS, baud=BAUD, carriers_hz=[FC1, FC2], messages=MESSAGES,
                    seed=SEED, equalizer_eps=0.01, measured_irs=manifest,
                    receiver="D1 two-stage synchronization with common.fdm filters",
                    ir_sample_rate_assumption_hz=FS,
                    snr_definition="mean power of entire padded received dual-packet waveform",
                    summary=summary)
    (output / "results.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    for chinese in (False, True):
        title = "双路离线联合验证" if chinese else "Dual-channel offline integration"
        intro = ("C 发包 → D1 混合 → A 的实测 IR / D2 加噪 → 可选已知 IR 均衡 → D1 分路和接收。" if chinese else
                 "C packets → D1 mixing → A measured IR / D2 noise → optional known-IR equalization → D1 filtering and reception.")
        caveat = ("这是离线仿真，不是新增空气实测。均衡器使用精确已知 IR；未验证未知信道估计。三次噪声重复使用相同消息和同一 IR，不代表三个独立房间或稳定成功率。主峰位置不作为物理传播时间。SNR 按含静音和卷积尾部的完整波形计算，不等于 D2 单路有效段 SNR。未同步或载荷不完整时 BER 留空，失败不计为零误码。未采用降速与保护间隔，因为现有完整帧接收器不支持该符号格式。" if chinese else
                  "This is offline simulation, not a new over-air test. Equalization assumes the exact IR, without unknown-channel estimation. Three noise realizations reuse the same messages and IR; they do not establish room-level reliability. Peak indices are not physical propagation times. SNR includes silence and convolution tails and differs from D2's single-link active-window SNR. Unavailable payload BER stays blank; failed acquisition is not zero errors. Guard intervals / reduced-rate mitigation are not integrated because the packet receiver does not support that symbol format.")
        parameters = "48 kHz；50 波特；4/7 kHz；OUC / HELLO；均衡正则参数 0.01。" if chinese else "48 kHz; 50 baud; 4/7 kHz; OUC / HELLO; equalizer epsilon 0.01."
        heading = "| 冲激响应 | 信噪比 (dB) | 方法 | 两路同时通过 CRC | 单路通过 CRC |" if chinese else "| IR | SNR (dB) | Method | Both CRC pass | Channel CRC pass |"
        lines = [f"# {title}", "", intro, "", parameters, "", caveat, "", heading,
                 "|---|---|---|---|---|"]
        for r in summary:
            label = ("无附加噪声" if chinese else "No added noise") if r["snr_db"] == "no_added_noise" else str(r["snr_db"])
            method = ({"raw": "不均衡", "known_ir_equalizer": "已知IR均衡"}[r["method"]] if chinese else r["method"])
            lines.append(f"| {r['ir']} | {label} | {method} | {r['dual_pass']}/{r['trials']} | {r['channel_pass']}/{r['channels']} |")
        lines += ["", ("`trials.csv`：逐路接收结果、检测分数、同步位置与可计算的载荷误码率；`results.json`：参数、IR 哈希及配对汇总。" if chinese else "`trials.csv`: per-channel receiver outcomes and conditional payload BER. `results.json`: parameters, IR hashes and paired summary."), ""]
        (output / ("summary.zh-CN.md" if chinese else "summary.md")).write_text("\n".join(lines), encoding="utf-8")
    print(f"Completed {len(rows)} channel evaluations: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ir-dir", type=Path, help="Directory containing A's verified *_ir.npy files, sampled at 48 kHz")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "materials/C/12_joint_integration")
    args = parser.parse_args()
    paths = sorted(args.ir_dir.rglob("*_ir.npy")) if args.ir_dir else [ROOT / "materials/D2/inputs/classroom_pos1_new_take1_aligned_ir.npy"]
    if not paths:
        parser.error("No *_ir.npy files found")
    run(paths, args.output_dir)


if __name__ == "__main__":
    main()
