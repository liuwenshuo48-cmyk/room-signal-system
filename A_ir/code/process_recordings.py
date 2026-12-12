from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import estimate_ir
from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/raw/converted"
OUT_DIR = ROOT / "data/processed/ir"
FIG_DIR = ROOT / "figs/ir"

OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

ref, ref_fs = sf.read(REF_PATH)

if ref_fs != FS:
    raise ValueError("Reference sampling rate mismatch.")

if ref.ndim != 1:
    raise ValueError("Reference must be mono.")

print("========== REAL ROOM IR ESTIMATION ==========")

files = sorted(REC_DIR.glob("*.wav"))

if not files:
    raise FileNotFoundError("No converted recordings found.")

for path in files:
    rec, rec_fs = sf.read(path)

    if rec_fs != FS:
        raise ValueError(f"Sampling rate mismatch: {path.name}")

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    ir = estimate_ir(rec, ref, FS)

    np.save(OUT_DIR / f"{path.stem}_ir.npy", ir)

    sf.write(
        OUT_DIR / f"{path.stem}_ir.wav",
        ir,
        FS,
        subtype="PCM_16"
    )

    # Plot the first 500 ms of the estimated response
    count = min(len(ir), int(0.5 * FS))
    time_ms = np.arange(count) / FS * 1000

    plt.figure(figsize=(12, 4))
    plt.plot(time_ms, ir[:count], linewidth=0.5)
    plt.xlabel("Time (ms)")
    plt.ylabel("Normalized amplitude")
    plt.title(f"Room Impulse Response - {path.stem}")
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FIG_DIR / f"{path.stem}_ir.png",
        dpi=300
    )
    plt.close()

    print("\nFile:", path.name)
    print("Recording duration:", round(len(rec) / FS, 3))
    print("IR duration:", round(len(ir) / FS, 3))
    print("IR peak:", round(float(np.max(np.abs(ir))), 4))
    print("IR peak position:", int(np.argmax(np.abs(ir))))
    print("Saved successfully.")

print("\nALL RECORDINGS PROCESSED.")
