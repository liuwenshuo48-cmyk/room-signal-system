# Member B: check_alignment; inputs and outputs are relative to repository root.
# Input: B_reverb/inputs (prepared dry audio and frozen A IR); outputs: B_reverb/real_v1.
# Run: python B_reverb/check_alignment.py
from pathlib import Path
import csv
import numpy as np
import soundfile as sf
from scipy.signal import correlate, correlation_lags

root = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root))
from common.constants import FS
source = root / "B_reverb/real_v1"

x, fs = sf.read(root / "B_reverb/inputs/dry.wav")

records = []


def calculate_snr(signal, reference):
    gain = np.dot(signal, reference) / (
        np.dot(signal, signal) + 1e-12
    )

    error = reference - gain * signal

    return 10 * np.log10(
        np.sum(reference ** 2) /
        (np.sum(error ** 2) + 1e-12)
    )


def align_signal(signal, delay):
    padded = np.pad(
        signal, (max(-delay, 0), len(x))
    )
    start = max(delay, 0)
    return padded[start:start + len(x)]


for room in ["classroom", "corridor"]:

    h = np.load(source / f"ir_{room}_mean.npy")
    y = np.load(source / f"convolution_{room}.npy")

    peak_delay = np.argmax(np.abs(h))

    corr = correlate(y, x, method="fft")
    lags = correlation_lags(len(y), len(x))

    # Search within 100 ms
    mask = np.abs(lags) <= int(0.1 * fs)

    best_delay = lags[mask][
        np.argmax(np.abs(corr[mask]))
    ]

    snr_peak = calculate_snr(
        align_signal(y, peak_delay), x
    )

    snr_corr = calculate_snr(
        align_signal(y, best_delay), x
    )

    restored, fs_eq = sf.read(
        source / "equalization" /
        f"equalized_{room}.wav"
    )

    if fs_eq != fs or len(restored) != len(x):
        raise ValueError("Audio format mismatch.")

    snr_after = calculate_snr(restored, x)

    records.append([
        room, peak_delay, best_delay,
        snr_peak, snr_corr, snr_after,
        snr_after - snr_corr
    ])

    print(f"\n===== {room.upper()} =====")
    print(f"Peak delay: {peak_delay} samples")
    print(f"Correlation delay: {best_delay} samples")
    print(f"Peak-aligned SNR: {snr_peak:.4f} dB")
    print(f"Correlation-aligned SNR: {snr_corr:.4f} dB")
    print(f"Equalized SNR: {snr_after:.4f} dB")
    print(f"Improvement: {snr_after-snr_corr:.4f} dB")


with open(
    source / "alignment_check.csv",
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Room",
        "Peak_delay_samples",
        "Correlation_delay_samples",
        "Peak_aligned_SNR_dB",
        "Correlation_aligned_SNR_dB",
        "Equalized_SNR_dB",
        "Improvement_dB"
    ])

    writer.writerows(records)

print("\nAlignment check completed successfully!")