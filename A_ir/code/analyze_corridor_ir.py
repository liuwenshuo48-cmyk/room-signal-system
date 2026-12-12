from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/corridor_ir"
OUT_DIR = ROOT / "figs/corridor"
RESULT_DIR = ROOT / "data/processed/results"

FS = 48000

OUT_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(IR_DIR.glob("*_ir.npy"))

if len(files) != 3:
    raise ValueError(f"Expected 3 IR files, found {len(files)}")

def fit_decay(t, db, upper, lower):
    mask = (db <= upper) & (db >= lower)

    if np.sum(mask) < 10:
        return None

    fit = linregress(t[mask], db[mask])

    if fit.slope >= 0:
        return None

    return {
        "rt60": -60 / fit.slope,
        "r2": fit.rvalue ** 2,
        "slope": fit.slope,
        "intercept": fit.intercept,
        "mask": mask
    }

results = []

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

print("========== CORRIDOR IR DECAY ANALYSIS ==========")

for ax, path in zip(axes, files):

    ir = np.load(path).astype(float)

    peak = int(np.argmax(np.abs(ir)))
    ir = ir[peak:]

    energy = ir ** 2
    schroeder = np.cumsum(energy[::-1])[::-1]

    db = 10 * np.log10(
        np.maximum(schroeder / schroeder[0], 1e-15)
    )

    t = np.arange(len(db)) / FS

    edt = fit_decay(t, db, 0, -10)
    t10 = fit_decay(t, db, -5, -15)
    t20 = fit_decay(t, db, -5, -25)

    print("\nFile:", path.name)
    print("IR duration:", round(len(ir) / FS, 4), "s")

    row = {"file": path.stem}

    for name, result in [
        ("EDT", edt),
        ("T10", t10),
        ("T20", t20)
    ]:
        if result is None:
            print(name, ": unavailable")
            row[name] = None
        else:
            print(
                f"{name}: RT60={result['rt60']:.4f}s | "
                f"R2={result['r2']:.5f}"
            )
            row[name] = result["rt60"]

    if t10 is not None:
        mask = t10["mask"]
        fitted = (
            t10["intercept"] +
            t10["slope"] * t[mask]
        )

        ax.plot(t, db, label="Measured decay")
        ax.plot(t[mask], fitted, "--", label="T10 regression")
        ax.set_xlim(0, 0.4)
        ax.set_ylim(-20, 2)
        ax.set_title(path.stem)
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Energy decay (dB)")
        ax.grid(True)
        ax.legend()

    results.append(row)

valid = [
    r["T10"] for r in results
    if r["T10"] is not None
]

print("\n========== CORRIDOR REPEATABILITY ==========")

if len(valid) == 3:
    mean = np.mean(valid)
    std = np.std(valid, ddof=1)
    cv = std / mean * 100

    print("Mean T10 RT60:", round(mean, 4), "s")
    print("Sample standard deviation:", round(std, 4), "s")
    print("Coefficient of variation:", round(cv, 2), "%")
else:
    print("Not enough valid T10 results.")

fig.tight_layout()
fig.savefig(
    OUT_DIR / "corridor_t10_regression.png",
    dpi=300
)
plt.close(fig)

csv_path = RESULT_DIR / "result_corridor_rt60.csv"

with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["file", "EDT", "T10", "T20"]
    )
    writer.writeheader()
    writer.writerows(results)

print("\nSaved:", OUT_DIR / "corridor_t10_regression.png")
print("Saved:", csv_path)
print("\nCORRIDOR DECAY ANALYSIS COMPLETE")
