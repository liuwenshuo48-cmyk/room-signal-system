from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/corridor_aligned"

FS = 48000

print("========== CORRIDOR QUALITY CHECK ==========")

for path in sorted(REC_DIR.glob("*.wav")):
    x, fs = sf.read(path)

    print("\nFile:", path.name)
    print("Duration:", len(x) / fs)
    print("Channels:", 1 if x.ndim == 1 else x.shape[1])

    for name, a, b in [
        ("Pre-sweep", 0, 3),
        ("Sweep", 3, 11),
        ("Post-sweep", 11, 14)
    ]:
        segment = x[int(a*fs):int(b*fs)]

        print(
            f"{name:12s} RMS={np.sqrt(np.mean(segment**2)):.6f}"
        )
