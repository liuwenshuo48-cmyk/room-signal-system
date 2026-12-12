from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/raw/converted"
OUT_DIR = ROOT / "data/processed/aligned"

OUT_DIR.mkdir(parents=True, exist_ok=True)

ref, fs = sf.read(REF_PATH)
ref = np.asarray(ref, dtype=np.float64)

PRE = 3 * fs
POST = 3 * fs

print("========== SAVE 14-SECOND ALIGNED RECORDINGS ==========")

for path in sorted(REC_DIR.glob("*.wav")):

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

    sweep_start = int(np.argmax(scores))

    start = sweep_start - PRE
    end = sweep_start + len(ref) + POST

    if start < 0 or end > len(rec):
        raise ValueError(
            f"{path.name}: insufficient audio before or after sweep"
        )

    aligned = rec[start:end]

    output = OUT_DIR / f"{path.stem}_aligned.wav"

    sf.write(
        output,
        aligned,
        fs,
        subtype="PCM_16"
    )

    print("\nFile:", path.name)
    print("Sweep start in original:", round(sweep_start / fs, 4), "s")
    print("Extract start:", round(start / fs, 4), "s")
    print("Extract end:", round(end / fs, 4), "s")
    print("Duration:", round(len(aligned) / fs, 4), "s")
    print("Output:", output.name)

print("\nALL 14-SECOND RECORDINGS SAVED.")
