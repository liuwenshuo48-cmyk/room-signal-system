from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.fft import next_fast_len

ROOT = Path(__file__).resolve().parents[1]

REF = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/aligned"

ref, fs = sf.read(REF)
ref = np.asarray(ref, dtype=np.float64)

print("========== IR PEAK POSITION DIAGNOSTIC ==========")

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    for label, signal in [
        ("FULL", rec),
        ("CROPPED", rec[3 * fs:])
    ]:

        nfft = next_fast_len(len(signal) + len(ref) - 1)

        R = np.fft.rfft(signal, n=nfft)
        X = np.fft.rfft(ref, n=nfft)

        power = np.abs(X) ** 2
        eps = 1e-3 * np.max(power)

        H = R * np.conj(X) / (power + eps)

        ir = np.fft.irfft(H, n=nfft)

        peak = int(np.argmax(np.abs(ir)))

        print("\n", path.name, label)
        print("Recording samples:", len(signal))
        print("FFT length:", nfft)
        print("Peak index:", peak)
        print("Peak time:", round(peak / fs, 6), "s")
        print("Peak amplitude:", np.max(np.abs(ir)))
        print("Samples after peak:", nfft - peak)

print("\nDIAGNOSTIC COMPLETE")
