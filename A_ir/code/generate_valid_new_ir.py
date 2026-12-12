from pathlib import Path
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt

from common.channel import estimate_ir
from common.constants import FS

ROOT = Path(__file__).resolve().parents[1]

REF = ROOT / "data/raw/sweep_only.wav"
REC_DIR = ROOT / "data/processed/new_aligned"

OUT = ROOT / "data/processed/new_ir_valid"
FIG = ROOT / "figs/new_ir_valid"

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

ref, fs = sf.read(REF)
if ref.ndim == 2:
    ref = ref.mean(axis=1)

if fs != FS:
    raise ValueError("Reference sampling rate mismatch")

print("========== VALID IR GENERATION ==========")

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)

    if rec_fs != FS:
        raise ValueError("Recording sampling rate mismatch")

    # Sweep starts at 3 seconds in aligned recordings
    sweep_start = 3 * FS
    sweep_end = sweep_start + len(ref)

    valid_response_samples = len(rec) - sweep_end

    if valid_response_samples <= 0:
        raise ValueError("No post-sweep response available")

    # Estimate full IR using existing deconvolution
    full_ir = estimate_ir(rec, ref, FS)

    # Recover the peak position before the 5 ms pre-peak crop
    peak = int(np.argmax(np.abs(full_ir)))

    pre_samples = round(0.005 * FS)
    original_peak = peak + max(0, 0)

    # Retain 5 ms before peak and the physically
    # observable 3-second response window.
    start = max(0, original_peak - pre_samples)
    end = min(
        len(full_ir),
        original_peak + valid_response_samples
    )

    ir = full_ir[start:end]

    if len(ir) == 0:
        raise ValueError("Empty valid IR")

    np.save(OUT / f"{path.stem}_ir.npy", ir)
    sf.write(
        OUT / f"{path.stem}_ir.wav",
        ir,
        FS
    )

    t = np.arange(len(ir)) / FS * 1000

    plt.figure(figsize=(12, 4))
    plt.plot(t, ir, linewidth=0.6)
    plt.xlabel("Time (ms)")
    plt.ylabel("Normalized amplitude")
    plt.title(f"Valid IR - {path.stem}")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(
        FIG / f"{path.stem}_valid_ir.png",
        dpi=300
    )
    plt.close()

    print("\nFile:", path.name)
    print("Valid IR samples:", len(ir))
    print("Valid duration:", round(len(ir)/FS, 4), "s")
    print("Peak amplitude:", np.max(np.abs(ir)))

print("\nVALID IR GENERATION COMPLETE")
