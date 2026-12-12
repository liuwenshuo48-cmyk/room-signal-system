from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import hilbert
from scipy.ndimage import uniform_filter1d

ROOT = Path(__file__).resolve().parents[1]

IR_DIR = ROOT / "data/processed/new_ir"
FIG_DIR = ROOT / "figs/new_ir"

FS = 48000
SMOOTH = int(0.002 * FS)

files = sorted(IR_DIR.glob("*_ir.npy"))

if len(files) != 3:
    raise ValueError(f"Expected 3 IR files, found {len(files)}")

results = {}

print("========== NEW IR REPEATABILITY ==========")

fig, axes = plt.subplots(2, 1, figsize=(13, 9))

for path in files:

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))
    ir = ir[peak:]

    envelope = np.abs(hilbert(ir))
    envelope = uniform_filter1d(envelope, size=SMOOTH)

    envelope /= np.max(envelope)

    count = min(len(ir), int(0.5 * FS))
    time = np.arange(count) / FS * 1000

    results[path.stem] = envelope

    axes[0].plot(
        time,
        ir[:count],
        linewidth=0.55,
        label=path.stem.replace("_aligned_ir", "")
    )

    axes[1].plot(
        time,
        envelope[:count],
        linewidth=1,
        label=path.stem.replace("_aligned_ir", "")
    )

    print("\nFile:", path.name)
    print("Peak index:", peak)
    print("Peak time:", peak / FS)
    print("IR length:", len(ir))

    for a, b in [(0, 50), (50, 100), (100, 200), (200, 500)]:
        segment = ir[int(a * FS / 1000):int(b * FS / 1000)]
        rms = np.sqrt(np.mean(segment ** 2))
        print(f"{a:3d}-{b:3d} ms RMS: {rms:.6f}")

axes[0].set_title("New IR Waveform Comparison")
axes[0].set_xlabel("Time (ms)")
axes[0].set_ylabel("Amplitude")
axes[0].grid(True)
axes[0].legend()

axes[1].set_title("Normalized IR Envelope Comparison")
axes[1].set_xlabel("Time (ms)")
axes[1].set_ylabel("Normalized Envelope")
axes[1].grid(True)
axes[1].legend()

fig.tight_layout()

output = FIG_DIR / "new_ir_repeatability.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\n========== ENVELOPE CORRELATION ==========")

names = list(results.keys())

for i in range(len(names)):
    for j in range(i + 1, len(names)):

        a = results[names[i]][:int(0.5 * FS)]
        b = results[names[j]][:int(0.5 * FS)]

        corr = np.corrcoef(a, b)[0, 1]

        print(names[i], "vs", names[j])
        print("Envelope correlation:", round(float(corr), 4))

print("\nSaved:", output)
print("REPEATABILITY ANALYSIS COMPLETE")
