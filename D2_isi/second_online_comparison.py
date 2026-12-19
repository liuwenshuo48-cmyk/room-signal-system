"""Reproduce the final C/D1/D2 packet simulation and six archived channel records.

Run python -m D2_isi.second_online_comparison from the repository root.
Outputs are written only under materials/D2/06_second_online_comparison by default.
"""

import argparse
from collections import defaultdict
import csv
from datetime import datetime
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

from C_modem.field_trials import evaluate_payload, file_digest, load_standard_wav
from C_modem.joint_integration import receive as receive_dual, run as run_dual_simulation
from C_modem.sync import make_packet, receive_packet
from common.constants import BAUD, FC1, FS
from common.sim import add_noise, apply_channel, equalize
from D2_isi.recording_check import review_recordings


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "materials/D2/06_second_online_comparison"
SINGLE_SOURCE = ROOT / "materials/C/19_online_handoff_20261216/single_link_records.csv"
DUAL_SOURCE = ROOT / "materials/D1/02_online_handoff_20261216/dual_link_records.json"
IR_DIR = ROOT / "data/processed/ir"
SEED = 20261208


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def receiver_fields(decoded: dict, expected: str) -> dict:
    payload = evaluate_payload(decoded, expected)
    sync = decoded.get("diagnostics", {}).get("sync_word_ok")
    status = "passed" if decoded["ok"] else "not_reached"
    if decoded["reason"] == "frame CRC failed":
        status = "failed"
    return dict(
        crc_status=status,
        decoded_text=decoded["text"],
        preamble_detected=decoded["preamble_start_sample"] is not None,
        preamble_score=decoded["detection_score"],
        sync_status={True: "matched", False: "word_mismatch", None: "preamble_missing"}[sync],
        bit_errors=payload["payload_bit_errors"],
        bits_compared=payload["payload_bits_compared"],
        payload_ber=payload["payload_ber"],
        payload_ber_status="available" if payload["payload_ber"] is not None else "missing",
        reason=decoded["reason"],
    )


def real_records() -> list[dict]:
    singles = read_csv(SINGLE_SOURCE)
    duals = json.loads(DUAL_SOURCE.read_text(encoding="utf-8"))
    if len(singles) != 2 or len(duals) != 4:
        raise ValueError("The reviewed handoff must contain two single and four dual channel records.")
    reviewed = review_recordings([Path(row["recording"]).name for row in singles])
    rows = []
    for index, (source, check) in enumerate(zip(singles, reviewed, strict=True), start=1):
        if (check["recording_sha256"] != source["wav_sha256"]
                or check["crc_status"] != source["crc_status"]
                or check["decoded_text"] != source["decoded_text"]):
            raise ValueError("C recording no longer reproduces its handoff.")
        decoded = receive_packet(load_standard_wav(ROOT / source["recording"]),
                                 int(source["fc_hz"]), diagnostics=True)
        rows.append(dict(
            record_id=f"C{index}", mode="single", trial=index,
            recording=source["recording"], recording_sha256=check["recording_sha256"],
            source_table=SINGLE_SOURCE.relative_to(ROOT).as_posix(),
            room=source["room"], distance_m=float(source["distance_m"]),
            volume=source["volume_percent_estimate"] + "% (estimated)",
            phone=source["phone"], fc_hz=int(source["fc_hz"]), fs_hz=FS, baud=BAUD,
            expected_text="OUC", **receiver_fields(decoded, "OUC"),
        ))
    for source in duals:
        decoded = receive_dual(load_standard_wav(ROOT / source["recording"]), source["fc_hz"])
        fields = receiver_fields(decoded, source["expected"])
        if (fields["crc_status"] != source["crc_status"]
                or fields["decoded_text"] != source["decoded_text"]
                or fields["payload_ber"] != source["payload_ber"]
                or abs(fields["preamble_score"] - source["preamble_score"]) > 1e-8):
            raise ValueError("D1 channel no longer reproduces its handoff.")
        rows.append(dict(
            record_id=f"D1-T{source['trial']}-{source['fc_hz']//1000}k",
            mode="dual", trial=source["trial"], recording=source["recording"],
            recording_sha256=file_digest(ROOT / source["recording"]),
            source_table=DUAL_SOURCE.relative_to(ROOT).as_posix(), room=source["room"],
            distance_m=source["distance_m_estimate"], volume=source["volume"],
            phone=source["phone"], fc_hz=source["fc_hz"], fs_hz=FS, baud=BAUD,
            expected_text=source["expected"], **fields,
        ))
    return rows


def simulation_records(ir_paths: list[Path], output: Path) -> list[dict]:
    # Reuse the full C/D1 packet chain and keep its receiver's missing-BER rules.
    with TemporaryDirectory(dir=output, prefix=".dual-sim-") as temporary:
        run_dual_simulation(ir_paths, Path(temporary))
        dual_rows = read_csv(Path(temporary) / "trials.csv")
    rows = []
    for source in dual_rows:
        rows.append(dict(
            mode="dual", ir=source["ir"], snr_db=source["snr_db"],
            trial=int(source["trial"]), method=source["method"], fc_hz=int(source["fc_hz"]),
            crc_pass=source["ok"] == "True", decoded_text=source["decoded_text"],
            bit_errors=int(source["payload_bit_errors"]) if source["payload_bit_errors"] else None,
            bits_compared=int(source["payload_bits_compared"]),
            payload_ber=float(source["payload_ber"]) if source["payload_ber"] else None,
            reason=source["reason"],
        ))
    packet = np.pad(make_packet("OUC", FC1), FS // 2)
    sources = [("unit", np.array([1.0]))]
    sources += [(path.stem, np.load(path, allow_pickle=False)) for path in ir_paths]
    for name, ir in sources:
        channel = apply_channel(np.pad(packet, (0, ir.size - 1)), ir)
        for snr in (None, 30, 15):
            for trial in range(1 if snr is None else 3):
                rng = np.random.default_rng([SEED, 0 if snr is None else snr, trial])
                noisy = channel if snr is None else add_noise(channel, snr, rng)
                for method in ("raw", "known_ir_equalizer"):
                    rx = noisy if method == "raw" else equalize(noisy, ir, 0.01)
                    fields = receiver_fields(receive_packet(rx, diagnostics=True), "OUC")
                    rows.append(dict(
                        mode="single", ir=name, snr_db="no_added_noise" if snr is None else str(snr),
                        trial=trial + 1, method=method, fc_hz=FC1,
                        crc_pass=fields["crc_status"] == "passed", decoded_text=fields["decoded_text"],
                        bit_errors=fields["bit_errors"], bits_compared=fields["bits_compared"],
                        payload_ber=fields["payload_ber"], reason=fields["reason"],
                    ))
    return rows


def summarize(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        family = "unit" if row["ir"] == "unit" else row["ir"].split("_")[0]
        groups[(row["mode"], family, row["snr_db"], row["method"])].append(row)
    result = []
    for (mode, family, snr, method), group in groups.items():
        payload = [r for r in group if r["payload_ber"] is not None]
        bits = sum(r["bits_compared"] for r in payload)
        errors = sum(r["bit_errors"] for r in payload)
        frames = defaultdict(list)
        for row in group:
            frames[(row["ir"], row["trial"])].append(row["crc_pass"])
        result.append(dict(
            mode=mode, ir_family=family, snr_db=snr, method=method,
            ir_count=len({r["ir"] for r in group}), frame_trials=len(frames),
            all_channels_pass=sum(all(v) for v in frames.values()),
            channel_records=len(group), channel_crc_pass=sum(r["crc_pass"] for r in group),
            ber_available_records=len(payload), ber_missing_records=len(group)-len(payload),
            payload_bit_errors=errors if bits else None, payload_bits_compared=bits,
            conditional_payload_ber=errors / bits if bits else None,
        ))
    return result


def compare(real: list[dict], simulations: list[dict]) -> list[dict]:
    controls = {(row["mode"], row["fc_hz"]): row for row in simulations
                if row["ir"] == "unit" and row["snr_db"] == "no_added_noise" and row["method"] == "raw"}
    for row in real:
        control = controls[(row["mode"], row["fc_hz"])]
        row.update(
            simulation_control="unit_no_added_noise_raw",
            simulation_crc_pass=control["crc_pass"], simulation_bit_errors=control["bit_errors"],
            simulation_bits_compared=control["bits_compared"], simulation_payload_ber=control["payload_ber"],
        )
    return real


def chinese_table(rows: list[dict]) -> list[dict]:
    status = {"matched": "匹配", "word_mismatch": "同步字不匹配", "preamble_missing": "前导未检出"}
    return [
        {
            "记录": row["record_id"], "载波_kHz": row["fc_hz"] / 1000,
            "环境": row["room"], "报告距离_m": row["distance_m"],
            "理想仿真CRC": "通过" if row["simulation_crc_pass"] else "失败",
            "理想仿真载荷误码": f"{row['simulation_bit_errors']}/{row['simulation_bits_compared']}",
            "实录前导分数": row["preamble_score"], "实录同步": status[row["sync_status"]],
            "实录CRC": {"passed": "通过", "failed": "校验失败", "not_reached": "未进入校验"}[row["crc_status"]],
            "实录文字": row["decoded_text"] or "未解出",
            "实录载荷误码": f"{row['bit_errors']}/{row['bits_compared']}"
            if row["payload_ber"] is not None else "缺测",
            "实录BER": row["payload_ber"] if row["payload_ber"] is not None else "缺测",
            "录音路径": row["recording"],
        }
        for row in rows
    ]


def figure(real: list[dict], summary: list[dict], output: Path) -> None:
    plt.rcParams.update({"font.family": "Microsoft YaHei", "font.size": 16, "pdf.fonttype": 42,
                         "svg.fonttype": "none", "axes.unicode_minus": False})
    font_manager.findfont("Microsoft YaHei", fallback_to_default=False)
    fig = plt.figure(figsize=(16, 9), dpi=300, facecolor="white")
    passed = sum(row["crc_status"] == "passed" for row in real)
    missing = sum(row["payload_ber"] is None for row in real)
    observed_bits = sum(row["bits_compared"] for row in real if row["payload_ber"] is not None)
    observed_errors = sum(row["bit_errors"] for row in real if row["payload_ber"] is not None)
    fig.text(.045, .927, f"{len(real)} 条逐路实录中，{passed} 条恢复载荷，{missing} 条 BER 缺测",
             fontsize=28, weight="bold", color="#152e41")
    fig.text(.045, .872, "48 kHz · 50 baud · 单路 OUC / 双路 OUC + HELLO", fontsize=17, color="#516271")
    left = fig.add_axes((.045, .26, .575, .55))
    left.axis("off")
    left.set_title("单位通道、无附加噪声的完整帧对照", fontsize=19, loc="left", pad=18)
    body = []
    for row in real:
        label = ("单路" if row["mode"] == "single" else f"双路 T{row['trial']}") + f" · {row['fc_hz']//1000}k"
        status = {"matched": "CRC 通过", "word_mismatch": "同步字失败", "preamble_missing": "前导失败"}[row["sync_status"]]
        count = f"{row['bit_errors']}/{row['bits_compared']}" if row["payload_ber"] is not None else "缺测"
        distance = ("约 " if row["mode"] == "dual" else "") + f"{row['distance_m']:g} m"
        body.append([label, distance,
                     f"{row['simulation_bit_errors']}/{row['simulation_bits_compared']}", status, count])
    table = left.table(cellText=body, colLabels=["记录", "报告距离", "理想仿真\n载荷误码", "实录接收", "实录\n载荷误码"],
                       colWidths=[.24, .15, .20, .24, .17], bbox=(0, 0, 1, 1), cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(16)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#d8e1e7")
        cell.set_facecolor("#edf3f7" if r == 0 else ("#f8fafb" if r % 2 else "white"))
        if r == 0:
            cell.set_text_props(weight="bold", color="#152e41")
        elif c in (3, 4):
            cell.set_text_props(color="#087b63" if real[r-1]["payload_ber"] is not None else "#a34e19")

    right = fig.add_axes((.695, .32, .27, .45))
    families = ("unit", "classroom", "corridor")
    for offset, method, label, color in (
        (-.16, "raw", "原接收", "#8294a6"), (.16, "known_ir_equalizer", "已知 IR 均衡", "#087b63"),
    ):
        points = [next(row for row in summary if row["mode"] == "dual" and row["ir_family"] == family
                       and row["snr_db"] == "15" and row["method"] == method) for family in families]
        values = [row["all_channels_pass"] / row["frame_trials"] for row in points]
        bars = right.bar(np.arange(3)+offset, values, width=.28, color=color, label=label)
        for bar, row in zip(bars, points, strict=True):
            right.text(bar.get_x()+bar.get_width()/2, bar.get_height()+.035,
                       f"{row['all_channels_pass']}/{row['frame_trials']}", ha="center", fontsize=16)
    right.set(ylim=(0, 1.19), xticks=range(3), xticklabels=["理想通道", "A 教室", "A 走廊"],
              ylabel="两路同时通过 CRC 的比例")
    right.set_yticks([0, .5, 1], ["0%", "50%", "100%"])
    right.set_title("离线模型 · 15 dB\n整段接收波形 SNR", fontsize=18, pad=16)
    right.spines[["top", "right"]].set_visible(False)
    right.legend(loc="upper center", bbox_to_anchor=(.5, -.16), ncol=2, fontsize=14, frameon=False)
    fig.text(.045, .175, f"实录可比载荷共 {observed_bits} bit，观测到 {observed_errors} 个错误。"
             f"同步失败的 {missing} 条记录保留为缺测。", fontsize=18, color="#152e41")
    fig.text(.045, .115, "右图每个实测 IR 重复 3 次噪声，教室 / 走廊各 3 条 IR；均衡器使用精确已知 IR。", fontsize=15, color="#516271")
    fig.text(.045, .072, "仿真未匹配实录的房间、摆位及实际 SNR。零观测误码与少量样本不足以确定长期可靠性。", fontsize=15, color="#516271")
    for extension in ("png", "pdf", "svg"):
        fig.savefig(output / f"ppt_comparison.zh-CN.{extension}", dpi=300)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    paths = sorted(IR_DIR.rglob("*_ir.npy"))
    if len(paths) != 6:
        raise ValueError("Expected A's three classroom and three corridor IR files.")
    rows = real_records()
    simulations = simulation_records(paths, args.output_dir)
    summary = summarize(simulations)
    compare(rows, simulations)
    write_csv(args.output_dir / "comparison.csv", rows)
    write_csv(args.output_dir / "comparison.zh-CN.csv", chinese_table(rows))
    write_csv(args.output_dir / "simulation_trials.csv", simulations)
    write_csv(args.output_dir / "simulation_summary.csv", summary)
    figure(rows, summary, args.output_dir)
    source_paths = [SINGLE_SOURCE, DUAL_SOURCE, *paths]
    source_paths += [ROOT / row["recording"] for row in rows]
    source_paths += [ROOT / name for name in (
        "C_modem/joint_integration.py", "C_modem/sync.py", "D1_fdm/fdm_v3/d1_sync.py",
        "C_modem/field_trials.py", "common/fdm.py", "common/modem.py", "common/sim.py", "common/constants.py",
        "D2_isi/second_online_comparison.py", "D2_isi/recording_check.py",
        "data/raw/C/recordings_manifest.csv", "materials/C/06_tools/tx/1204_C_OUC_v1.json",
        "materials/C/06_tools/tx/1204_C_OUC_v1.wav",
    )]
    provenance = dict(
        built_at=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        repository_head=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        source_sha256={path.relative_to(ROOT).as_posix(): file_digest(path) for path in sorted(set(source_paths))},
        packages={name: version(name) for name in ("numpy", "scipy", "matplotlib", "soundfile")},
        actual_record_count=len(rows), actual_unique_wav_count=len({row["recording"] for row in rows}),
        simulation_channel_evaluations=len(simulations), fs_hz=FS, baud=BAUD, seed=SEED,
        equalizer_epsilon=0.01,
        snr_definition="mean power of the entire received packet, including silence and convolution tail",
        comparison_control="unit impulse response, no added noise, original packet receiver",
        missing_ber="empty numeric field and payload_ber_status=missing after synchronization failure",
    )
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Completed {len(rows)} actual channel records and {len(simulations)} simulation evaluations.")


if __name__ == "__main__":
    main()
