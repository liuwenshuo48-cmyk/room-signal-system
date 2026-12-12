from pathlib import Path

import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import estimate_ir
from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/new_aligned"
OUT_DIR = ROOT / "data/processed/new_ir"
FIG_DIR = ROOT / "figs/new_ir"

OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

ref, ref_fs = sf.read(REF_PATH)
ref = np.asarray(ref, dtype=np.float64)

if ref_fs != FS:
    raise ValueError("Reference sampling rate mismatch")

print("========== NEW IR PROCESSING ==========")

files = sorted(REC_DIR.glob("*_aligned.wav"))

if len(files) != 3:
    raise ValueError(f"Expected 3 recordings, found {len(files)}")

for path in files:

    rec, rec_fs = sf.read(path)

    if rec_fs != FS:
        raise ValueError("Recording sampling rate mismatch")

    if rec.ndim != 1:
        raise ValueError("Expected mono recordings")

    if len(rec) != 14 * FS:
        raise ValueError("Expected 14-second recording")

    ir = estimate_ir(rec, ref, FS)

    if not np.all(np.isfinite(ir)):
        raise ValueError("Invalid IR values")

    np.save(
        OUT_DIR / f"{path.stem}_ir.npy",
        ir
    )

    sf.write(
        OUT_DIR / f"{path.stem}_ir.wav",
        ir,
        FS,
        subtype="PCM_16"
    )

    # Plot first 500 ms
    count = min(len(ir), int(0.5 * FS))
    time_ms = np.arange(count) / FS * 1000

    plt.figure(figsize=(12, 4))
    plt.plot(time_ms, ir[:count], linewidth=0.6)
    plt.xlabel("Time (ms)")
    plt.ylabel("Normalized Amplitude")
    plt.title(f"New IR - {path.stem}")
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FIG_DIR / f"{path.stem}_ir.png",
        dpi=300
    )
    plt.close()

    print("\nFile:", path.name)
    print("IR samples:", len(ir))
    print("IR duration:", round(len(ir) / FS, 4), "s")
    print("Peak amplitude:", round(float(np.max(np.abs(ir))), 5))
    print("Peak index:", int(np.argmax(np.abs(ir))))
    print("Peak time:", round(np.argmax(np.abs(ir)) / FS, 5), "s")

print("\nALL THREE NEW IR FILES GENERATED")
