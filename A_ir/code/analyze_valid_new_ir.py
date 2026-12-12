from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/new_ir_valid"
FIG_DIR = ROOT / "figs/new_ir_valid"

FS = 48000
FIG_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(IR_DIR.glob("*_ir.npy"))

if len(files) != 3:
    raise ValueError(f"Expected 3 IR files, found {len(files)}")

def crossing_time(t, db, threshold):
    idx = np.where(db <= threshold)[0]
    if len(idx) == 0:
        return None

    i = idx[0]
    if i == 0:
        return t[0]

    return float(np.interp(
        threshold,
        [db[i-1], db[i]],
        [t[i-1], t[i]]
    ))

def fit_decay(t, db, upper, lower):
    mask = (db <= upper) & (db >= lower)

    if np.sum(mask) < 100:
        return None

    result = linregress(t[mask], db[mask])

    if result.slope >= 0:
        return None

    rt60 = -60 / result.slope

    return {
        "rt60": rt60,
        "slope": result.slope,
        "r2": result.rvalue ** 2,
        "samples": int(np.sum(mask))
    }

fig, axes = plt.subplots(3, 1, figsize=(12, 11))

print("========== VALID IR DECAY ANALYSIS ==========")

for ax, path in zip(axes, files):

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))

    # Align time zero with the strongest impulse peak
    ir = ir[peak:]

    energy = ir ** 2
    schroeder = np.cumsum(energy[::-1])[::-1]

    if schroeder[0] <= 0:
        raise ValueError("Invalid IR energy")

    db = 10 * np.log10(
        np.maximum(schroeder / schroeder[0], 1e-15)
    )

    t = np.arange(len(db)) / FS

    print("\nFile:", path.name)
    print("Duration:", round(len(ir)/FS, 4), "s")

    print("\nDecay threshold crossings:")

    for level in [-5, -10, -15, -20, -25, -30]:
        value = crossing_time(t, db, level)
        print(
            f"{level:4d} dB:",
            "Not reached" if value is None
            else f"{value:.4f} s"
        )

    print("\nRegression results:")

    for name, upper, lower in [
        ("EDT", 0, -10),
        ("T10", -5, -15),
        ("T20", -5, -25),
    ]:
        result = fit_decay(t, db, upper, lower)

        if result is None:
            print(name, ": Not reliably measurable")
        else:
            print(
                f"{name}: RT60={result['rt60']:.3f}s | "
                f"R2={result['r2']:.4f} | "
                f"Slope={result['slope']:.3f} dB/s | "
                f"N={result['samples']}"
            )

    ax.plot(t, db, linewidth=1)
    ax.set_title(path.stem)
    ax.set_xlabel("Time after peak (s)")
    ax.set_ylabel("Relative energy decay (dB)")
    ax.set_ylim(-40, 2)
    ax.grid(True)

fig.tight_layout()

output = FIG_DIR / "valid_ir_decay_analysis.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("\nANALYSIS COMPLETE")
