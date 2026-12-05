r"""用途：比较同一比特序列的矩形/Hann平滑BPSK及带外功率。

输入：公共参数、固定随机种子；无需录音。
输出：materials/C/05_pulse/下的图、CSV、JSON和完整波形NPZ。
运行：.venv\Scripts\python.exe -W error -m C_modem.pulse_experiment
"""

import csv
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT.parent / "cache" / "matplotlib"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import fftconvolve, welch, windows

from common.constants import FS, FC1, FC2, BAUD, BAUD_MIN, BAUD_MAX
from common.modem import modulate, demodulate


OUTPUT = ROOT / "materials" / "C" / "05_pulse"
SEED = 20261204
N_BITS = 512
CHECK_BITS = 128
PSD_SEGMENT_SECONDS = 1.0
BAND_HALF_WIDTH_BAUD = 3
DISPLAY_SYMBOLS = 12
PSD_PLOT_FLOOR = 1e-12


def make_signals(bits, fc=FC1, baud=BAUD, fs=FS):
    """返回矩形/平滑基带、对应已调波形及Hann核；离线居中卷积。"""
    rectangular = modulate(bits, fc, baud, fs)  # 复用公共参数/比特检查。
    sps = round(fs / baud)
    baseband = np.repeat(2.0 * np.asarray(bits, dtype=np.float64) - 1.0, sps)
    half = sps // 2
    kernel = windows.hann(2 * half + 1, sym=True)
    kernel /= kernel.sum()
    if baseband.size:
        padded = np.pad(baseband, (half, half), mode="edge")
        smooth = fftconvolve(padded, kernel, mode="valid")
    else:
        smooth = baseband.copy()
    time = np.arange(baseband.size, dtype=np.float64) / fs
    smoothed_signal = smooth * np.cos(2 * np.pi * fc * time)
    return baseband, smooth, rectangular, smoothed_signal, kernel


def write_csv(name, rows):
    with (OUTPUT / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def metrics(frequency, psd, fc, half_width):
    df = float(frequency[1] - frequency[0])
    total = float(psd.sum() * df)
    normalized = psd / total
    distance = np.abs(frequency - fc)
    oob = float(psd[distance > half_width].sum() / psd.sum())
    order = np.argsort(distance, kind="stable")
    cumulative = np.cumsum(psd[order]) / psd.sum()
    radius = float(distance[order[np.searchsorted(cumulative, 0.99)]])
    assert abs(normalized.sum() * df - 1) < 1e-12
    return normalized, dict(welch_total_power=total, out_of_band_fraction=oob,
                            symmetric_99_percent_bandwidth_hz=2 * radius)


def figure(title, subtitle):
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    fig.subplots_adjust(left=0.13, right=0.96, bottom=0.15, top=0.68)
    fig.suptitle(title, fontsize=18, y=0.97)
    fig.text(0.5, 0.90, subtitle, ha="center", fontsize=14)
    ax.grid(axis="y", color="#D9DEE5", linewidth=0.6)
    ax.set_axisbelow(True)
    return fig, ax


def export(fig, stem):
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.86), ncol=2,
               frameon=False, fontsize=14)
    fig.canvas.draw()
    layout = dict(figure_inches=list(fig.get_size_inches()),
                  axes_bounds=list(fig.axes[0].get_position().bounds),
                  panel_alignment="not applicable: single panel")
    (OUTPUT / f"{stem}.layout.json").write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    fig.savefig(OUTPUT / f"{stem}.png", dpi=300)
    fig.savefig(OUTPUT / f"{stem}.pdf")
    fig.savefig(OUTPUT / f"{stem}.svg")
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    bits = rng.integers(0, 2, N_BITS, dtype=np.int8)
    base, smooth_base, rectangular, smoothed, kernel = make_signals(bits)
    assert base.shape == smooth_base.shape == rectangular.shape == smoothed.shape
    assert np.max(np.abs(smooth_base)) <= 1 + 1e-12
    assert np.max(np.abs(smoothed)) <= 1 + 1e-12
    checks = []
    for fc in (FC1, FC2):
        for baud in (BAUD_MIN, BAUD, 100, BAUD_MAX):
            cases = dict(random=rng.integers(0, 2, CHECK_BITS, dtype=np.int8),
                         all_zero=np.zeros(CHECK_BITS, dtype=np.int8),
                         all_one=np.ones(CHECK_BITS, dtype=np.int8),
                         alternating=(np.arange(CHECK_BITS) % 2).astype(np.int8))
            for case, source in cases.items():
                b, sb, rect, shaped, _ = make_signals(source, fc, baud)
                if case in ("all_zero", "all_one"):
                    np.testing.assert_allclose(sb, b, atol=1e-12)
                re = int(np.count_nonzero(demodulate(rect, fc, baud) != source))
                se = int(np.count_nonzero(demodulate(shaped, fc, baud) != source))
                checks.append(dict(carrier_hz=fc, baud=baud, case=case, bits=CHECK_BITS,
                                   rectangular_errors=re, smoothed_errors=se))
    write_csv("demodulation_checks.csv", checks)
    assert all(row["rectangular_errors"] == row["smoothed_errors"] == 0 for row in checks)

    segment = round(PSD_SEGMENT_SECONDS * FS)
    settings = dict(fs=FS, window="hann", nperseg=segment, noverlap=segment // 2,
                    detrend=False, scaling="density")
    frequency, rect_psd = welch(rectangular, **settings)
    sfreq, smooth_psd = welch(smoothed, **settings)
    np.testing.assert_array_equal(frequency, sfreq)
    half_width = BAND_HALF_WIDTH_BAUD * BAUD
    rect_norm, rect_metrics = metrics(frequency, rect_psd, FC1, half_width)
    smooth_norm, smooth_metrics = metrics(frequency, smooth_psd, FC1, half_width)
    assert 0 < smooth_metrics["out_of_band_fraction"] < rect_metrics["out_of_band_fraction"] < 1
    reduction_db = float(10 * np.log10(rect_metrics["out_of_band_fraction"] /
                                      smooth_metrics["out_of_band_fraction"]))
    rect_errors = int(np.count_nonzero(demodulate(rectangular, FC1, BAUD) != bits))
    smooth_errors = int(np.count_nonzero(demodulate(smoothed, FC1, BAUD) != bits))
    assert rect_errors == smooth_errors == 0
    assert reduction_db > 0
    assert smooth_metrics["symmetric_99_percent_bandwidth_hz"] < rect_metrics["symmetric_99_percent_bandwidth_hz"]
    summary = dict(seed=SEED, bits=N_BITS, fs_hz=FS, carrier_hz=FC1, baud=BAUD,
                   duration_s=len(rectangular) / FS,
                   smoothing="Unit-sum symmetric Hann convolution of rectangular baseband; edge padding; offline centered alignment",
                   kernel_samples=len(kernel), kernel_span_s=(len(kernel) - 1) / FS,
                   psd_method="One-sided Welch; Hann analysis window; no detrending; density scaling",
                   welch_segment_samples=segment, overlap_samples=segment // 2,
                   welch_segments=(len(rectangular) - segment) // (segment // 2) + 1,
                   frequency_resolution_hz=float(frequency[1] - frequency[0]),
                   normalization="Each PSD integrates to unit total power across all one-sided frequencies",
                   in_band_half_width_hz=half_width, rectangular=rect_metrics, smoothed=smooth_metrics,
                   raw_rectangular_mean_square=float(np.mean(rectangular ** 2)),
                   raw_smoothed_mean_square=float(np.mean(smoothed ** 2)),
                   out_of_band_fraction_reduction_db=reduction_db,
                   main_rectangular_bit_errors=rect_errors, main_smoothed_bit_errors=smooth_errors,
                   compatibility_cases=len(checks), compatibility_bits_per_method=sum(row["bits"] for row in checks),
                   all_compatibility_cases_passed=True,
                   scope="Single fixed-seed descriptive PSD comparison; noiseless known timing/phase; no acoustic test")
    (OUTPUT / "pulse_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    np.save(OUTPUT / "source_bits.npy", bits)
    np.savez_compressed(OUTPUT / "baseband_data.npz", time_s=np.arange(base.size) / FS,
                        rectangular_baseband=base, smoothed_baseband=smooth_base, kernel=kernel)
    np.savez_compressed(OUTPUT / "rectangular_passband.npz", signal=rectangular)
    np.savez_compressed(OUTPUT / "smoothed_passband.npz", signal=smoothed)
    write_csv("psd_all_frequencies.csv", [dict(frequency_hz=float(f), rectangular_psd=float(r),
                                               smoothed_psd=float(s), rectangular_unit_power_psd=float(rn),
                                               smoothed_unit_power_psd=float(sn))
                                           for f, r, s, rn, sn in zip(frequency, rect_psd, smooth_psd, rect_norm, smooth_norm)])
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"],
                         "font.size": 14, "axes.labelsize": 14,
                         "xtick.labelsize": 14, "ytick.labelsize": 14,
                         "pdf.fonttype": 42, "svg.fonttype": "none",
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = figure("Hann smoothing softens symbol transitions",
                     "Simulation | Same bits | 50 baud | One-symbol-wide smoothing kernel")
    show = DISPLAY_SYMBOLS * round(FS / BAUD)
    time_ms = np.arange(show + 1) / FS * 1000
    ax.step(time_ms, base[:show + 1], where="post", color="#757D89", linewidth=1.8,
            label="Rectangular baseband")
    ax.plot(time_ms, smooth_base[:show + 1], color="#2463A0", linewidth=2.2,
            label="Hann-smoothed baseband")
    ax.set(xlabel="Time (ms)", ylabel="Baseband amplitude (a.u.)",
           xlim=(0, time_ms[-1]), ylim=(-1.15, 1.15))
    export(fig, "01_baseband_comparison")

    fig, ax = figure("Hann smoothing reduces relative out-of-band power",
                     "Simulation | Same 512-bit sequence | Each PSD normalized to unit total power")
    delta = frequency - FC1
    ax.plot(delta, 10 * np.log10(np.maximum(rect_norm, PSD_PLOT_FLOOR)),
            color="#757D89", linewidth=1.4, label="Rectangular BPSK")
    ax.plot(delta, 10 * np.log10(np.maximum(smooth_norm, PSD_PLOT_FLOOR)),
            color="#2463A0", linewidth=1.8, label="Hann-smoothed BPSK")
    ax.axvline(-half_width, color="#AF6C28", linestyle=":", linewidth=1.3,
               label=f"Band boundary: ±{half_width} Hz")
    ax.axvline(half_width, color="#AF6C28", linestyle=":", linewidth=1.3)
    ax.set(xlabel="Frequency offset from carrier (Hz)", ylabel="Power-normalized PSD (dB/Hz)",
           xlim=(-500, 500), ylim=(-125, -5), xticks=np.arange(-400, 401, 200))
    export(fig, "02_spectrum_comparison")
    print(json.dumps(summary, indent=2))
    print("PASS: pulse comparison, unit-power PSD and all noiseless compatibility cases")


if __name__ == "__main__":
    main()
