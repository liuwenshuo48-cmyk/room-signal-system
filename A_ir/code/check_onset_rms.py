from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/aligned"

print("========== SWEEP ONSET RMS ANALYSIS ==========")

windows = [
    (2.950, 2.970),
    (2.970, 2.980),
    (2.980, 2.985),
    (2.985, 2.990),
    (2.990, 3.000),
    (3.000, 3.010),
    (3.010, 3.020),
]

for path in sorted(REC_DIR.glob("*_aligned.wav")):
    x, fs = sf.read(path)

    if x.ndim == 2:
        x = x.mean(axis=1)

    print("\n", path.name)

    for start, end in windows:
        segment = x[int(start*fs):int(end*fs)]

        rms = np.sqrt(np.mean(segment**2))
        peak = np.max(np.abs(segment))

        print(
            f"{start:.3f}-{end:.3f}s | "
            f"RMS={rms:.7f} | Peak={peak:.7f}"
        )

print("\nANALYSIS COMPLETE.")
