from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]

ref, fs = sf.read(ROOT / "data/raw/sweep_only.wav")
ref = np.asarray(ref, dtype=np.float64)

REC_DIR = ROOT / "data/processed/aligned"

print("========== LOCAL ALIGNMENT ANALYSIS ==========")

ref_norm = np.linalg.norm(ref)

for path in sorted(REC_DIR.glob("*_aligned.wav")):

    rec, rec_fs = sf.read(path)

    if rec.ndim == 2:
        rec = rec.mean(axis=1)

    print("\nFile:", path.name)

    results = []

    # Search within +/- 30 ms around nominal 3-second onset
    for lag in range(
        int(2.970 * fs),
        int(3.031 * fs),
        48
    ):
        segment = rec[lag:lag + len(ref)]

        if len(segment) != len(ref):
            continue

        score = abs(np.dot(segment, ref)) / (
            np.linalg.norm(segment) * ref_norm + 1e-12
        )

        results.append((score, lag))

    results.sort(reverse=True)

    print("Top 5 local matches:")

    for score, lag in results[:5]:
        print(
            "Start:", round(lag / fs, 6),
            "s | Score:", round(float(score), 6)
        )

print("\nLOCAL ALIGNMENT ANALYSIS COMPLETE.")
