from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"

FS = 48000

print("========== IR NOISE FLOOR ANALYSIS ==========")

for path in sorted(IR_DIR.glob("*_ir.npy")):

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))
    x = ir[peak:]

    print("\nFile:", path.name)
    print("IR duration:", round(len(ir) / FS, 3), "s")

    # RMS in different time regions after the peak
    windows = [
        (0, 0.1),
        (0.1, 0.2),
        (0.2, 0.5),
        (0.5, 1.0),
        (1.0, 2.0),
        (2.0, 5.0),
        (5.0, 10.0),
        (10.0, 14.0),
    ]

    for start, end in windows:

        a = int(start * FS)
        b = min(int(end * FS), len(x))

        if b <= a:
            continue

        segment = x[a:b]
        rms = np.sqrt(np.mean(segment ** 2))

        print(
            f"{start:5.1f}-{end:5.1f} s | "
            f"RMS = {rms:.8f}"
        )

    # Estimate late-tail energy level
    tail = x[-FS:]

    tail_rms = np.sqrt(np.mean(tail ** 2))

    print("Last 1-second RMS:", f"{tail_rms:.8f}")

print("\nNOISE FLOOR ANALYSIS COMPLETE")
