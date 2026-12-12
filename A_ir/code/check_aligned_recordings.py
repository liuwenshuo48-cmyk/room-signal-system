from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]

ref, fs = sf.read(ROOT / "data/raw/sweep_only.wav")
ref = np.asarray(ref, dtype=np.float64)

recordings = sorted(
    (ROOT / "data/raw/converted").glob("*.wav")
)

print("========== TIME ALIGNMENT DIAGNOSTIC ==========")

for path in recordings:
    rec, rec_fs = sf.read(path)
    rec = np.asarray(rec, dtype=np.float64)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    if rec_fs != fs:
        raise ValueError("Sampling rate mismatch")

    corr = correlate(rec, ref, mode="valid", method="fft")

    energy = np.concatenate([[0.0], np.cumsum(rec ** 2)])
    window_energy = energy[len(ref):] - energy[:-len(ref)]

    scores = np.abs(corr) / (
        np.sqrt(window_energy * np.sum(ref ** 2)) + 1e-12
    )

    start = int(np.argmax(scores))

    # Keep the sweep and 2 seconds of subsequent recording
    end = min(len(rec), start + len(ref) + 2 * fs)
    aligned = rec[start:end]

    print("\n", path.name)
    print("Sweep start:", round(start / fs, 4), "s")
    print("Extracted duration:", round(len(aligned) / fs, 4), "s")
    print("Remaining audio:", round((len(rec) - end) / fs, 4), "s")
    print("Matching score:", round(float(scores[start]), 4))
    print("Peak amplitude:", round(float(np.max(np.abs(aligned))), 5))

print("\nDIAGNOSTIC COMPLETE")
