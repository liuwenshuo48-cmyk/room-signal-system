r"""用途：DSB-SC 相干解调和载波相位差实验（纯软件仿真）。

输入：脚本顶部参数及 common.constants 的 FS、FC1；无需录音。
输出：materials/C/01_phase/ 中的 CSV、NPZ、JSON、PNG、PDF。
运行：仓库根目录 .venv\Scripts\python.exe -m C_modem.phase_experiment
"""

import csv
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# 项目缓存保存在用户指定的工作目录中，避免写入个人目录。
os.environ.setdefault("MPLCONFIGDIR", str(ROOT.parent / "cache" / "matplotlib"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import butter, sosfiltfilt

from common.constants import FC1, FS


DURATION = 1.2
EDGE_SECONDS = 0.1
MESSAGE_FREQUENCIES = (100.0, 200.0)
MESSAGE_WEIGHTS = (0.7, 0.3)
LOWPASS_HZ = 500.0
FILTER_ORDER = 6
PHASE_STEP_DEG = 5
SHOW_PHASES = (0, 90, 180)
VIEW_START_SECONDS = 0.2
VIEW_SECONDS = 0.03
ERROR_LIMIT = 1e-3
OUTPUT = ROOT / "materials" / "C" / "01_phase"


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def make_figure(title, subtitle):
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    fig.subplots_adjust(left=0.13, right=0.96, bottom=0.15, top=0.68)
    fig.suptitle(title, fontsize=18, y=0.97)
    fig.text(0.5, 0.90, subtitle, ha="center", fontsize=14)
    ax.grid(axis="y", color="#D9DEE5", linewidth=0.6)
    ax.set_axisbelow(True)
    return fig, ax


def save_figure(fig, stem):
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.86), ncol=2,
               frameon=False, fontsize=14)
    fig.canvas.draw()
    # 每张图只有一个绘图区，多面板对齐不适用。
    layout = dict(figure_inches=list(fig.get_size_inches()),
                  axes_bounds=list(fig.axes[0].get_position().bounds),
                  panel_alignment="not applicable: single panel")
    (OUTPUT / f"{stem}.layout.json").write_text(
        json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    fig.savefig(OUTPUT / f"{stem}.png", dpi=300)
    fig.savefig(OUTPUT / f"{stem}.pdf")
    fig.savefig(OUTPUT / f"{stem}.svg")
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    t = np.arange(round(FS * DURATION), dtype=np.float64) / FS
    message = sum(weight * np.cos(2 * np.pi * frequency * t)
                  for frequency, weight in zip(MESSAGE_FREQUENCIES, MESSAGE_WEIGHTS))
    transmitted = message * np.cos(2 * np.pi * FC1 * t)
    lowpass = butter(FILTER_ORDER, LOWPASS_HZ, fs=FS, output="sos")
    edge = round(EDGE_SECONDS * FS)
    valid = slice(edge, len(t) - edge)
    reference = message[valid]
    energy = float(reference @ reference)
    message_rms = float(np.sqrt(np.mean(reference ** 2)))
    rows, recovered = [], {}

    for phase_deg in range(0, 361, PHASE_STEP_DEG):
        phase_rad = np.deg2rad(phase_deg)
        mixed = 2 * transmitted * np.cos(2 * np.pi * FC1 * t + phase_rad)
        output = sosfiltfilt(lowpass, mixed)
        gain = float(output[valid] @ reference / energy)
        amplitude = float(np.sqrt(np.mean(output[valid] ** 2)) / message_rms)
        theory = float(np.cos(phase_rad))
        rows.append(dict(phase_deg=phase_deg, theory_gain=theory,
                         simulated_gain=gain, theory_amplitude=abs(theory),
                         simulated_rms_ratio=amplitude,
                         gain_error=abs(gain - theory),
                         amplitude_error=abs(amplitude - abs(theory))))
        if phase_deg in SHOW_PHASES:
            recovered[phase_deg] = output

    max_gain_error = max(row["gain_error"] for row in rows)
    max_amplitude_error = max(row["amplitude_error"] for row in rows)
    recovery_nrmse = float(np.linalg.norm(recovered[0][valid] - reference)
                           / np.linalg.norm(reference))
    assert len(rows) == 73
    assert np.isfinite(transmitted).all() and np.max(np.abs(transmitted)) <= 1
    assert max_gain_error < ERROR_LIMIT, max_gain_error
    assert max_amplitude_error < ERROR_LIMIT, max_amplitude_error
    assert recovery_nrmse < ERROR_LIMIT, recovery_nrmse
    assert np.allclose(recovered[180][valid], -recovered[0][valid], atol=1e-9)
    assert rows[18]["simulated_rms_ratio"] < ERROR_LIMIT  # 90 degrees
    assert abs(rows[0]["simulated_gain"] - rows[-1]["simulated_gain"]) < 1e-9

    write_csv(OUTPUT / "phase_response.csv", rows)
    np.savez_compressed(OUTPUT / "waveforms.npz", time_s=t, message=message,
                        transmitted=transmitted,
                        **{f"recovered_{key}_deg": value for key, value in recovered.items()})
    start = round(VIEW_START_SECONDS * FS)
    stop = start + round(VIEW_SECONDS * FS) + 1
    write_csv(OUTPUT / "recovery_window.csv", [
        dict(time_ms=(t[index] - t[start]) * 1000, message=message[index],
             recovered_0_deg=recovered[0][index],
             recovered_90_deg=recovered[90][index],
             recovered_180_deg=recovered[180][index])
        for index in range(start, stop)])

    summary = dict(experiment="DSB-SC coherent demodulation: software simulation",
                   fs_hz=FS, carrier_hz=FC1, duration_s=DURATION,
                   message_frequencies_hz=list(MESSAGE_FREQUENCIES),
                   message_weights=list(MESSAGE_WEIGHTS),
                   lowpass_hz=LOWPASS_HZ, filter_order=FILTER_ORDER,
                   filter_method="Butterworth SOS, forward-backward (offline)",
                   excluded_edge_s_each=EDGE_SECONDS,
                   evaluated_samples=len(reference), phase_points=len(rows),
                   max_gain_error=max_gain_error,
                   max_amplitude_error=max_amplitude_error,
                   recovery_0_deg_nrmse=recovery_nrmse,
                   selected_results=[row for row in rows if row["phase_deg"] in (0, 45, 90, 180, 270, 360)],
                   checks_passed=True,
                   limitations="No noise, no room channel, no carrier frequency offset; not an acoustic test")
    (OUTPUT / "phase_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    plt.rcParams.update({"font.family": "sans-serif",
                         "font.sans-serif": ["DejaVu Sans"],
                         "font.size": 14, "axes.labelsize": 14,
                         "xtick.labelsize": 14, "ytick.labelsize": 14,
                         "pdf.fonttype": 42, "svg.fonttype": "none",
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = make_figure("Phase mismatch attenuates or reverses the recovered signal",
                          "Simulation | DSB-SC | 4 kHz carrier | 48 kHz sampling")
    x = (t[start:stop] - t[start]) * 1000
    ax.plot(x, message[start:stop], color="#535965", linewidth=3, label="Original message")
    for phase, color, style in ((0, "#2463A0", "--"), (90, "#AD7A22", ":"),
                                 (180, "#AF514A", "-")):
        ax.plot(x, recovered[phase][start:stop], color=color, linestyle=style,
                linewidth=1.9, label=f"Recovered: {phase}°")
    ax.set(xlabel="Time in displayed window (ms)", ylabel="Signal amplitude (a.u.)",
           xlim=(0, VIEW_SECONDS * 1000), ylim=(-1.15, 1.15))
    save_figure(fig, "01_signal_recovery")

    fig, ax = make_figure("Signed gain follows cos(φ); amplitude follows |cos(φ)|",
                          "Simulation | 73 phase settings | Filter edges excluded")
    degrees = np.array([row["phase_deg"] for row in rows])
    theory_degrees = np.linspace(0, 360, 721)
    cos_phi = np.cos(np.deg2rad(theory_degrees))
    ax.plot(theory_degrees, cos_phi, color="#2463A0", linewidth=2, label="Gain: theory")
    ax.plot(degrees, [row["simulated_gain"] for row in rows], linestyle="none",
            marker="o", markersize=4, markerfacecolor="none", color="#2463A0",
            label="Gain: simulation")
    ax.plot(theory_degrees, np.abs(cos_phi), color="#AD7A22", linestyle="--",
            linewidth=2, label="Amplitude: theory")
    ax.plot(degrees, [row["simulated_rms_ratio"] for row in rows], linestyle="none",
            marker="s", markersize=3, markerfacecolor="none", color="#AD7A22",
            label="Amplitude: simulation")
    ax.set(xlabel="Receiver carrier phase offset (degrees)",
           ylabel="Normalized gain / amplitude", xlim=(0, 360), ylim=(-1.15, 1.15),
           xticks=np.arange(0, 361, 45))
    save_figure(fig, "02_phase_response")
    print(json.dumps({key: summary[key] for key in
                     ("phase_points", "max_gain_error", "max_amplitude_error",
                      "recovery_0_deg_nrmse", "checks_passed")}, indent=2))
    print("PASS: phase experiment; figures and source data saved to materials/C/01_phase")


if __name__ == "__main__":
    main()
