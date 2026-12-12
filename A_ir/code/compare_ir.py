from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir"
FIG_DIR = ROOT / "figs/ir"

plt.figure(figsize=(13, 6))

print("========== IR QUALITY COMPARISON ==========")

for path in sorted(IR_DIR.glob("*_ir.npy")):
    ir = np.load(path)

    peak = np.max(np.abs(ir))
    peak_index = int(np.argmax(np.abs(ir)))

    # Analyze first 500 ms
    count = min(len(ir), 24000)
    segment = ir[:count]

    rms = np.sqrt(np.mean(segment ** 2))
    tail = ir[min(2400, len(ir)):count]

    print("\nFile:", path.name)
    print("Length:", len(ir))
    print("Duration:", round(len(ir) / 48000, 3), "s")
    print("Peak amplitude:", round(float(peak), 4))
    print("Peak position:", round(peak_index / 48000 * 1000, 3), "ms")
    print("First 500ms RMS:", round(float(rms), 5))

    if len(tail):
        print("Post-50ms maximum:", round(float(np.max(np.abs(tail))), 5))

    time_ms = np.arange(count) / 48000 * 1000

    plt.plot(
        time_ms,
        segment,
        linewidth=0.7,
        label=path.stem.replace("_ir", "")
    )

plt.xlabel("Time (ms)")
plt.ylabel("Normalized Amplitude")
plt.title("Comparison of Three Measured Room Impulse Responses")
plt.legend()
plt.grid(True)
plt.tight_layout()

output = FIG_DIR / "ir_comparison.png"
plt.savefig(output, dpi=300)
plt.close()

print("\nComparison figure saved:", output)
