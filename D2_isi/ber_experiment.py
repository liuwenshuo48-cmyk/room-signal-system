"""用 C 的 BPSK 接口比较白噪声基线与实测房间通道。

在仓库根目录运行 python -m D2_isi.ber_experiment，可追加 --ir 路径
读入 A 的 48 kHz 单声道 .npy。输出逐点 CSV 及 300 dpi PNG、PDF。
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common.constants import BAUD, FC1, FS
from common.modem import demodulate, modulate
from common.sim import add_noise, apply_channel, ber


SEED = 20261207
BITS_PER_TRIAL = 2048
TRIALS = 5
EB_N0_DB = (0, 2, 4, 6, 8, 10, np.inf)
SNR_OFFSET_DB = 10 * np.log10((FS / BAUD) / 2)
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "materials" / "D2" / "01_bpsk_baseline"


def load_room_ir(ir_path: Path) -> tuple[np.ndarray, int]:
    """读取实测冲激响应，返回数组与主峰采样位置。"""
    ir = np.load(ir_path, allow_pickle=False)
    if (ir.ndim != 1 or np.iscomplexobj(ir) or not ir.size
            or not np.isfinite(ir).all() or not np.any(ir)):
        raise ValueError("Expected a finite, nonzero 1D real impulse response.")
    return ir, int(np.argmax(np.abs(ir)))


def room_waveform(tx: np.ndarray, ir: np.ndarray, align_samples: int) -> np.ndarray:
    """卷积后按主峰对齐，保留全部发送符号。"""
    padded = np.pad(tx, (0, align_samples))
    return apply_channel(padded, ir)[align_samples:]


def run_experiment(ir_path: Path | None) -> list[dict]:
    conditions = ("awgn",)
    align_samples = 0
    if ir_path is not None:
        ir, align_samples = load_room_ir(ir_path)
        conditions += ("room",)

    bits_rng = np.random.default_rng(SEED)
    errors = {condition: np.zeros(len(EB_N0_DB), dtype=int) for condition in conditions}
    # 对实值白噪声，N0 对应每个实采样点的噪声方差乘 2。
    # 房间曲线以接收波形的总功率换算等效 Eb/N0，包含回声的功率。
    for trial in range(TRIALS):
        bits = bits_rng.integers(0, 2, size=BITS_PER_TRIAL, dtype=np.int8)
        tx = modulate(bits, FC1, BAUD, FS)
        signals = {"awgn": tx}
        if ir_path is not None:
            signals["room"] = room_waveform(tx, ir, align_samples)

        for condition, waveform in signals.items():
            for index, eb_n0_db in enumerate(EB_N0_DB):
                # 两组使用相同发送比特和标准正态噪声，按各自接收功率缩放。
                noise_rng = np.random.default_rng([SEED, 1, trial, index])
                rx = add_noise(waveform, eb_n0_db - SNR_OFFSET_DB, noise_rng)
                decoded = demodulate(rx, FC1, BAUD, FS)
                if decoded.shape != bits.shape:
                    raise RuntimeError("Demodulation changed the number of bits.")
                errors[condition][index] += round(ber(bits, decoded) * bits.size)

    if errors["awgn"][-1]:
        raise RuntimeError("The noiseless BPSK loopback must recover every bit.")

    num_bits = TRIALS * BITS_PER_TRIAL
    return [
        {
            "condition": condition,
            "eb_n0_db": eb_n0_db,
            "waveform_snr_db": eb_n0_db - SNR_OFFSET_DB,
            "bit_errors": int(errors[condition][index]),
            "bits": num_bits,
            "ber": errors[condition][index] / num_bits,
            "trials": TRIALS,
            "bits_per_trial": BITS_PER_TRIAL,
            "seed": SEED,
            "fs_hz": FS,
            "fc_hz": FC1,
            "baud": BAUD,
            "ir_file": ir_path.name if condition == "room" else "",
            "alignment_samples": align_samples if condition == "room" else 0,
        }
        for condition in conditions
        for index, eb_n0_db in enumerate(EB_N0_DB)
    ]


def save_figure(rows: list[dict], stem: Path) -> None:
    plt.rcParams.update({"font.size": 14, "axes.titlesize": 17})
    fig, ax = plt.subplots(figsize=(8.4, 5.8), layout="constrained")
    ax.set_title("BER falls with signal quality in the no-room channel", pad=12)
    ax.set_xlabel(r"Equivalent received $E_b/N_0$ (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_yscale("log")
    ax.set_ylim(0.6 / rows[0]["bits"], 1)
    ax.grid(axis="y", which="major", alpha=0.25)
    for condition, label, color, marker in (
        ("awgn", "White noise only", "#12609c", "o"),
        ("room", "Measured room + white noise", "#ac3f21", "s"),
    ):
        points = [row for row in rows if row["condition"] == condition
                  and np.isfinite(row["eb_n0_db"])]
        if points:
            x = [row["eb_n0_db"] for row in points]
            y = [row["ber"] or 1 / row["bits"] for row in points]
            ax.plot(x, y, marker=marker, color=color, label=label, linewidth=2)
            zero = [index for index, row in enumerate(points) if row["bit_errors"] == 0]
            if zero:
                ax.scatter([x[i] for i in zero], [y[i] for i in zero], marker=marker,
                           facecolors="white", edgecolors=color, linewidths=1.5, zorder=3)
    ax.legend(loc="best", frameon=True)
    fig.supxlabel(
        f"{FC1 / 1000:g} kHz, {BAUD} baud, {rows[0]['bits']:,} bits/point. "
        "Open markers: zero errors, shown at 1/N.",
        fontsize=14,
    )
    fig.savefig(stem.with_suffix(".png"), dpi=300)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ir", type=Path, help="A's 48 kHz impulse response (.npy)")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    rows = run_experiment(args.ir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    suffix = "room_awgn" if args.ir else "awgn"
    stem = args.output_dir / f"result_D2_ber_{suffix}_v1"
    with stem.with_suffix(".csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    save_figure(rows, stem)
    for row in rows:
        print(f"{row['condition']:>5}  Eb/N0={row['eb_n0_db']:>3} dB  "
              f"{row['bit_errors']:>5}/{row['bits']} errors  BER={row['ber']:.6f}")


if __name__ == "__main__":
    main()
