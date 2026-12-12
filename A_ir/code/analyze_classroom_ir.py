"""Reproduce classroom EDT, T10 and T20 estimates from packaged IR files."""
from pathlib import Path
import csv
import numpy as np
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "classroom_ir"
OUT = ROOT / "results" / "result_classroom_rt60.csv"
FS = 48000

def fit_decay(t, db, upper, lower):
    mask = (db <= upper) & (db >= lower)
    if np.sum(mask) < 10:
        return "", ""
    fit = linregress(t[mask], db[mask])
    if fit.slope >= 0:
        return "", ""
    return f"{-60 / fit.slope:.12f}", f"{fit.rvalue ** 2:.8f}"

rows = []
for path in sorted(IR_DIR.glob("*_ir.npy")):
    ir = np.load(path).astype(float)
    ir = ir[int(np.argmax(np.abs(ir))):]
    sch = np.cumsum((ir ** 2)[::-1])[::-1]
    db = 10 * np.log10(np.maximum(sch / sch[0], 1e-15))
    t = np.arange(len(db)) / FS
    edt, _ = fit_decay(t, db, 0, -10)
    t10, r2 = fit_decay(t, db, -5, -15)
    t20, _ = fit_decay(t, db, -5, -25)
    rows.append({"file": path.stem, "EDT": edt, "T10": t10, "T20": t20, "T10_R2": r2})

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["file", "EDT", "T10", "T20", "T10_R2"])
    writer.writeheader()
    writer.writerows(rows)
print(f"Saved {OUT}")
