from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"

FS = 48000
WINDOW = int(0.5 * FS)

print("========== DETAILED IR DECAY ANALYSIS ==========")

for path in sorted(IR_DIR.glob("*_ir.npy")):

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))
    x = ir[peak:]

    print("\n", path.name)
    print("Peak index:", peak)

    print("Time(s)       RMS          Peak")

    for start in range(0, len(x), WINDOW):

        segment = x[start:start + WINDOW]

        if len(segment) == 0:
            continue

        rms = np.sqrt(np.mean(segment ** 2))
        peak_value = np.max(np.abs(segment))

        print(
            f"{start/FS:6.2f}-"
            f"{(start+len(segment))/FS:6.2f}  "
            f"{rms:.8f}  "
            f"{peak_value:.8f}"
        )

print("\nDETAILED ANALYSIS COMPLETE")
