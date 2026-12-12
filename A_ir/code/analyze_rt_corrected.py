from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"
FIG_DIR = ROOT / "figs/ir_v2"

FS = 48000

fig, axes = plt.subplots(3, 1, figsize=(12, 12))

print("========== CORRECTED RT ANALYSIS ==========")

for ax, path in zip(axes, sorted(IR_DIR.glob("*_ir.npy"))):

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))
    ir = ir[peak:]

    energy = ir ** 2
    noise_power = np.mean(ir[-FS:] ** 2)

    corrected = np.cumsum(
        (energy - noise_power)[::-1]
    )[::-1]

    corrected = np.maximum(corrected, 1e-20)

    db = 10 * np.log10(
        corrected / corrected[0]
    )

    time = np.arange(len(db)) / FS

    print("\nFile:", path.name)

    for name, upper, lower in [
        ("EDT", 0, -10),
        ("T20", -5, -25)
    ]:

        mask = (
            (db <= upper) &
            (db >= lower)
        )

        if np.sum(mask) < 100:
            print(name, ": insufficient data")
            continue

        result = linregress(
            time[mask],
            db[mask]
        )

        rt = (
            -60 / result.slope
            if result.slope < 0
            else np.nan
        )

        print(
            f"{name}: {rt:.4f} s | "
            f"R2={result.rvalue**2:.4f} | "
            f"Slope={result.slope:.4f} dB/s"
        )

        ax.plot(
            time[mask],
            db[mask],
            ".",
            markersize=1,
            label=f"{name} fitting region"
        )

        ax.plot(
            time[mask],
            result.intercept + result.slope * time[mask],
            linewidth=1.5,
            label=f"{name} regression"
        )

    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Energy decay (dB)")
    ax.set_xlim(0, 12)
    ax.set_ylim(-35, 2)
    ax.grid(True)
    ax.legend()

fig.tight_layout()

output = FIG_DIR / "corrected_rt_analysis.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("ANALYSIS COMPLETE")
