from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.fft import next_fast_len

ROOT = Path(__file__).resolve().parents[1]

ref, fs = sf.read(ROOT / "data/raw/sweep_only.wav")
ref = np.asarray(ref, dtype=np.float64)

REC_DIR = ROOT / "data/processed/aligned"

print("========== REAL IR PEAK INSPECTION ==========")

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    nfft = next_fast_len(len(rec) + len(ref) - 1)

    R = np.fft.rfft(rec, n=nfft)
    X = np.fft.rfft(ref, n=nfft)

    power = np.abs(X) ** 2
    eps = 1e-3 * np.max(power)

    H = R * np.conj(X) / (power + eps)
    ir = np.fft.irfft(H, n=nfft)

    print("\nFile:", path.name)

    for start, end in [
        (2.90, 3.00),
        (3.00, 3.10),
        (3.10, 3.20),
        (3.20, 3.50),
        (3.50, 4.00)
    ]:
        left = int(start * fs)
        right = int(end * fs)

        segment = ir[left:right]

        index = np.argmax(np.abs(segment)) + left

        print(
            f"{start:.2f}-{end:.2f}s:",
            "peak =", round(float(np.max(np.abs(segment))), 7),
            "time =", round(index / fs, 6), "s"
        )

print("\nINSPECTION COMPLETE.")
