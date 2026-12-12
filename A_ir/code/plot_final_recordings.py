from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import stft

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "data/processed/new_aligned"
OUT = ROOT / "figs/new_recordings"

OUT.mkdir(parents=True, exist_ok=True)

for path in sorted(REC.glob("*_aligned.wav")):

    x, fs = sf.read(path)
    t = np.arange(len(x)) / fs

    f, ts, z = stft(
        x,
        fs=fs,
        nperseg=1024,
        noverlap=768
    )

    db = 20 * np.log10(
        np.maximum(np.abs(z), 1e-10)
    )

    fig, axes = plt.subplots(
        2, 1, figsize=(12, 7)
    )

    axes[0].plot(t, x, linewidth=0.5)
    axes[0].set_title(path.stem + " - Waveform")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].grid(True)

    im = axes[1].pcolormesh(
        ts, f, db,
        shading="auto",
        cmap="magma",
        vmin=-120,
        vmax=-40
    )

    axes[1].set_ylim(0, 18000)
    axes[1].set_title("Frequency Spectrogram")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("Frequency (Hz)")

    fig.colorbar(
        im, ax=axes[1],
        label="Magnitude (dB)"
    )

    fig.tight_layout()

    output = OUT / f"{path.stem}.png"
    fig.savefig(output, dpi=300)
    plt.close(fig)

    print("Saved:", output)

print("ALL FINAL RECORDING FIGURES SAVED")
