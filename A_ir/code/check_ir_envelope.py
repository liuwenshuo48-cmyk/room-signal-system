from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from scipy.signal import hilbert
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"
FIG_DIR = ROOT / "figs/ir_v2"

signals = {}

print("========== IR ENVELOPE COMPARISON ==========")

for path in sorted(IR_DIR.glob("*_ir.npy")):
    ir = np.load(path)

    # First 500 ms
    ir = ir[:24000]

    # Hilbert amplitude envelope
    envelope = np.abs(hilbert(ir))

    # Smooth over approximately 1 ms
    envelope = uniform_filter1d(envelope, size=48)

    # Normalize envelope
    envelope /= np.max(envelope) + 1e-12

    signals[path.stem] = envelope

names = list(signals.keys())

for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a = signals[names[i]]
        b = signals[names[j]]

        corr = np.corrcoef(a, b)[0, 1]

        print("\n", names[i], "vs", names[j])
        print("Envelope correlation:", round(float(corr), 4))

# Plot comparison
plt.figure(figsize=(13, 6))

time_ms = np.arange(24000) / 48000 * 1000

for name, envelope in signals.items():
    plt.plot(time_ms, envelope, linewidth=0.9, label=name)

plt.xlabel("Time (ms)")
plt.ylabel("Normalized Amplitude Envelope")
plt.title("IR Envelope Comparison - Three Measurements")
plt.legend()
plt.grid(True)
plt.tight_layout()

output = FIG_DIR / "ir_envelope_comparison.png"
plt.savefig(output, dpi=300)
plt.close()

print("\nSaved:", output)
print("ENVELOPE COMPARISON COMPLETE.")
