# Member B: reverb_real; inputs and outputs are relative to repository root.
# Input: B_reverb/inputs (prepared dry audio and frozen A IR); outputs: B_reverb/real_v1.
# Run: python B_reverb/reverb_real.py
from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import fftconvolve

root = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root))
from common.constants import FS
ir_dir = root / "B_reverb/inputs/ir"
output = root / "B_reverb/real_v1"
output.mkdir(parents=True, exist_ok=True)

fs = FS

# Read dry audio
x, sample_rate = sf.read(root / "B_reverb/inputs/dry.wav")

if sample_rate != fs or x.ndim != 1:
    raise ValueError("Audio must be 48 kHz mono.")

# Read classroom impulse responses
classroom_files = sorted(
    (ir_dir / "classroom_ir").glob("*.npy")
)

classroom = [np.load(f) for f in classroom_files]

# Align take 1 with takes 2 and 3
classroom[0] = np.append(classroom[0][1:], 0.0)

h_classroom = np.mean(classroom, axis=0)

# Read corridor impulse responses
corridor_files = sorted(
    (ir_dir / "corridor_ir").glob("*.npy")
)

corridor = [np.load(f) for f in corridor_files]

# Use the two consistent measurements
h_corridor = np.mean(corridor[:2], axis=0)

rooms = {
    "classroom": h_classroom,
    "corridor": h_corridor
}

results = [
    "Real measured impulse responses",
    f"Sample rate: {fs} Hz",
    f"Dry audio duration: {len(x)/fs:.6f} s",
    "Classroom: aligned takes 1, 2, 3",
    "Corridor: takes 1, 2",
    "Corridor take 3 excluded from representative IR"
]

reverb_audio = {}

for room, h in rooms.items():

    # Save representative impulse response
    np.save(output / f"ir_{room}_mean.npy", h)

    # Full convolution
    y = fftconvolve(x, h, mode="full")

    # Keep unscaled convolution data
    np.save(output / f"convolution_{room}.npy", y)

    # Normalize playback audio
    gain = 0.95 / np.max(np.abs(y))
    y_audio = y * gain

    sf.write(
        output / f"reverb_{room}.wav",
        y_audio, fs, subtype="PCM_16"
    )

    reverb_audio[room] = y_audio

    results.append(
        f"\n{room.upper()}\n"
        f"IR samples: {len(h)}\n"
        f"IR duration: {len(h)/fs:.6f} s\n"
        f"Output samples: {len(y)}\n"
        f"Output duration: {len(y)/fs:.6f} s\n"
        f"Playback gain: {gain:.8f}\n"
        f"Output peak: {np.max(np.abs(y_audio)):.6f}"
    )

# Compare waveforms
plt.rcParams.update({"font.size": 14})

fig, axes = plt.subplots(
    3, 1, figsize=(12, 9), sharex=True
)

signals = [
    (x, "Original Dry Audio"),
    (reverb_audio["classroom"], "Classroom Reverb"),
    (reverb_audio["corridor"], "Corridor Reverb")
]

for ax, (signal, title) in zip(axes, signals):
    ax.plot(np.arange(len(signal)) / fs, signal)
    ax.set_title(title)
    ax.set_ylabel("Amplitude")
    ax.set_ylim(-1, 1)
    ax.grid(alpha=0.3)

axes[-1].set_xlabel("Time (s)")

fig.tight_layout()
fig.savefig(
    output / "real_waveform_comparison.png",
    dpi=300
)

# Save experiment record
result = "\n".join(results)

(output / "reverb_results.txt").write_text(
    result, encoding="utf-8"
)

print("Real room convolution completed successfully!")
print(result)
print(f"\nResults saved to: {output}")

plt.show()