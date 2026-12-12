from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]
FS = 48000

ref, fs = sf.read(ROOT / "data/raw/sweep_only.wav")
rec_dir = ROOT / "data/processed/new_aligned"

if ref.ndim == 2:
    ref = ref.mean(axis=1)

print("========== REFERENCE TIMING DIAGNOSTIC ==========")

# Inspect reference signal in 100 ms windows
window = int(0.1 * FS)

print("\n--- Reference sweep energy ---")

for i in range(0, len(ref), window):
    x = ref[i:i+window]
    rms = np.sqrt(np.mean(x**2))
    if i % (5 * window) == 0:
        print(f"{i/FS:5.2f}s | RMS={rms:.7f}")

threshold = np.max(np.abs(ref)) * 0.01
active = np.where(np.abs(ref) > threshold)[0]

print("\nReference duration:", len(ref)/FS)
print("Reference first active sample:", active[0])
print("Reference first active time:", active[0]/FS)
print("Reference last active time:", active[-1]/FS)

print("\n--- Aligned recording timing ---")

for path in sorted(rec_dir.glob("*_aligned.wav")):
    rec, rec_fs = sf.read(path)

    corr = correlate(rec, ref, mode="valid", method="fft")
    lag = int(np.argmax(np.abs(corr)))

    print("\nFile:", path.name)
    print("Recording duration:", len(rec)/rec_fs)
    print("Reference match lag:", lag)
    print("Reference match time:", lag/FS)

    print("100 ms RMS around sweep:")

    for t in np.arange(0, 14, 0.5):
        start = int(t*FS)
        x = rec[start:start+window]
        if len(x) == window:
            rms = np.sqrt(np.mean(x**2))
            print(f"{t:5.2f}s | {rms:.7f}")

print("\nDIAGNOSTIC COMPLETE")
