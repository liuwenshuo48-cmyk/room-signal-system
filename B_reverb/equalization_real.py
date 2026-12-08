# Member B: equalization_real; inputs and outputs are relative to repository root.
# Input: B_reverb/inputs (prepared dry audio and frozen A IR); outputs: B_reverb/real_v1.
# Run: python B_reverb/equalization_real.py
from pathlib import Path
import csv
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import welch
from scipy.fft import rfft, irfft, next_fast_len

root = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root))
from common.constants import FS
source = root / "B_reverb/real_v1"

output = source / "equalization"
output.mkdir(parents=True, exist_ok=True)

noise_output = output / "controlled_noise"
noise_output.mkdir(exist_ok=True)

x, fs = sf.read(root / "B_reverb/inputs/dry.wav")

if fs != FS or x.ndim != 1:
    raise ValueError("Audio must be 48 kHz mono.")

parameters = [
    0.00001, 0.0001, 0.001,
    0.01, 0.1, 1.0
]

rng = np.random.default_rng(42)

plt.rcParams.update({"font.size": 14})

records = []
summary = []
performance = {}


# Match amplitude with dry audio
def match_level(signal, reference):
    gain = np.dot(signal, reference) / (
        np.dot(signal, signal) + 1e-12
    )
    return signal * gain


# Reconstruction SNR
def reconstruction_snr(reference, signal):
    error = reference - signal

    return 10 * np.log10(
        np.sum(reference ** 2) /
        (np.sum(error ** 2) + 1e-12)
    )


# Controlled white noise
def add_noise(signal, snr_db):
    noise = rng.standard_normal(len(signal))

    signal_power = np.mean(signal ** 2)
    noise_power = signal_power / (10 ** (snr_db / 10))

    noise *= np.sqrt(
        noise_power / np.mean(noise ** 2)
    )

    return signal + noise


def save_audio(path, signal):
    peak = np.max(np.abs(signal))

    if peak > 0.95:
        signal = signal * 0.95 / peak

    sf.write(path, signal, fs, subtype="PCM_16")


# Run experiments for both rooms
for room in ["classroom", "corridor"]:

    h = np.load(source / f"ir_{room}_mean.npy")
    y = np.load(source / f"convolution_{room}.npy")

    # Direct sound delay
    delay = np.argmax(np.abs(h))

    nfft = next_fast_len(len(y))
    H = rfft(h, n=nfft)
    H_power = np.abs(H) ** 2

    cases = {
        "original": y,
        "noise_20dB": add_noise(y, 20)
    }

    for case, received in cases.items():

        folder = (
            output if case == "original"
            else noise_output
        )

        print(f"\n===== {room.upper()} / {case} =====")

        # Align direct sound for baseline comparison
        before = received[delay:delay + len(x)]
        before = match_level(before, x)

        snr_before = reconstruction_snr(x, before)

        Y = rfft(received, n=nfft)

        scores = []
        restored = {}

        for lam in parameters:

            reg = lam * np.max(H_power)

            G = np.conj(H) / (H_power + reg)

            recovered = irfft(Y * G, n=nfft)
            recovered = recovered[:len(x)]

            recovered = match_level(recovered, x)

            snr = reconstruction_snr(x, recovered)

            scores.append(snr)
            restored[lam] = recovered

            records.append([
                room, case, lam, reg,
                snr_before, snr,
                snr - snr_before
            ])

            print(
                f"Lambda={lam:g}: "
                f"SNR={snr:.4f} dB"
            )

        # Best result among tested parameters
        best_index = np.argmax(scores)
        best_lam = parameters[best_index]
        best_snr = scores[best_index]

        best = restored[best_lam]

        performance[(room, case)] = (
            snr_before, scores
        )

        save_audio(
            folder / f"equalized_{room}.wav",
            best
        )

        if case != "original":
            np.save(
                folder / f"noisy_{room}.npy",
                received
            )

            save_audio(
                folder / f"noisy_{room}.wav",
                received
            )

        # Frequency spectrum comparison
        fig, ax = plt.subplots(figsize=(12, 6))

        signals = [
            (x, "Dry audio"),
            (before, "Before equalization"),
            (best, "After equalization")
        ]

        for signal, label in signals:
            f, p = welch(
                signal, fs, nperseg=2048
            )

            ax.plot(
                f,
                10 * np.log10(p + 1e-12),
                label=label
            )

        ax.set_title(
            f"{room.title()} Equalization ({case})"
        )

        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("PSD (dB/Hz)")
        ax.set_xlim(0, 8000)
        ax.legend()
        ax.grid(alpha=0.3)

        fig.tight_layout()

        fig.savefig(
            folder / f"eq_{room}_spectrum.png",
            dpi=300
        )

        plt.close(fig)

        summary.append([
            room, case, snr_before,
            best_lam, best_snr,
            best_snr - snr_before
        ])

        print(f"Before: {snr_before:.4f} dB")
        print(f"Best lambda: {best_lam:g}")
        print(f"Best SNR: {best_snr:.4f} dB")
        print(
            f"Improvement: "
            f"{best_snr-snr_before:.4f} dB"
        )


# Parameter comparison figure
fig, axes = plt.subplots(
    1, 2, figsize=(14, 6)
)

for ax, room in zip(
    axes, ["classroom", "corridor"]
):

    for case, label in [
        ("original", "No added noise"),
        ("noise_20dB", "20 dB added noise")
    ]:

        before, scores = performance[(room, case)]

        ax.semilogx(
            parameters, scores,
            marker="o", label=label
        )

        ax.axhline(
            before,
            linestyle=":",
            alpha=0.5
        )

    ax.set_title(room.title())
    ax.set_xlabel("Relative regularization parameter")
    ax.set_ylabel("Reconstruction SNR (dB)")
    ax.legend()
    ax.grid(alpha=0.3)

fig.tight_layout()

fig.savefig(
    output / "real_equalization_parameter_comparison.png",
    dpi=300
)


# Save full results
with open(
    output / "equalization_full_results.csv",
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Room", "Condition",
        "Relative_lambda", "Actual_epsilon",
        "SNR_before_dB", "SNR_after_dB",
        "Improvement_dB"
    ])

    writer.writerows(records)


# Save best results
with open(
    output / "equalization_summary.csv",
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Room", "Condition",
        "SNR_before_dB", "Best_lambda",
        "Best_SNR_dB", "Improvement_dB"
    ])

    writer.writerows(summary)

print("\n===== FINAL SUMMARY =====")

for row in summary:
    room, case, before, lam, best, gain = row

    print(
        f"{room} / {case}: "
        f"{before:.3f} -> {best:.3f} dB, "
        f"lambda={lam:g}, "
        f"improvement={gain:.3f} dB"
    )

print("\nReal equalization completed successfully!")
print(f"Results saved to: {output}")

plt.show()