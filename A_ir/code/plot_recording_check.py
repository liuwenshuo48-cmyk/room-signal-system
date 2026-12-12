from pathlib import Path

import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import spectrogram

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/raw/converted"
FIG_DIR = ROOT / "figs/recording_check"
FIG_DIR.mkdir(parents=True, exist_ok=True)

for path in sorted(REC_DIR.glob("*.wav")):
    x, fs = sf.read(path)

    if x.ndim == 2:
        x = x.mean(axis=1)

    t = np.arange(len(x)) / fs

    fig, axes = plt.subplots(2, 1, figsize=(13, 8))

    # Full recording waveform
    axes[0].plot(t, x, linewidth=0.35)
    axes[0].set_title(path.stem + " - Waveform")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].grid(True)

    # Spectrogram
    frequencies, times, S = spectrogram(
        x,
        fs=fs,
        nperseg=4096,
        noverlap=3072,
        mode="magnitude"
    )

    mask = (frequencies >= 50) & (frequencies <= 18000)

    image = axes[1].pcolormesh(
        times,
        frequencies[mask],
        20 * np.log10(S[mask] + 1e-10),
        shading="auto",
        cmap="magma"
    )

    axes[1].set_ylim(50, 18000)
    axes[1].set_title("Frequency Spectrogram")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("Frequency (Hz)")

    fig.colorbar(image, ax=axes[1], label="Magnitude (dB)")
    fig.tight_layout()

    output = FIG_DIR / f"{path.stem}_diagnostic.png"
    fig.savefig(output, dpi=200)
    plt.close(fig)

    print("Saved:", output)

print("\nAll diagnostic plots generated.")
