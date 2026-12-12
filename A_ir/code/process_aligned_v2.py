from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import estimate_ir
from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]

REF_PATH = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/aligned"
OUT_DIR = ROOT / "data/processed/ir_v2"
FIG_DIR = ROOT / "figs/ir_v2"

OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

ref, ref_fs = sf.read(REF_PATH)

if ref_fs != FS:
    raise ValueError("Reference sampling rate mismatch.")

print("========== ALIGNED IR V2 ==========")

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)

    if rec_fs != FS:
        raise ValueError("Recording sampling rate mismatch.")

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    if len(rec) != 14 * FS:
        raise ValueError(f"Expected 14-second recording: {path.name}")

    ir = estimate_ir(rec, ref, FS)

    np.save(OUT_DIR / f"{path.stem}_ir.npy", ir)

    sf.write(
        OUT_DIR / f"{path.stem}_ir.wav",
        ir,
        FS,
        subtype="PCM_16"
    )

    count = min(len(ir), int(0.5 * FS))
    time_ms = np.arange(count) / FS * 1000

    plt.figure(figsize=(12, 4))
    plt.plot(time_ms, ir[:count], linewidth=0.6)
    plt.xlabel("Time (ms)")
    plt.ylabel("Normalized Amplitude")
    plt.title(f"Aligned IR V2 - {path.stem}")
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FIG_DIR / f"{path.stem}_ir.png",
        dpi=300
    )
    plt.close()

    print("\nFile:", path.name)
    print("Recording duration:", len(rec) / FS)
    print("IR length:", len(ir))
    print("IR duration:", round(len(ir) / FS, 4), "s")
    print("Peak amplitude:", round(float(np.max(np.abs(ir))), 4))
    print("Peak position:", int(np.argmax(np.abs(ir))))

print("\nV2 PROCESSING COMPLETED.")
