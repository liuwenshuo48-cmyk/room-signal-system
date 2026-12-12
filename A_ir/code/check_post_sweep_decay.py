from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/aligned"
FIG_DIR = ROOT / "figs/ir_v2"

FIG_DIR.mkdir(parents=True, exist_ok=True)

FS = 48000
WINDOW = int(0.1 * FS)

fig, axes = plt.subplots(3, 1, figsize=(12, 9))

print("========== POST-SWEEP DECAY ANALYSIS ==========")

for ax, path in zip(axes, sorted(REC_DIR.glob("*_aligned.wav"))):

    rec, fs = sf.read(path)
    rec = np.asarray(rec, dtype=np.float64)

    times = []
    rms_values = []

    for start in range(11 * FS, 14 * FS, WINDOW):

        segment = rec[start:start + WINDOW]

        if len(segment) == 0:
            continue

        rms = np.sqrt(np.mean(segment ** 2))

        times.append(start / FS)
        rms_values.append(rms)

    times = np.asarray(times)
    rms_values = np.asarray(rms_values)

    ax.plot(times, rms_values, linewidth=1)
    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("RMS")
    ax.grid(True)

    print("\nFile:", path.name)

    for t, value in zip(times, rms_values):
        print(f"{t:.1f}s: RMS = {value:.8f}")

fig.tight_layout()

output = FIG_DIR / "post_sweep_decay.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("POST-SWEEP ANALYSIS COMPLETE")
