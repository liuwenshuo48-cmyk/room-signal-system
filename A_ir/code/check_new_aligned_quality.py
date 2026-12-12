from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/new_aligned"

FS = 48000

print("========== NEW RECORDING QUALITY CHECK ==========")

for path in sorted(REC_DIR.glob("*.wav")):
    x, fs = sf.read(path)

    if fs != FS:
        raise ValueError("Sampling rate mismatch")

    print("\nFile:", path.name)
    print("Duration:", len(x) / fs)
    print("Channels:", 1 if x.ndim == 1 else x.shape[1])

    regions = [
        ("Pre-sweep", 0, 3),
        ("Sweep", 3, 11),
        ("Post-sweep", 11, 14),
    ]

    for name, start, end in regions:
        segment = x[int(start * fs):int(end * fs)]

        rms = np.sqrt(np.mean(segment ** 2))
        peak = np.max(np.abs(segment))

        print(
            f"{name:12s} | "
            f"RMS={rms:.6f} | "
            f"Peak={peak:.6f}"
        )

        if peak >= 0.999:
            print("WARNING: Possible clipping!")

print("\nQUALITY CHECK COMPLETE")
