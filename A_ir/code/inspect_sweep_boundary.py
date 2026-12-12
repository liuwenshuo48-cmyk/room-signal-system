from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

REF = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/aligned"
OUT = ROOT / "figs/ir_v2/sweep_boundary_check.png"

ref, fs = sf.read(REF)

print("========== REFERENCE SWEEP ==========")
print("Sampling rate:", fs)
print("Duration:", len(ref) / fs)

for name, x in [
    ("First 10 ms", ref[:int(0.01 * fs)]),
    ("Last 10 ms", ref[-int(0.01 * fs):])
]:
    print(name)
    print("Peak:", np.max(np.abs(x)))
    print("RMS:", np.sqrt(np.mean(x ** 2)))

fig, axes = plt.subplots(3, 1, figsize=(13, 9))

for ax, path in zip(axes, sorted(REC_DIR.glob("*_aligned.wav"))):
    rec, sr = sf.read(path)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    # Display 100 ms around the expected sweep onset
    start = int(2.95 * sr)
    end = int(3.10 * sr)

    t = np.arange(start, end) / sr

    ax.plot(t, rec[start:end], linewidth=0.6)
    ax.axvline(3.0, linestyle="--", color="red")
    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    ax.grid(True)

fig.tight_layout()
fig.savefig(OUT, dpi=300)
plt.close(fig)

print("\nSaved:", OUT)
print("BOUNDARY INSPECTION COMPLETE.")
