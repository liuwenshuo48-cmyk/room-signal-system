from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir"

files = sorted(IR_DIR.glob("*_ir.npy"))

signals = {}

for path in files:
    x = np.load(path)
    signals[path.stem] = x[:24000]

print("========== ALIGNMENT CHECK ==========")

names = list(signals.keys())

for i in range(len(names)):
    for j in range(i + 1, len(names)):

        a = signals[names[i]]
        b = signals[names[j]]

        a = a - np.mean(a)
        b = b - np.mean(b)

        # Search for a small time offset within +/- 20 ms
        max_lag = 960
        best_corr = -1
        best_lag = 0

        for lag in range(-max_lag, max_lag + 1):
            if lag >= 0:
                aa = a[lag:]
                bb = b[:len(aa)]
            else:
                bb = b[-lag:]
                aa = a[:len(bb)]

            if len(aa) == 0:
                continue

            denom = np.linalg.norm(aa) * np.linalg.norm(bb)

            if denom == 0:
                continue

            corr = np.dot(aa, bb) / denom

            if corr > best_corr:
                best_corr = corr
                best_lag = lag

        print("\n", names[i], "vs", names[j])
        print("Best lag:", best_lag, "samples")
        print("Time difference:", round(best_lag / 48000 * 1000, 3), "ms")
        print("Best correlation:", round(float(best_corr), 4))

print("\nALIGNMENT CHECK COMPLETE")
