from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]

ref, fs = sf.read(ROOT / "data/raw/sweep_only.wav")
ref = np.asarray(ref, dtype=np.float64)

if ref.ndim == 2:
    ref = ref.mean(axis=1)

ref_energy = np.sum(ref ** 2)

print("========== CORRIDOR RECORDING CHECK ==========")

for path in sorted(
    (ROOT / "data/raw/corridor_converted").glob("*.wav")
):
    rec, rec_fs = sf.read(path)

    if rec_fs != fs:
        raise ValueError("Sampling rate mismatch")

    corr = correlate(rec, ref, mode="valid", method="fft")

    energy = np.concatenate([[0.0], np.cumsum(rec ** 2)])
    window_energy = energy[len(ref):] - energy[:-len(ref)]

    scores = np.abs(corr) / (
        np.sqrt(window_energy * ref_energy) + 1e-12
    )

    idx = int(np.argmax(scores))

    print("\nFile:", path.name)
    print("Sweep start:", round(idx / fs, 4), "s")
    print("Matching score:", round(float(scores[idx]), 5))
    print("RMS:", round(float(np.sqrt(np.mean(rec**2))), 6))
    print("Peak:", round(float(np.max(np.abs(rec))), 6))

print("\nCORRIDOR CHECK COMPLETE")
