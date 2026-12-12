from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"
OUT_DIR = ROOT / "figs/ir_v2"

OUT_DIR.mkdir(parents=True, exist_ok=True)

print("========== FULL IR INSPECTION ==========")

fig, axes = plt.subplots(3, 1, figsize=(13, 10))

for ax, path in zip(axes, sorted(IR_DIR.glob("*_ir.npy"))):

    ir = np.load(path)

    peak = int(np.argmax(np.abs(ir)))
    t = np.arange(len(ir)) / 48000

    print("\nFile:", path.name)
    print("Length:", len(ir))
    print("Duration:", len(ir) / 48000)
    print("Peak index:", peak)
    print("Peak time:", peak / 48000)

    # Show first 500 ms relative to detected peak
    start = max(0, peak - 240)
    end = min(len(ir), start + 24000)

    segment = ir[start:end]
    time_ms = (np.arange(len(segment)) + start - peak) / 48

    ax.plot(time_ms, segment, linewidth=0.5)
    ax.axvline(0, linestyle="--", color="red")
    ax.set_title(path.name)
    ax.set_xlabel("Time relative to peak (ms)")
    ax.set_ylabel("Amplitude")
    ax.grid(True)

fig.tight_layout()

output = OUT_DIR / "full_ir_first_500ms.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("\nINSPECTION COMPLETE")
