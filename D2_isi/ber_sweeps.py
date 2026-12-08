"""用实测教室响应比较 BPSK 的 BER、接收波形 SNR 和符号速率。

在仓库根目录运行 python -m D2_isi.ber_sweeps --ir 路径.npy。
输入为 A 的 48 kHz 冲激响应，输出一张 CSV 和两张图（PNG 与 PDF）。
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from D2_isi.ber_experiment import BITS_PER_TRIAL, SEED, TRIALS, load_room_ir, room_waveform
from D2_isi.phase_experiment import calibrate_phase, decision_points

import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter, PercentFormatter

from common.constants import BAUD, FC1, FS
from common.modem import modulate
from common.sim import add_noise


SNR_VALUES_DB = (0, 5, 10, 15, 20)
BAUD_VALUES = (10, 20, 50, 100, 200)
BAUD_SWEEP_SNR_DB = 15
CONDITIONS = ("awgn", "room_fixed", "room_phase")
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "materials" / "D2" / "03_ber_sweeps"


def count_errors(
    ir: np.ndarray, delay: int, baud: int, levels: tuple[int, ...],
) -> dict[int, tuple[int, int, int]]:
    phase, _ = calibrate_phase(ir, delay, baud)
    rotation = np.exp(-1j * phase)
    bits_rng = np.random.default_rng(SEED)
    totals = np.zeros((len(levels), len(CONDITIONS)), dtype=int)
    for trial in range(TRIALS):
        bits = bits_rng.integers(0, 2, size=BITS_PER_TRIAL, dtype=np.int8)
        tx = modulate(bits, FC1, baud, FS)
        room = room_waveform(tx, ir, delay)
        for index, snr_db in enumerate(levels):
            # 同一测试点使用同一组标准正态噪声，分别按接收波形功率缩放。
            seed = [SEED, 2, baud, trial, snr_db]
            rx_direct = add_noise(tx, snr_db, np.random.default_rng(seed))
            rx_room = add_noise(room, snr_db, np.random.default_rng(seed))
            direct = decision_points(rx_direct, baud).real
            points = decision_points(rx_room, baud)
            corrected = (points * rotation).real
            totals[index] += (
                np.count_nonzero((direct > 0) != bits),
                np.count_nonzero((points.real > 0) != bits),
                np.count_nonzero((corrected > 0) != bits),
            )
    return dict(zip(levels, (tuple(map(int, row)) for row in totals), strict=True))


def run_sweeps(ir_path: Path) -> list[dict]:
    ir, delay = load_room_ir(ir_path)
    rates_to_levels = {baud: (BAUD_SWEEP_SNR_DB,) for baud in BAUD_VALUES}
    rates_to_levels[BAUD] = SNR_VALUES_DB
    results = {baud: count_errors(ir, delay, baud, levels)
               for baud, levels in rates_to_levels.items()}
    total_bits = TRIALS * BITS_PER_TRIAL
    rows = []
    for sweep, settings in (
        ("snr", [(BAUD, snr) for snr in SNR_VALUES_DB]),
        ("baud", [(baud, BAUD_SWEEP_SNR_DB) for baud in BAUD_VALUES]),
    ):
        for baud, snr_db in settings:
            eb_n0_db = snr_db + 10 * np.log10(FS / (2 * baud))
            for condition, errors in zip(CONDITIONS, results[baud][snr_db], strict=True):
                rows.append({
                    "sweep": sweep,
                    "condition": condition,
                    "waveform_snr_db": snr_db,
                    "equivalent_rx_eb_n0_db": eb_n0_db,
                    "baud": baud,
                    "bit_errors": errors,
                    "bits": total_bits,
                    "ber": errors / total_bits,
                    "fs_hz": FS,
                    "fc_hz": FC1,
                    "alignment_samples": delay if condition != "awgn" else 0,
                    "ir_file": ir_path.name if condition != "awgn" else "",
                    "trials": TRIALS,
                    "bits_per_trial": BITS_PER_TRIAL,
                    "seed": SEED,
                })
    return rows


def save_figure(rows: list[dict], sweep: str, stem: Path) -> None:
    x_key, xlabel, title = (
        ("waveform_snr_db", "Received waveform SNR (dB)", f"SNR sweep at {BAUD} baud")
        if sweep == "snr"
        else ("baud", "Symbol rate (baud)", f"Rate sweep at {BAUD_SWEEP_SNR_DB} dB waveform SNR")
    )
    plt.rcParams.update({"font.size": 14, "axes.titlesize": 17})
    fig, ax = plt.subplots(figsize=(8.5, 5.7), layout="constrained")
    sweep_rows = [row for row in rows if row["sweep"] == sweep]
    for condition, label, color, marker in (
        ("awgn", "Direct link + white noise", "#12609c", "o"),
        ("room_fixed", "Room, fixed-phase receiver", "#a83d24", "s"),
        ("room_phase", "Room, pilot phase correction", "#00765d", "^"),
    ):
        selected = [row for row in sweep_rows if row["condition"] == condition]
        ax.plot([row[x_key] for row in selected], [row["ber"] for row in selected],
                color=color, marker=marker, label=label, linewidth=2)
    if sweep == "baud":
        ax.set_xscale("log")
        ax.set_xticks(BAUD_VALUES, [str(baud) for baud in BAUD_VALUES])
        ax.xaxis.set_minor_formatter(NullFormatter())
    else:
        ax.set_xticks(SNR_VALUES_DB)
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_ylim(-0.025, max(0.55, 1.1 * max(row["ber"] for row in sweep_rows)))
    ax.set(xlabel=xlabel, ylabel="Bit error rate", title=title)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="best", framealpha=0.95)
    fig.supxlabel(f"{FC1 / 1000:g} kHz carrier. {sweep_rows[0]['bits']:,} bits per point.",
                  fontsize=14)
    fig.savefig(stem.with_suffix(".png"), dpi=300)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ir", required=True, type=Path, help="A's 48 kHz impulse response (.npy)")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    rows = run_sweeps(args.ir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "result_D2_ber_sweeps_v1.csv").open(
        "w", encoding="utf-8", newline="",
    ) as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for sweep in ("snr", "baud"):
        save_figure(rows, sweep, args.output_dir / f"result_D2_ber_vs_{sweep}_v1")
    for row in rows:
        print(f"{row['sweep']:>4} | {row['baud']:>3} baud | {row['waveform_snr_db']:>2} dB | "
              f"{row['condition']:<10} | {row['bit_errors']:>5}/{row['bits']} | {row['ber']:.4%}")


if __name__ == "__main__":
    main()
