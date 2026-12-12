from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"

FS = 48000

print("========== DECAY RANGE VALIDITY CHECK ==========")

for path in sorted(IR_DIR.glob("*_ir.npy")):

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))
    ir = ir[peak:]

    energy = ir ** 2

    # Estimate noise power from the final 1 second
    noise = np.mean(ir[-FS:] ** 2)

    # Noise-compensated Schroeder integration
    corrected = np.cumsum((energy - noise)[::-1])[::-1]
    corrected = np.maximum(corrected, 1e-20)

    db = 10 * np.log10(corrected / corrected[0])

    time = np.arange(len(db)) / FS

    print("\nFile:", path.name)
    print("Noise RMS:", f"{np.sqrt(noise):.8f}")

    # Check whether the decay reaches each threshold
    for level in [-5, -10, -15, -20, -25, -30]:

        indices = np.where(db <= level)[0]

        if len(indices) == 0:
            print(f"{level:4d} dB: NOT REACHED")
        else:
            t = time[indices[0]]
            print(f"{level:4d} dB: {t:.4f} s")

    # EDT fitting validity
    for name, upper, lower in [
        ("EDT", 0, -10),
        ("T20", -5, -25)
    ]:

        mask = (
            (db <= upper) &
            (db >= lower) &
            (time <= 2.0)
        )

        print(
            name,
            "fit samples:",
            int(np.sum(mask))
        )

        if np.sum(mask) < 100:
            print(name, "INVALID: insufficient samples")

print("\nCHECK COMPLETE")
