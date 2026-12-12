from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/aligned"

FS = 48000

regions = [
    ("Pre-sweep silence", 0, 3),
    ("Sweep first half", 3, 7),
    ("Sweep second half", 7, 11),
    ("Post-sweep silence", 11, 14),
]

print("========== RAW RECORDING REGION ANALYSIS ==========")

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, fs = sf.read(path)
    rec = np.asarray(rec, dtype=np.float64)

    print("\nFile:", path.name)

    for name, start, end in regions:

        segment = rec[int(start*FS):int(end*FS)]

        rms = np.sqrt(np.mean(segment**2))
        peak = np.max(np.abs(segment))

        print(
            f"{name:22s} "
            f"RMS={rms:.8f} "
            f"Peak={peak:.8f}"
        )

print("\nRAW RECORDING ANALYSIS COMPLETE")
