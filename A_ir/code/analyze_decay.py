from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"
FIG_DIR = ROOT / "figs/ir_v2"

FS = 48000

FIG_DIR.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

print("========== SCHROEDER DECAY ANALYSIS ==========")

for ax, path in zip(axes, sorted(IR_DIR.glob("*_ir.npy"))):

    ir = np.load(path).astype(np.float64)

    # Analyze from the detected peak
    peak = int(np.argmax(np.abs(ir)))
    x = ir[peak:]

    # Schroeder backward-integrated energy
    energy = np.cumsum((x[::-1] ** 2))[::-1]

    if energy[0] <= 0:
        continue

    edc_db = 10 * np.log10(
        np.maximum(energy / energy[0], 1e-15)
    )

    time_ms = np.arange(len(x)) / FS * 1000

    # Estimate decay slope between -5 dB and -25 dB
    mask = (edc_db <= -5) & (edc_db >= -25)

    if np.count_nonzero(mask) > 10:
        slope, intercept = np.polyfit(
            time_ms[mask] / 1000,
            edc_db[mask],
            1
        )

        rt20 = -20 / slope if slope < 0 else np.nan
    else:
        slope = np.nan
        rt20 = np.nan

    # RMS in successive 100 ms intervals
    print("\nFile:", path.name)

    for start_ms in [0, 100, 200, 300, 400, 500,
                     1000, 2000, 5000, 10000]:
        start = int(start_ms * FS / 1000)
        end = min(start + int(0.1 * FS), len(x))

        if end > start:
            rms = np.sqrt(np.mean(x[start:end] ** 2))
            print(f"{start_ms:5d}-{start_ms+100:5d} ms RMS: {rms:.8f}")

    print("Decay slope:", slope, "dB/s")
    print("Estimated RT20:", rt20, "seconds")

    ax.plot(time_ms, edc_db, linewidth=0.8)
    ax.set_xlim(0, min(2000, time_ms[-1]))
    ax.set_ylim(-80, 2)
    ax.set_title(path.name)
    ax.set_xlabel("Time after peak (ms)")
    ax.set_ylabel("Relative energy (dB)")
    ax.grid(True)

fig.tight_layout()

output = FIG_DIR / "schroeder_decay.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("\nDECAY ANALYSIS COMPLETE")
