from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/raw/corridor_converted"
OUT_DIR = ROOT / "data/processed/corridor_aligned"

OUT_DIR.mkdir(parents=True, exist_ok=True)

ref, fs = sf.read(REF_PATH)
ref = np.asarray(ref, dtype=np.float64)

if ref.ndim == 2:
    ref = ref.mean(axis=1)

PRE = 3 * fs
POST = 3 * fs

print("========== CORRIDOR ALIGNMENT ==========")

for path in sorted(REC_DIR.glob("*.wav")):
    rec, rec_fs = sf.read(path)

    if rec_fs != fs:
        raise ValueError("Sampling rate mismatch")

    corr = correlate(
        rec, ref,
        mode="valid",
        method="fft"
    )

    energy = np.concatenate([
        [0.0],
        np.cumsum(rec ** 2)
    ])

    window_energy = (
        energy[len(ref):] - energy[:-len(ref)]
    )

    scores = np.abs(corr) / (
        np.sqrt(window_energy * np.sum(ref ** 2))
        + 1e-12
    )

    sweep_start = int(np.argmax(scores))

    start = sweep_start - PRE
    end = sweep_start + len(ref) + POST

    if start < 0 or end > len(rec):
        raise ValueError(
            f"{path.name}: insufficient recording duration"
        )

    aligned = rec[start:end]

    output = OUT_DIR / f"{path.stem}_aligned.wav"

    sf.write(output, aligned, fs, subtype="PCM_16")

    print("\nFile:", path.name)
    print("Sweep start:", round(sweep_start / fs, 4), "s")
    print("Matching score:", round(float(scores[sweep_start]), 5))
    print("Aligned duration:", round(len(aligned) / fs, 3), "s")
    print("Saved:", output.name)

print("\nCORRIDOR ALIGNMENT COMPLETE")
