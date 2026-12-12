from pathlib import Path

import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import chirp
from common.constants import (
    FS,
    SWEEP_F0,
    SWEEP_F1,
    SWEEP_DURATION,
    SWEEP_SILENCE,
)

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
FIG_DIR = ROOT / "figs"

RAW_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

sweep = chirp(SWEEP_F0, SWEEP_F1, SWEEP_DURATION, FS)

silence = np.zeros(round(SWEEP_SILENCE * FS), dtype=np.float64)
reference = np.concatenate([silence, sweep, silence])

sf.write(RAW_DIR / "sweep_only.wav", sweep, FS, subtype="PCM_16")
sf.write(RAW_DIR / "sweep_ref.wav", reference, FS, subtype="PCM_16")

time = np.arange(len(reference)) / FS

plt.figure(figsize=(12, 4))
plt.plot(time, reference, linewidth=0.4)
plt.xlabel("Time (s)")
plt.ylabel("Amplitude")
plt.title("Logarithmic Sweep Reference Signal")
plt.grid(True)
plt.tight_layout()
plt.savefig(FIG_DIR / "sweep_reference.png", dpi=300)
plt.close()

print("Sweep generation completed.")
print(f"Sampling rate: {FS} Hz")
print(f"Start frequency: {SWEEP_F0} Hz")
print(f"End frequency: {SWEEP_F1} Hz")
print(f"Sweep duration: {SWEEP_DURATION} s")
print(f"Peak amplitude: {np.max(np.abs(sweep)):.3f}")
print(f"Total duration: {len(reference) / FS:.2f} s")
print(f"Output directory: {RAW_DIR}")
