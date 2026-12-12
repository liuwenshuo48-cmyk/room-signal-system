from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import estimate_ir
from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]
REC_DIR = ROOT / "data/processed/aligned"
OUT_DIR = ROOT / "figs/ir_v2"

OUT_DIR.mkdir(parents=True, exist_ok=True)

ref, fs = sf.read(ROOT / "data/raw/sweep_only.wav")

print("========== IR INPUT METHOD COMPARISON ==========")

results = {}

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    if fs != FS or rec_fs != FS:
        raise ValueError("Sampling rate mismatch")

    # Method 1: full 14-second recording
    ir_full = estimate_ir(rec, ref, FS)

    # Method 2: from nominal sweep onset to recording end
    rec_sweep_onward = rec[3 * FS:]
    ir_crop = estimate_ir(rec_sweep_onward, ref, FS)

    count = min(len(ir_full), len(ir_crop), FS)

    a = ir_full[:count]
    b = ir_crop[:count]

    corr = np.corrcoef(a, b)[0, 1]

    results[path.stem] = (a, b)

    print("\nFile:", path.name)
    print("Full recording IR length:", len(ir_full))
    print("Cropped recording IR length:", len(ir_crop))
    print("First-second waveform correlation:", round(float(corr), 5))

    print("Full IR peak:", round(float(np.max(np.abs(a))), 5))
    print("Cropped IR peak:", round(float(np.max(np.abs(b))), 5))

fig, axes = plt.subplots(3, 1, figsize=(13, 10))

for ax, (name, (a, b)) in zip(axes, results.items()):
    t = np.arange(len(a)) / FS * 1000

    ax.plot(t, a, label="Full 14-second recording", linewidth=0.7)
    ax.plot(t, b, label="From sweep onset", linewidth=0.7, alpha=0.7)

    ax.set_title(name)
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Normalized amplitude")
    ax.grid(True)
    ax.legend()

fig.tight_layout()

output = OUT_DIR / "ir_input_method_comparison.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nComparison saved:", output)
print("\nCOMPARISON COMPLETE.")
