from pathlib import Path
import csv
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import correlate, correlation_lags

root = Path(__file__).resolve().parent.parent
source = root / "B_reverb/real_v1"
eq_dir = source / "equalization"

output = source / "snr_final"
output.mkdir(parents=True, exist_ok=True)

x, fs = sf.read(root / "B_reverb/inputs/dry.wav")

if fs != 48000 or x.ndim != 1:
    raise ValueError("Invalid reference audio.")

records = []


# Apply the same evaluation method to every signal
def evaluate(signal, reference):

    signal = np.asarray(signal, dtype=np.float64)

    if signal.ndim != 1 or not np.all(np.isfinite(signal)):
        raise ValueError("Invalid signal.")

    corr = correlate(signal, reference, method="fft")

    lags = correlation_lags(
        len(signal), len(reference)
    )

    mask = np.abs(lags) <= int(0.1 * fs)

    delay = int(
        lags[mask][np.argmax(np.abs(corr[mask]))]
    )

    # Time alignment with zero padding
    aligned = np.zeros(len(reference))

    start = max(delay, 0)
    target_start = max(-delay, 0)

    length = min(
        len(signal) - start,
        len(reference) - target_start
    )

    if length > 0:
        aligned[target_start:target_start + length] = (
            signal[start:start + length]
        )

    # Least-squares amplitude matching
    gain = np.dot(aligned, reference) / (
        np.dot(aligned, aligned) + 1e-12
    )

    matched = gain * aligned
    error = reference - matched

    snr = 10 * np.log10(
        np.sum(reference ** 2) /
        (np.sum(error ** 2) + 1e-12)
    )

    return delay, gain, snr


for room in ["classroom", "corridor"]:

    for condition in ["original", "noise_20dB"]:

        if condition == "original":

            before = np.load(
                source / f"convolution_{room}.npy"
            )

            after_path = (
                eq_dir / f"equalized_{room}.wav"
            )

        else:

            before = np.load(
                eq_dir / "controlled_noise" /
                f"noisy_{room}.npy"
            )

            after_path = (
                eq_dir / "controlled_noise" /
                f"equalized_{room}.wav"
            )

        after, fs_after = sf.read(after_path)

        if fs_after != fs:
            raise ValueError("Sample rate mismatch.")

        delay_before, gain_before, snr_before = (
            evaluate(before, x)
        )

        delay_after, gain_after, snr_after = (
            evaluate(after, x)
        )

        improvement = snr_after - snr_before

        records.append([
            room,
            condition,
            delay_before,
            delay_after,
            gain_before,
            gain_after,
            snr_before,
            snr_after,
            improvement
        ])

        print(f"\n===== {room.upper()} / {condition} =====")

        print(f"Delay before: {delay_before} samples")
        print(f"Delay after: {delay_after} samples")
        print(f"SNR before: {snr_before:.6f} dB")
        print(f"SNR after: {snr_after:.6f} dB")
        print(f"Improvement: {improvement:.6f} dB")


# Save unified evaluation results
with open(
    output / "final_snr_comparison.csv",
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Room",
        "Condition",
        "Delay_before_samples",
        "Delay_after_samples",
        "Gain_before",
        "Gain_after",
        "SNR_before_dB",
        "SNR_after_dB",
        "Improvement_dB"
    ])

    writer.writerows(records)


# Plot final comparison
plt.rcParams.update({"font.size": 14})

labels = [
    "Classroom\nNo added noise",
    "Classroom\n20 dB noise",
    "Corridor\nNo added noise",
    "Corridor\n20 dB noise"
]

positions = np.arange(len(records))

before_values = [r[6] for r in records]
after_values = [r[7] for r in records]

fig, ax = plt.subplots(figsize=(13, 7))

bars1 = ax.bar(
    positions - 0.18,
    before_values,
    width=0.36,
    label="Before equalization"
)

bars2 = ax.bar(
    positions + 0.18,
    after_values,
    width=0.36,
    label="After equalization"
)

ax.bar_label(bars1, fmt="%.2f", padding=3)
ax.bar_label(bars2, fmt="%.2f", padding=3)

ax.set_xticks(positions)
ax.set_xticklabels(labels)

ax.set_ylabel("Reconstruction SNR (dB)")
ax.set_title("Unified SNR Evaluation")
ax.legend()
ax.grid(axis="y", alpha=0.3)
ax.margins(y=0.15)

fig.tight_layout()

fig.savefig(
    output / "final_snr_comparison.png",
    dpi=300
)


# Document the evaluation protocol
notes = """
Final SNR evaluation protocol

Reference: original dry audio.
Sample rate: 48000 Hz.

Before and after equalization:
1. Maximum absolute cross-correlation alignment.
2. Delay search range: +/- 100 ms.
3. Zero padding to match reference length.
4. Least-squares amplitude matching.
5. Reconstruction SNR calculation.

The experiment uses measured room impulse responses
for offline convolution and known-IR inverse filtering.

The results do not represent actual over-the-air
recovery performance.

The 20 dB noise condition is a controlled experiment
using artificially added white noise.

Existing equalized WAV outputs are evaluated.
The original regularization parameters and experiment
results are preserved without modification.

This evaluation supersedes previous SNR summary
values for the final before-and-after comparison.
"""

(output / "evaluation_protocol.txt").write_text(
    notes.strip(), encoding="utf-8"
)

print("\nUnified SNR evaluation completed successfully!")
print(f"Results saved to: {output}")

plt.show()