from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/raw/converted"

ref, fs = sf.read(REF_PATH)
ref = np.asarray(ref, dtype=np.float64)

print("========== REFERENCE SWEEP ==========")
print("Sampling rate:", fs)
print("Duration:", len(ref) / fs)

ref_energy = np.sum(ref ** 2)

for path in sorted(REC_DIR.glob("*.wav")):
    rec, rec_fs = sf.read(path)
    rec = np.asarray(rec, dtype=np.float64)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    if rec_fs != fs:
        print(path.name, "Sampling rate mismatch!")
        continue

    if len(rec) < len(ref):
        print(path.name, "Recording too short!")
        continue

    # Find the best alignment of the reference sweep
    corr = correlate(rec, ref, mode="valid", method="fft")

    # Normalize each candidate by its local energy
    cumulative_energy = np.concatenate([
        [0.0],
        np.cumsum(rec ** 2)
    ])

    window_energy = (
        cumulative_energy[len(ref):]
        - cumulative_energy[:-len(ref)]
    )

    scores = np.abs(corr) / (
        np.sqrt(window_energy * ref_energy) + 1e-12
    )

    best = int(np.argmax(scores))
    score = float(scores[best])

    peak = float(np.max(np.abs(rec)))
    rms = float(np.sqrt(np.mean(rec ** 2)))

    print("\n==========", path.name, "==========")
    print("Duration:", round(len(rec) / fs, 3), "seconds")
    print("Sweep start:", round(best / fs, 3), "seconds")
    print("Sweep end:", round((best + len(ref)) / fs, 3), "seconds")
    print("Matching score:", round(score, 4))
    print("Peak amplitude:", round(peak, 4))
    print("RMS amplitude:", round(rms, 4))
    print("Possible clipping:", peak >= 0.999)

