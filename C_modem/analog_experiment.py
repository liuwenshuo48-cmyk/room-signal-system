r"""用途：440 Hz DSB-SC时域/频谱/相位及1、5、20 Hz频偏拍频实验。

输入：公共FS、FC1及脚本顶部的本实验参数，无需录音。
输出：materials/C/04_analog/中的图、CSV、JSON、完整波形NPZ。
运行：仓库根目录 .venv\Scripts\python.exe -W error -m C_modem.analog_experiment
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
from scipy.signal import butter, sosfiltfilt

from common.constants import FS, FC1


OUTPUT = ROOT / "materials" / "C" / "04_analog"
MESSAGE_HZ = 440.0
AMPLITUDE = 0.8
DURATION_S = 4.0
EDGE_S = 1.0
LOWPASS_HZ = 1200.0
ENVELOPE_LOWPASS_HZ = 100.0
FILTER_ORDER = 6
PHASES_DEG = (0, 30, 60, 90)
OFFSETS_HZ = (1, 5, 20)
ERROR_LIMIT = 1e-3


def write_csv(name, rows):
    with (OUTPUT / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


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
    (OUTPUT / f"{stem}.layout.json").write_text(
        json.dumps(layout, indent=2) + "\n", encoding="utf-8")
    fig.savefig(OUTPUT / f"{stem}.png", dpi=300)
    fig.savefig(OUTPUT / f"{stem}.pdf")
    fig.savefig(OUTPUT / f"{stem}.svg")
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    t = np.arange(round(DURATION_S * FS), dtype=np.float64) / FS
    base_sine = np.sin(2 * np.pi * MESSAGE_HZ * t)
    message = AMPLITUDE * base_sine
    transmitted = message * np.cos(2 * np.pi * FC1 * t)
    lowpass = butter(FILTER_ORDER, LOWPASS_HZ, fs=FS, output="sos")
    envelope_filter = butter(FILTER_ORDER, ENVELOPE_LOWPASS_HZ, fs=FS, output="sos")
    edge = round(EDGE_S * FS)
    valid = slice(edge, len(t) - edge)
    reference = message[valid]
    reference_norm = np.linalg.norm(reference)
    frequency = np.fft.fftshift(np.fft.fftfreq(t.size, 1 / FS))
    message_spectrum = np.abs(np.fft.fftshift(np.fft.fft(message))) / t.size
    modulated_spectrum = np.abs(np.fft.fftshift(np.fft.fft(transmitted))) / t.size
    peaks = []
    for hz in (-FC1 - MESSAGE_HZ, -FC1 + MESSAGE_HZ, -MESSAGE_HZ,
               MESSAGE_HZ, FC1 - MESSAGE_HZ, FC1 + MESSAGE_HZ):
        index = int(np.argmin(np.abs(frequency - hz)))
        expected_message = AMPLITUDE / 2 if abs(hz) == MESSAGE_HZ else 0.0
        expected_modulated = AMPLITUDE / 4 if abs(hz) != MESSAGE_HZ else 0.0
        assert abs(message_spectrum[index] - expected_message) < 1e-9
        assert abs(modulated_spectrum[index] - expected_modulated) < 1e-9
        peaks.append(dict(frequency_hz=float(frequency[index]),
                          message_two_sided_amplitude=float(message_spectrum[index]),
                          modulated_two_sided_amplitude=float(modulated_spectrum[index])))
    write_csv("spectrum_peaks.csv", peaks)

    phases = []
    for degrees in PHASES_DEG:
        recovered = sosfiltfilt(lowpass, 2 * transmitted * np.cos(
            2 * np.pi * FC1 * t + np.deg2rad(degrees)))
        gain = float(recovered[valid] @ reference / (reference @ reference))
        theory = float(np.cos(np.deg2rad(degrees)))
        error = float(np.linalg.norm(recovered[valid] - reference * theory) / reference_norm)
        assert abs(gain - theory) < ERROR_LIMIT and error < ERROR_LIMIT
        phases.append(dict(phase_deg=degrees, theory_gain=theory,
                           simulated_gain=gain, waveform_nrmse=error))
    write_csv("phase_440.csv", phases)
    np.savez_compressed(OUTPUT / "modulation_data.npz", time_s=t,
                        message=message, transmitted=transmitted,
                        frequency_hz=frequency, message_spectrum=message_spectrum,
                        modulated_spectrum=modulated_spectrum)

    beat_rows = []
    beat_data = {}
    for offset in OFFSETS_HZ:
        recovered = sosfiltfilt(lowpass, 2 * transmitted * np.cos(2 * np.pi * (FC1 + offset) * t))
        expected_gain = np.cos(2 * np.pi * offset * t)
        expected_signal = message * expected_gain
        signed_envelope = sosfiltfilt(envelope_filter, 2 * recovered * base_sine / AMPLITUDE)
        error = float(np.linalg.norm(recovered[valid] - expected_signal[valid]) / reference_norm)
        envelope_error = float(np.max(np.abs(signed_envelope[valid] - expected_gain[valid])))
        envelope_fft = np.abs(np.fft.rfft(signed_envelope[valid] - np.mean(signed_envelope[valid])))
        frequencies = np.fft.rfftfreq(len(reference), 1 / FS)
        measured_hz = float(frequencies[np.argmax(envelope_fft[1:]) + 1])
        assert error < ERROR_LIMIT and envelope_error < ERROR_LIMIT
        assert abs(measured_hz - offset) < 1e-9
        beat_rows.append(dict(carrier_offset_hz=offset, measured_signed_beat_hz=measured_hz,
                              waveform_nrmse=error, max_signed_envelope_error=envelope_error))
        np.savez_compressed(OUTPUT / f"beat_{offset}_hz_data.npz", time_s=t,
                            recovered=recovered, expected_signal=expected_signal,
                            signed_envelope=signed_envelope, expected_gain=expected_gain)
        beat_data[offset] = (recovered, signed_envelope, expected_gain)
    write_csv("frequency_offset_results.csv", beat_rows)

    summary = dict(experiment="Deterministic 440 Hz DSB-SC simulation", fs_hz=FS,
                   message_hz=MESSAGE_HZ, message_amplitude=AMPLITUDE, carrier_hz=FC1,
                   duration_s=DURATION_S, excluded_edges_s_each=EDGE_S,
                   evaluated_samples=len(reference), lowpass_hz=LOWPASS_HZ,
                   envelope_lowpass_hz=ENVELOPE_LOWPASS_HZ, filter_order=FILTER_ORDER,
                   method="Butterworth SOS forward-backward offline filtering",
                   spectrum_normalization="two-sided abs(FFT)/N; no window; integer-period input",
                   mixer_gain=2, phase_results=phases, offset_results=beat_rows,
                   numerical_error_limit=ERROR_LIMIT, checks_passed=True,
                   limits="No noise, no room, no recording; offset demonstration is not offset compensation")
    (OUTPUT / "analog_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"],
                         "font.size": 14, "axes.labelsize": 14,
                         "xtick.labelsize": 14, "ytick.labelsize": 14,
                         "pdf.fonttype": 42, "svg.fonttype": "none",
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = figure("A 440 Hz message modulates the amplitude of a 4 kHz carrier",
                     "Simulation | DSB-SC | First 10 ms of the generated signals")
    shown = slice(0, round(0.01 * FS) + 1)
    ax.plot(t[shown] * 1000, transmitted[shown], color="#98A5B5", linewidth=1.0,
            label="Modulated signal")
    ax.plot(t[shown] * 1000, message[shown], color="#2463A0", linewidth=2,
            label="Original 440 Hz message")
    ax.set(xlabel="Time (ms)", ylabel="Signal amplitude (a.u.)", xlim=(0, 10), ylim=(-0.9, 0.9))
    export(fig, "01_time_domain")

    fig, ax = figure("Modulation shifts the 440 Hz tone to sidebands around ±4 kHz",
                     "Simulation | Two-sided spectrum | Peak locations: ±3560 and ±4440 Hz")
    ax.plot(frequency, message_spectrum, color="#2463A0", linewidth=1.7, label="Message spectrum")
    ax.plot(frequency, modulated_spectrum, color="#AF6C28", linewidth=1.7, label="Modulated spectrum")
    ax.set(xlabel="Frequency (Hz)", ylabel="Two-sided amplitude (a.u.)",
           xlim=(-6000, 6000), ylim=(0, 0.45), xticks=np.arange(-6000, 6001, 2000))
    ax.tick_params(axis="x", pad=9)
    export(fig, "02_frequency_shift")

    fig, ax = figure("The 440 Hz recovery gain follows cos(φ)",
                     "Simulation | Required phase settings: 0°, 30°, 60° and 90°")
    angles = np.linspace(0, 90, 361)
    ax.plot(angles, np.cos(np.deg2rad(angles)), color="#2463A0", linewidth=2, label="Theory")
    ax.plot([row["phase_deg"] for row in phases], [row["simulated_gain"] for row in phases],
            linestyle="none", marker="o", markersize=7, markerfacecolor="none",
            color="#AF6C28", label="Simulation")
    ax.set(xlabel="Receiver phase offset (degrees)", ylabel="Signed recovery gain",
           xlim=(-3, 93), ylim=(-0.06, 1.06), xticks=[0, 30, 60, 90])
    export(fig, "03_phase_440")

    for number, offset in enumerate(OFFSETS_HZ, 4):
        recovered, envelope, expected = beat_data[offset]
        view_duration = {1: 2.0, 5: 1.0, 20: 0.4}[offset]
        view = slice(edge, edge + round(view_duration * FS) + 1)
        fig, ax = figure(f"A {offset} Hz carrier mismatch creates a {offset} Hz signed beat",
                         "Simulation | Recovered 440 Hz signal and signed gain | Offline filtering")
        ax.plot(t[view], recovered[view] / AMPLITUDE, color="#B3BBC5", linewidth=0.6,
                label="Recovered signal / 0.8")
        ax.plot(t[view], envelope[view], color="#2463A0", linewidth=2.2,
                label="Extracted signed gain")
        ax.plot(t[view], expected[view], color="#AF6C28", linestyle="--", linewidth=1.6,
                label="Theory: cos(2πΔf t)")
        ax.set(xlabel="Time (s)", ylabel="Normalized signal / signed gain",
               xlim=(EDGE_S, EDGE_S + view_duration), ylim=(-1.15, 1.15))
        export(fig, f"{number:02d}_beat_{offset}_hz")
    print(json.dumps(dict(checks_passed=True, phases=phases, frequency_offsets=beat_rows), indent=2))
    print("PASS: 440 Hz modulation, spectrum peaks, phase and frequency-offset demonstrations")


if __name__ == "__main__":
    main()
