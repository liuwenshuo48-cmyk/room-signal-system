from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/raw/new_converted"

ref, fs = sf.read(REF_PATH)
ref = np.asarray(ref, dtype=np.float64)
ref_energy = np.sum(ref ** 2)

print("========== NEW RECORDING CHANNEL QUALITY ==========")

for path in sorted(REC_DIR.glob("*.wav")):

    audio, rec_fs = sf.read(path)

    if rec_fs != fs or audio.ndim != 2:
        raise ValueError(f"Unexpected audio format: {path.name}")

    print("\nFile:", path.name)

    for channel, name in enumerate(["LEFT", "RIGHT"]):

        x = audio[:, channel].astype(np.float64)

        corr = correlate(
            x, ref,
            mode="valid",
            method="fft"
        )

        cumulative = np.concatenate([
            [0.0],
            np.cumsum(x ** 2)
        ])

        local_energy = (
            cumulative[len(ref):]
            - cumulative[:-len(ref)]
        )

        scores = np.abs(corr) / (
            np.sqrt(local_energy * ref_energy) + 1e-12
        )

        best = int(np.argmax(scores))

        print(f"\n  {name}")
        print("  Sweep start:", round(best / fs, 4), "s")
        print("  Matching score:", round(float(scores[best]), 5))
        print("  RMS:", round(float(np.sqrt(np.mean(x ** 2))), 6))
        print("  Peak:", round(float(np.max(np.abs(x))), 6))

print("\nCHANNEL CHECK COMPLETE")
