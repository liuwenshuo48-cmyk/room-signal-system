# Member B: check_real_ir; inputs and outputs are relative to repository root.
# Input: B_reverb/inputs (prepared dry audio and frozen A IR); outputs: B_reverb/real_v1.
# Run: python B_reverb/check_real_ir.py
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import correlate, correlation_lags

root = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root))
from common.constants import FS
ir_dir = root / "B_reverb/inputs/ir"

for room in ["classroom", "corridor"]:
    files = sorted((ir_dir / f"{room}_ir").glob("*.npy"))
    signals = []

    print(f"\n===== {room.upper()} =====")

    for file in files:
        h = np.load(file)
        audio, fs = sf.read(file.with_suffix(".wav"))

        if h.ndim != 1 or not np.all(np.isfinite(h)):
            raise ValueError(f"Invalid IR: {file.name}")

        if fs != FS or len(audio) != len(h):
            raise ValueError(f"Audio format mismatch: {file.name}")

        signals.append(h)

        print(file.name)
        print(f"  Sample rate: {fs} Hz")
        print(f"  Samples: {len(h)}")
        print(f"  Duration: {len(h) / fs:.4f} s")
        print(f"  Peak: {np.max(np.abs(h)):.6f}")
        print(f"  Peak position: {np.argmax(np.abs(h))}")

    print("\nRepeat measurement comparison:")

    for i in range(len(signals)):
        for j in range(i + 1, len(signals)):
            a = signals[i]
            b = signals[j]

            corr = correlate(a, b, mode="full", method="fft")
            lags = correlation_lags(len(a), len(b))

            index = np.argmax(np.abs(corr))
            score = corr[index] / (
                np.linalg.norm(a) * np.linalg.norm(b)
            )

            print(
                f"Take {i+1} vs Take {j+1}: "
                f"Correlation={score:.4f}, "
                f"Lag={lags[index]} samples"
            )

print("\nIR inspection completed!")