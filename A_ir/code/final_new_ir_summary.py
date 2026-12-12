from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/new_ir_valid"
OUT_DIR = ROOT / "figs/new_ir_valid"

FS = 48000

files = sorted(IR_DIR.glob("*_ir.npy"))

results = []

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

print("========== FINAL PRELIMINARY RT SUMMARY ==========")

for ax, path in zip(axes, files):

    ir = np.load(path).astype(float)
    peak = np.argmax(np.abs(ir))
    ir = ir[peak:]

    energy = ir ** 2
    schroeder = np.cumsum(energy[::-1])[::-1]
    db = 10 * np.log10(
        np.maximum(schroeder / schroeder[0], 1e-15)
    )

    t = np.arange(len(db)) / FS

    mask = (db <= -5) & (db >= -15)
    fit = linregress(t[mask], db[mask])

    rt60 = -60 / fit.slope

    results.append(rt60)

    fitted = fit.intercept + fit.slope * t[mask]

    ax.plot(t, db, label="Measured decay")
    ax.plot(t[mask], fitted, "--", label="T10 regression")
    ax.set_xlim(0, 0.35)
    ax.set_ylim(-18, 2)
    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Energy decay (dB)")
    ax.grid(True)
    ax.legend()

    print(
        f"{path.stem}: "
        f"RT60={rt60:.4f}s, "
        f"R2={fit.rvalue**2:.5f}"
    )

mean = np.mean(results)
std = np.std(results, ddof=1)

print("\n========== REPEATABILITY ==========")
print("Mean T10 RT60:", round(mean, 4), "s")
print("Sample standard deviation:", round(std, 4), "s")
print("Coefficient of variation:",
      round(std / mean * 100, 2), "%")

fig.tight_layout()
fig.savefig(OUT_DIR / "final_t10_regression.png", dpi=300)
plt.close(fig)

print("\nSaved final_t10_regression.png")
print("SUMMARY COMPLETE")
