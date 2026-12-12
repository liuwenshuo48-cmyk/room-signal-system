from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
IR_DIR = ROOT / "data/processed/new_ir"
FIG_DIR = ROOT / "figs/new_ir"

FS = 48000
FIG_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(IR_DIR.glob("*_ir.npy"))

if len(files) != 3:
    raise ValueError(f"Expected 3 IR files, found {len(files)}")

fig, axes = plt.subplots(3, 1, figsize=(13, 12))

print("========== NEW IR DECAY QUALITY ANALYSIS ==========")

for ax, path in zip(axes, files):

    ir = np.load(path).astype(np.float64)

    peak = int(np.argmax(np.abs(ir)))
    ir = ir[peak:]

    power = ir ** 2

    # Estimate late noise power from final 1 second
    noise_power = np.mean(power[-FS:])
    noise_rms = np.sqrt(noise_power)

    # Schroeder backward integration
    energy = np.cumsum(power[::-1])[::-1]

    # Noise compensation
    remaining = np.arange(len(ir), 0, -1)
    noise_energy = noise_power * remaining

    corrected = np.maximum(energy - noise_energy, 1e-20)

    raw_db = 10 * np.log10(
        np.maximum(energy / energy[0], 1e-20)
    )

    corrected_db = 10 * np.log10(
        corrected / corrected[0]
    )

    time = np.arange(len(ir)) / FS

    # Print noise and decay statistics
    print("\nFile:", path.name)
    print("IR duration:", round(len(ir) / FS, 3), "s")
    print("Noise RMS:", f"{noise_rms:.8f}")
    print("Noise power:", f"{noise_power:.10e}")

    print("\nTime interval       RMS")
    for start in np.arange(0, 14, 0.5):
        end = min(start + 0.5, len(ir) / FS)

        segment = ir[
            int(start * FS):int(end * FS)
        ]

        if len(segment):
            rms = np.sqrt(np.mean(segment ** 2))
            print(f"{start:5.1f}-{end:5.1f} s   {rms:.8f}")

    print("\nDecay threshold crossings:")

    for level in [-5, -10, -15, -20, -25, -30]:
        indices = np.where(corrected_db <= level)[0]

        if len(indices):
            print(
                f"{level:4d} dB: "
                f"{time[indices[0]]:.4f} s"
            )
        else:
            print(f"{level:4d} dB: Not reached")

    # Plot decay curves
    ax.plot(
        time,
        raw_db,
        label="Original Schroeder curve",
        linewidth=0.9
    )

    ax.plot(
        time,
        corrected_db,
        label="Noise-compensated curve",
        linewidth=1.0
    )

    for level in [-5, -10, -15, -20]:
        ax.axhline(level, linestyle=":", linewidth=0.6)

    ax.set_title(path.stem)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Relative energy decay (dB)")
    ax.set_xlim(0, 12)
    ax.set_ylim(-50, 2)
    ax.grid(True)
    ax.legend()

fig.tight_layout()

output = FIG_DIR / "new_ir_decay_quality.png"
fig.savefig(output, dpi=300)
plt.close(fig)

print("\nSaved:", output)
print("DECAY QUALITY ANALYSIS COMPLETE")
