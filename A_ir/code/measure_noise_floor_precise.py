from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/aligned"
FIG_DIR = ROOT / "figs/ir_v2"

FS = 48000
WINDOW = int(0.01 * FS)

fig, axes = plt.subplots(3, 1, figsize=(12, 9))

print("========== PRECISE NOISE FLOOR ANALYSIS ==========")

for ax, path in zip(axes, sorted(REC_DIR.glob("*_aligned.wav"))):

    rec, fs = sf.read(path)
    rec = np.asarray(rec, dtype=np.float64)

    times = []
    rms_values = []

    for start in range(int(10.5 * FS), int(14 * FS), WINDOW):

        segment = rec[start:start + WINDOW]

        if len(segment) != WINDOW:
            continue

        rms = np.sqrt(np.mean(segment ** 2))

        times.append(start / FS)
        rms_values.append(rms)

    times = np.array(times)
    rms_values = np.array(rms_values)

    pre = rec[:3 * FS]
    post = rec[11 * FS:]

    pre_windows = np.array([
        np.sqrt(np.mean(pre[i:i+WINDOW] ** 2))
        for i in range(0, len(pre)-WINDOW+1, WINDOW)
    ])

    post_windows = np.array([
        np.sqrt(np.mean(post[i:i+WINDOW] ** 2))
        for i in range(0, len(post)-WINDOW+1, WINDOW)
    ])

    pre_median = np.median(pre_windows)
    post_median = np.median(post_windows)

    ax.plot(times, rms_values, linewidth=0.8)
    ax.axvline(11.0, linestyle="--", color="red",
               label="Sweep end (11 s)")
    ax.axhline(pre_median, linestyle=":",
               label="Pre-sweep noise median")

    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("10 ms RMS")
    ax.grid(True)
    ax.legend()

    print("\n", path.name)
    print("Pre-sweep median:", round(float(pre_median), 7))
    print("Post-sweep median:", round(float(post_median), 7))
    print("Post/pre ratio:", round(float(post_median/pre_median), 4))
    print("Post-sweep 90th percentile:",
          round(float(np.percentile(post_windows, 90)), 7))

fig.tight_layout()

output = FIG_DIR / "precise_noise_floor.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("ANALYSIS COMPLETE")
