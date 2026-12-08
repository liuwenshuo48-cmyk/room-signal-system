"""比较降速加保护间隔和正则化频域均衡的误码率及代价。

在仓库根目录运行 python -m D2_isi.mitigation_experiment --ir 路径.npy。
输入为 A 的 48 kHz 冲激响应，输出对比表 CSV 和图（PNG、PDF）。
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from D2_isi.ber_experiment import BITS_PER_TRIAL, SEED, TRIALS, load_room_ir, room_waveform
from D2_isi.ber_sweeps import BAUD_SWEEP_SNR_DB
from D2_isi.phase_experiment import calibrate_phase, decision_points

import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter, PercentFormatter

from common.constants import BAUD, FC1, FS
from common.modem import demodulate, modulate
from common.sim import apply_channel, equalize


SLOW_BAUD = 20
GUARD_MS = (0, 10, 20, 40)
EPSILONS = (0.001, 0.01, 0.1)
DEFAULT_EPS = 0.01
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "materials" / "D2" / "04_echo_mitigation"


def guarded_waveform(bits: np.ndarray, baud: int, guard_samples: int) -> np.ndarray:
    """保留 C 的 BPSK 有效符号，在每个符号后补整数个载波周期的静音。"""
    if guard_samples < 0 or (guard_samples * FC1) % FS:
        raise ValueError("The guard must be a nonnegative whole number of carrier periods.")
    active = modulate(bits, FC1, baud, FS).reshape(-1, round(FS / baud))
    return np.pad(active, ((0, 0), (0, guard_samples))).ravel()


def guarded_payload(rx: np.ndarray, baud: int, guard_samples: int) -> np.ndarray:
    samples_per_symbol = round(FS / baud)
    slots = rx.reshape(-1, samples_per_symbol + guard_samples)
    return slots[:, :samples_per_symbol].ravel()


def run_experiment(ir_path: Path) -> list[dict]:
    ir, delay = load_room_ir(ir_path)
    baseline_phase, _ = calibrate_phase(ir, delay, BAUD)
    slow_phase, _ = calibrate_phase(ir, delay, SLOW_BAUD)
    baseline_rotation = np.exp(-1j * baseline_phase)
    slow_rotation = np.exp(-1j * slow_phase)
    bits_rng = np.random.default_rng(SEED)
    baseline_errors = 0
    guard_errors = dict.fromkeys(GUARD_MS, 0)
    equalized_errors = dict.fromkeys(EPSILONS, 0)
    equalized_noise = dict.fromkeys(EPSILONS, 0.0)
    noise_power_sum = 0.0
    reference_scale = 10 ** (-BAUD_SWEEP_SNR_DB / 20)
    for trial in range(TRIALS):
        bits = bits_rng.integers(0, 2, size=BITS_PER_TRIAL, dtype=np.int8)
        tx = modulate(bits, FC1, BAUD, FS)
        raw = apply_channel(np.pad(tx, (0, ir.size - 1)), ir)
        aligned = slice(delay, delay + tx.size)
        noise_std = float(np.sqrt(np.mean(raw[aligned] ** 2)) * reference_scale)
        # 复用速率扫描中基准有效段的噪声；首尾补同方差的独立噪声。
        noise_rng = np.random.default_rng([SEED, 2, BAUD, trial, BAUD_SWEEP_SNR_DB])
        noise = np.empty_like(raw)
        noise[aligned] = noise_rng.normal(0, noise_std, size=tx.size)
        noise[:delay] = noise_rng.normal(0, noise_std, size=delay)
        noise[aligned.stop:] = noise_rng.normal(0, noise_std, size=raw.size - aligned.stop)
        noise_power_sum += float(np.mean(noise[aligned] ** 2))
        received = raw + noise
        baseline = (decision_points(received[aligned], BAUD) * baseline_rotation).real > 0
        baseline_errors += int(np.count_nonzero(baseline != bits))

        for guard_ms in GUARD_MS:
            guard_samples = round(guard_ms * FS / 1000)
            slow_tx = guarded_waveform(bits, SLOW_BAUD, guard_samples)
            slow_rx = room_waveform(slow_tx, ir, delay)
            guard_rng = np.random.default_rng([SEED, 3, trial])
            slow_rx = slow_rx + guard_rng.normal(0, noise_std, size=slow_rx.size)
            payload = guarded_payload(slow_rx, SLOW_BAUD, guard_samples)
            decoded = (decision_points(payload, SLOW_BAUD) * slow_rotation).real > 0
            guard_errors[guard_ms] += int(np.count_nonzero(decoded != bits))

        for eps in EPSILONS:
            # H 含原始主峰延迟。均衡后的前 N 点对应发送波形，不再移位。
            full_estimate = equalize(received, ir, eps)
            decoded = demodulate(full_estimate[:tx.size], FC1, BAUD, FS)
            equalized_errors[eps] += int(np.count_nonzero(decoded != bits))
            noise_only = equalize(noise, ir, eps)[:tx.size]
            equalized_noise[eps] += float(np.mean(noise_only ** 2))

    total = TRIALS * BITS_PER_TRIAL
    settings = [("baseline", BAUD, 0, None, baseline_errors)]
    settings += [("slow_guard", SLOW_BAUD, ms, None, error) for ms, error in guard_errors.items()]
    settings += [("equalizer", BAUD, 0, eps, error) for eps, error in equalized_errors.items()]
    return [
        {
            "method": method,
            "baud_in_active_symbol": baud,
            "guard_ms": guard_ms,
            "raw_payload_bps": 1 / (1 / baud + guard_ms / 1000),
            "epsilon": eps,
            "bit_errors": errors,
            "bits": total,
            "ber": errors / total,
            "improvement_percentage_points": 100 * (baseline_errors - errors) / total,
            "reference_waveform_snr_db": BAUD_SWEEP_SNR_DB,
            "mean_reference_noise_power": noise_power_sum / TRIALS,
            "mean_eq_output_noise_power": equalized_noise[eps] / TRIALS if eps is not None else None,
            "eq_wideband_noise_gain_db": 10 * np.log10(equalized_noise[eps] / noise_power_sum)
            if eps is not None else None,
            "fs_hz": FS,
            "fc_hz": FC1,
            "alignment_samples": delay,
            "ir_file": ir_path.name,
            "trials": TRIALS,
            "bits_per_trial": BITS_PER_TRIAL,
            "seed": SEED,
        }
        for method, baud, guard_ms, eps, errors in settings
    ]


def save_figure(rows: list[dict], stem: Path) -> None:
    plt.rcParams.update({"font.size": 14, "axes.titlesize": 16})
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 5.8), layout="constrained")
    slow = [row for row in rows if row["method"] == "slow_guard"]
    equalized = [row for row in rows if row["method"] == "equalizer"]
    baseline = rows[0]
    selected_eq = next(row for row in equalized if row["epsilon"] == DEFAULT_EPS)
    left.plot([r["raw_payload_bps"] for r in slow], [r["ber"] for r in slow],
              "o-", color="#00765d", linewidth=2, label=f"{SLOW_BAUD} baud, varied guard")
    left.scatter(baseline["raw_payload_bps"], baseline["ber"], marker="s", s=70,
                 color="#a83d24", label=f"{BAUD} baud, phase only")
    left.scatter(selected_eq["raw_payload_bps"], selected_eq["ber"], marker="D", s=75,
                 color="#12609c", label=rf"Equalizer, $\epsilon={DEFAULT_EPS}$")
    label_offsets = {0: (0, 10), 10: (12, -20), 20: (0, 10), 40: (-5, -20)}
    for row in slow:
        left.annotate(f"{row['guard_ms']} ms", (row["raw_payload_bps"], row["ber"]),
                      xytext=label_offsets[row["guard_ms"]], textcoords="offset points",
                      ha="center", fontsize=14)
    left.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left.set(xlabel="Raw payload rate (bit/s)", ylabel="Bit error rate",
             title="BER and payload rate", xlim=(7, BAUD + 6),
             ylim=(-0.065, max(0.54, 1.16 * max(row["ber"] for row in rows))))
    left.legend(loc="upper left", framealpha=0.95)
    right.axhline(0, color="#666666", linestyle="--", linewidth=1)
    right.plot([row["epsilon"] for row in equalized],
               [row["eq_wideband_noise_gain_db"] for row in equalized],
               "D-", color="#12609c", linewidth=2)
    right.set(xscale="log", xlabel=r"Equalizer regularization $\epsilon$",
              ylabel="Output / input noise power (dB)", title="Wideband noise gain")
    right.set_xticks(EPSILONS, [f"{eps:g}" for eps in EPSILONS])
    right.xaxis.set_minor_formatter(NullFormatter())
    for ax in (left, right):
        ax.grid(axis="y", alpha=0.25)
    fig.suptitle("Echo countermeasures on one measured classroom response", fontsize=19)
    fig.supxlabel(f"{rows[0]['bits']:,} bits per point. Shared receiver noise variance.",
                  fontsize=14)
    fig.savefig(stem.with_suffix(".png"), dpi=300)
    fig.savefig(stem.with_suffix(".pdf"))
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ir", type=Path, required=True, help="A's 48 kHz impulse response (.npy)")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    rows = run_experiment(args.ir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    stem = args.output_dir / "result_D2_echo_mitigation_v1"
    with stem.with_suffix(".csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    save_figure(rows, stem)
    for row in rows:
        print(f"{row['method']:<10} | guard={row['guard_ms']:2} ms | eps={str(row['epsilon']):>5} | "
              f"{row['raw_payload_bps']:6.2f} bit/s | {row['bit_errors']}/{row['bits']} errors | "
              f"BER={row['ber']:.4%} | noise gain={row['eq_wideband_noise_gain_db']}")


if __name__ == "__main__":
    main()
