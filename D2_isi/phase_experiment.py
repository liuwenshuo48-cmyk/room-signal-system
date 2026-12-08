"""给定 A 的 48 kHz 房间冲激响应，对比 BPSK 固定相位校正前后的判决。

在仓库根目录运行 python -m D2_isi.phase_experiment --ir 路径.npy。
输出配对 BER 的 CSV，以及无附加噪声的 I/Q 判决点图（PNG、PDF）。
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from D2_isi.ber_experiment import (
    BITS_PER_TRIAL,
    EB_N0_DB,
    SEED,
    SNR_OFFSET_DB,
    TRIALS,
    load_room_ir,
    room_waveform,
)

import matplotlib.pyplot as plt

from common.constants import BAUD, FC1, FS
from common.modem import demodulate, modulate
from common.sim import add_noise


OUTPUT_DIR = Path(__file__).resolve().parents[1] / "materials" / "D2" / "02_phase_diagnostic"


def decision_points(waveform: np.ndarray, baud: float = BAUD) -> np.ndarray:
    """按 C 的符号积分方式计算复判决量，按符号长度归一化。"""
    samples_per_symbol = round(FS / baud)
    samples = waveform.reshape(-1, samples_per_symbol)
    cycles_per_symbol = FC1 * samples_per_symbol / FS
    phase = 2 * np.pi * (FC1 / FS) * np.arange(samples_per_symbol)
    points = (samples @ np.cos(phase)) - 1j * (samples @ np.sin(phase))
    # 参考载波跨符号连续，即使单个符号不恰好包含整数个周期。
    symbol_phase = 2 * np.pi * (cycles_per_symbol % 1) * np.arange(points.size)
    return (2 / samples_per_symbol) * points * np.exp(-1j * symbol_phase)


def calibrate_phase(ir: np.ndarray, align_samples: int, baud: float = BAUD) -> tuple[float, int]:
    """用独立的长导频估计稳态相位，避免包头包尾的瞬态影响。"""
    samples_per_symbol = round(FS / baud)
    guard = (ir.size + samples_per_symbol - 1) // samples_per_symbol
    pilot_symbols = 2 * guard + 1
    pilot = modulate(np.ones(pilot_symbols, dtype=np.int8), FC1, baud, FS)
    received = room_waveform(pilot, ir, align_samples)
    steady_point = decision_points(received, baud)[guard]
    if abs(steady_point) <= np.finfo(float).eps * np.abs(ir).sum():
        raise ValueError("The steady pilot has no usable carrier component.")
    return float(np.angle(steady_point)), pilot_symbols


def run_experiment(ir_path: Path) -> tuple[list[dict], tuple[np.ndarray, ...]]:
    ir, align_samples = load_room_ir(ir_path)
    phase, pilot_symbols = calibrate_phase(ir, align_samples)
    rotation = np.exp(-1j * phase)
    bits_rng = np.random.default_rng(SEED)
    counts = np.zeros((len(EB_N0_DB), 4), dtype=np.int64)

    for trial in range(TRIALS):
        bits = bits_rng.integers(0, 2, size=BITS_PER_TRIAL, dtype=np.int8)
        tx = modulate(bits, FC1, BAUD, FS)
        clean_room = room_waveform(tx, ir, align_samples)
        for index, eb_n0_db in enumerate(EB_N0_DB):
            noise_rng = np.random.default_rng([SEED, 1, trial, index])
            rx = add_noise(clean_room, eb_n0_db - SNR_OFFSET_DB, noise_rng)
            points = decision_points(rx)
            rotated = points * rotation
            fixed_error = demodulate(rx, FC1, BAUD, FS) != bits
            corrected_error = (rotated.real > 0) != bits
            counts[index] += (
                np.count_nonzero(fixed_error),
                np.count_nonzero(corrected_error),
                np.count_nonzero(fixed_error & ~corrected_error),
                np.count_nonzero(~fixed_error & corrected_error),
            )
            if trial == 0 and np.isposinf(eb_n0_db):
                plot_data = (bits, points, rotated)

    total = TRIALS * BITS_PER_TRIAL
    rows = []
    for eb_n0_db, (fixed, corrected, repaired, introduced) in zip(EB_N0_DB, counts, strict=True):
        rows.append({
            "eb_n0_db": eb_n0_db,
            "waveform_snr_db": eb_n0_db - SNR_OFFSET_DB,
            "bits": total,
            "fixed_bit_errors": int(fixed),
            "corrected_bit_errors": int(corrected),
            "fixed_ber": fixed / total,
            "corrected_ber": corrected / total,
            "improvement_percentage_points": 100 * (fixed - corrected) / total,
            "errors_repaired": int(repaired),
            "errors_introduced": int(introduced),
            "phase_deg": np.degrees(phase),
            "pilot_symbols": pilot_symbols,
            "alignment_samples": align_samples,
            "fs_hz": FS,
            "fc_hz": FC1,
            "baud": BAUD,
            "ir_file": ir_path.name,
            "seed": SEED,
            "trials": TRIALS,
            "bits_per_trial": BITS_PER_TRIAL,
        })
    return rows, plot_data


def save_constellation(plot_data: tuple[np.ndarray, ...], noiseless: dict, stem: Path) -> None:
    bits, fixed_points, corrected_points = plot_data
    plt.rcParams.update({"font.size": 14, "axes.titlesize": 15})
    fig, axes = plt.subplots(1, 2, sharex=True, sharey=True, figsize=(11, 5.8),
                             layout="constrained")
    limit = 1.06 * np.abs(fixed_points).max()
    for ax, points, label, ber_key in (
        (axes[0], fixed_points, "Fixed-phase receiver", "fixed_ber"),
        (axes[1], corrected_points, "After pilot phase correction", "corrected_ber"),
    ):
        for bit, color, marker in ((0, "#12609c", "o"), (1, "#a83d24", "^")):
            selected = points[bits == bit]
            ax.scatter(selected.real, selected.imag, label=f"Sent bit {bit}", color=color,
                       marker=marker, s=13, alpha=0.48, linewidths=0, rasterized=True)
        ax.axvline(0, color="#404040", linestyle="--", linewidth=1)
        ax.set(xlim=(-limit, limit), ylim=(-limit, limit), xlabel="In-phase decision value",
               title=f"{label}\nBER {noiseless[ber_key]:.2%}")
        ax.set_aspect("equal", adjustable="box")
        ax.grid(alpha=0.13)
    axes[0].set_ylabel("Quadrature value")
    axes[1].legend(loc="best", framealpha=0.95, markerscale=1.7)
    fig.suptitle("Pilot phase correction rotates the decision points", fontsize=19)
    fig.supxlabel(
        f"No added noise. First {bits.size:,} symbols plotted, {noiseless['bits']:,} used for BER.",
        fontsize=14,
    )
    fig.savefig(stem.with_suffix(".png"), dpi=300)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ir", required=True, type=Path, help="A's 48 kHz impulse response (.npy)")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    rows, plot_data = run_experiment(args.ir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    stem = args.output_dir / "result_D2_phase_diagnostic_v1"
    with stem.with_suffix(".csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    save_constellation(plot_data, rows[-1], stem)
    print(f"Residual carrier phase = {rows[0]['phase_deg']:.3f} deg")
    for row in rows:
        print(f"Eb/N0={row['eb_n0_db']:>3} dB | "
              f"BER {row['fixed_ber']:.4%} -> {row['corrected_ber']:.4%} | "
              f"{row['fixed_bit_errors']} -> {row['corrected_bit_errors']} errors")


if __name__ == "__main__":
    main()
