from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.fft import next_fast_len

from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]

REF = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/aligned"

ref, fs = sf.read(REF)
ref = np.asarray(ref, dtype=np.float64)

print("========== DIRECT ARRIVAL DIAGNOSTIC ==========")

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)
    rec = np.asarray(rec, dtype=np.float64)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    nfft = next_fast_len(len(rec) + len(ref) - 1)

    R = np.fft.rfft(rec, n=nfft)
    X = np.fft.rfft(ref, n=nfft)

    power = np.abs(X) ** 2
    eps = 1e-3 * np.max(power)

    H = R * np.conj(X) / (power + eps)
    ir = np.fft.irfft(H, n=nfft)

    # Global peak before cropping
    global_peak = int(np.argmax(np.abs(ir)))

    # Inspect expected region around 3 seconds
    left = int(2.8 * FS)
    right = int(3.2 * FS)

    local_peak = left + int(
        np.argmax(np.abs(ir[left:right]))
    )

    print("\nFile:", path.name)
    print("Global peak:", round(global_peak / FS, 5), "s")
    print("Local peak:", round(local_peak / FS, 5), "s")
    print("Local peak amplitude:", round(float(abs(ir[local_peak])), 6))
    print("Expected sweep start: 3.00000 s")

print("\nDIAGNOSTIC COMPLETE.")
