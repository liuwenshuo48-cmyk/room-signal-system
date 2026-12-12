from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/ir_v2"
FIG_DIR = ROOT / "figs/ir_v2"

FS = 48000
FIG_DIR.mkdir(parents=True, exist_ok=True)

print("========== NOISE-COMPENSATED SCHROEDER ANALYSIS ==========")

fig, axes = plt.subplots(3, 1, figsize=(12, 11))

for ax, path in zip(axes, sorted(IR_DIR.glob("*_ir.npy"))):

    ir = np.load(path).astype(np.float64)

    peak_idx = int(np.argmax(np.abs(ir)))
    ir = ir[peak_idx:]

    # Estimate noise power from the final 1 second
    noise_segment = ir[-FS:]
    noise_power = np.mean(noise_segment ** 2)

    # Original Schroeder integration
    energy = ir ** 2
    schroeder = np.cumsum(energy[::-1])[::-1]

    # Noise-compensated Schroeder integration
    corrected_energy = energy - noise_power
    corrected = np.cumsum(corrected_energy[::-1])[::-1]
    corrected = np.maximum(corrected, 1e-20)

    # Normalize
    schroeder_db = 10 * np.log10(
        np.maximum(schroeder / schroeder[0], 1e-20)
    )

    corrected_db = 10 * np.log10(
        corrected / corrected[0]
    )

    time = np.arange(len(ir)) / FS

    print("\nFile:", path.name)
    print("Noise power:", f"{noise_power:.10e}")
    print("Noise RMS:", f"{np.sqrt(noise_power):.8f}")

    ax.plot(time, schroeder_db, label="Original")
    ax.plot(time, corrected_db, label="Noise compensated")

    ax.set_xlim(0, 2)
    ax.set_ylim(-60, 2)
    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Energy decay (dB)")
    ax.grid(True)
    ax.legend()

    # Calculate EDT and T20
    for name, upper, lower in [
        ("EDT", 0, -10),
        ("T20", -5, -25)
    ]:

        mask = (
            (corrected_db <= upper) &
            (corrected_db >= lower) &
            (time <= 2.0)
        )

        if np.sum(mask) < 100:
            print(name, ": insufficient decay range")
            continue

        result = linregress(
            time[mask],
            corrected_db[mask]
        )

        rt = -60 / result.slope if result.slope < 0 else np.nan

        print(
            name,
            f": RT={rt:.3f}s",
            f"R2={result.rvalue**2:.4f}",
            f"Slope={result.slope:.3f} dB/s"
        )

    print("======================================")

fig.tight_layout()

output = FIG_DIR / "noise_compensated_schroeder.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("ANALYSIS COMPLETE")
