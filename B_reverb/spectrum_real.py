# Member B: spectrum_real; inputs and outputs are relative to repository root.
# Input: B_reverb/inputs (prepared dry audio and frozen A IR); outputs: B_reverb/real_v1.
# Run: python B_reverb/spectrum_real.py
from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import welch, spectrogram

root = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root))
from common.constants import FS
output = root / "B_reverb/real_v1"

# Read original audio and real convolution results
x, fs = sf.read(root / "B_reverb/inputs/dry.wav")
classroom = np.load(output / "convolution_classroom.npy")
corridor = np.load(output / "convolution_corridor.npy")

signals = {
    "Dry audio": x,
    "Classroom": classroom,
    "Corridor": corridor
}

plt.rcParams.update({"font.size": 14})

# Match RMS levels for spectral comparison
normalized = {}

for name, signal in signals.items():
    rms = np.sqrt(np.mean(signal ** 2))
    normalized[name] = signal / max(rms, 1e-12)

# Welch power spectrum
fig, ax = plt.subplots(figsize=(12, 6))

for name, signal in normalized.items():
    f, p = welch(signal, fs, nperseg=2048)

    ax.plot(
        f, 10 * np.log10(p + 1e-12),
        label=name
    )

ax.set_title("Power Spectrum Comparison of Real Rooms")
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("PSD (dB/Hz, relative)")
ax.set_xlim(0, 8000)
ax.legend()
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(
    output / "real_welch_comparison.png",
    dpi=300
)

# Calculate spectrograms
spectra = {}

for name, signal in normalized.items():
    f, t, s = spectrogram(
        signal, fs,
        nperseg=1024,
        noverlap=768
    )

    s_db = 10 * np.log10(s + 1e-12)
    spectra[name] = (f, t, s_db)

# Shared color range
vmax = max(s[2].max() for s in spectra.values())
vmin = vmax - 70

fig2, axes = plt.subplots(
    3, 1, figsize=(12, 12),
    sharex=True,
    constrained_layout=True
)

for ax, (name, data) in zip(axes, spectra.items()):
    f, t, s_db = data

    im = ax.pcolormesh(
        t, f, s_db,
        shading="auto",
        cmap="viridis",
        vmin=vmin,
        vmax=vmax
    )

    ax.set_title(name)
    ax.set_ylabel("Frequency (Hz)")
    ax.set_ylim(0, 8000)

axes[-1].set_xlabel("Time (s)")

fig2.colorbar(
    im, ax=axes,
    label="PSD (dB/Hz, relative)"
)

fig2.savefig(
    output / "real_spectrogram_comparison.png",
    dpi=300
)

result = (
    "Real room spectrum analysis\n"
    f"Sample rate: {fs} Hz\n"
    "Welch segment length: 2048\n"
    "Spectrogram segment length: 1024\n"
    "Spectrogram overlap: 768\n"
    "Display range: 0-8000 Hz\n"
    "RMS normalization: enabled\n"
)

(output / "spectrum_results.txt").write_text(
    result, encoding="utf-8"
)

print("Real room spectrum analysis completed!")
print(result)
print(f"Results saved to: {output}")

plt.show()