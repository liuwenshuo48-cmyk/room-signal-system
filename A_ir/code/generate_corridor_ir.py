from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import estimate_ir
from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]

REF = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/corridor_aligned"
OUT = ROOT / "data/processed/corridor_ir"
FIG = ROOT / "figs/corridor"

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

ref, fs = sf.read(REF)

if ref.ndim == 2:
    ref = ref.mean(axis=1)

if fs != FS:
    raise ValueError("Reference sampling rate mismatch")

files = sorted(REC_DIR.glob("*_aligned.wav"))

if len(files) != 3:
    raise ValueError(f"Expected 3 recordings, found {len(files)}")

print("========== CORRIDOR IR GENERATION ==========")

for path in files:
    rec, rec_fs = sf.read(path)

    if rec_fs != FS:
        raise ValueError("Sampling rate mismatch")

    if rec.ndim != 1 or len(rec) != 14 * FS:
        raise ValueError("Expected 14-second mono recording")

    # Sweep begins 3 seconds after alignment
    sweep_end = 3 * FS + len(ref)
    valid_samples = len(rec) - sweep_end

    if valid_samples <= 0:
        raise ValueError("No valid post-sweep response")

    full_ir = estimate_ir(rec, ref, FS)

    peak = int(np.argmax(np.abs(full_ir)))
    start = max(0, peak - round(0.005 * FS))
    end = min(len(full_ir), peak + valid_samples)

    ir = full_ir[start:end]

    if len(ir) == 0:
        raise ValueError("Empty IR")

    np.save(OUT / f"{path.stem}_ir.npy", ir)

    sf.write(
        OUT / f"{path.stem}_ir.wav",
        ir,
        FS,
        subtype="PCM_16"
    )

    count = min(len(ir), int(0.5 * FS))
    t = np.arange(count) / FS * 1000

    plt.figure(figsize=(12, 4))
    plt.plot(t, ir[:count], linewidth=0.6)
    plt.xlabel("Time (ms)")
    plt.ylabel("Normalized Amplitude")
    plt.title(f"Corridor IR - {path.stem}")
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FIG / f"{path.stem}_ir.png",
        dpi=300
    )
    plt.close()

    print("\nFile:", path.name)
    print("IR samples:", len(ir))
    print("IR duration:", round(len(ir) / FS, 4), "s")
    print("Peak amplitude:", round(float(np.max(np.abs(ir))), 5))
    print("Peak time:", round(float(np.argmax(np.abs(ir)) / FS), 5), "s")

print("\nCORRIDOR IR GENERATION COMPLETE")
