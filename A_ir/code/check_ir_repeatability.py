from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir"

files = sorted(IR_DIR.glob("*_ir.npy"))

signals = {}

for path in files:
    x = np.load(path)
    count = min(len(x), 24000)
    signals[path.stem] = x[:count]

print("========== IR REPEATABILITY ==========")

names = list(signals.keys())

for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a = signals[names[i]]
        b = signals[names[j]]

        corr = np.corrcoef(a, b)[0, 1]

        print(names[i], "vs", names[j])
        print("Correlation:", round(float(corr), 4))

print("\n========== COMPLETE ==========")
