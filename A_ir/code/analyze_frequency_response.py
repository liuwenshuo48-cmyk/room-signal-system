"""
Purpose: Analyze measured classroom frequency responses.
Input: data/processed/new_ir_valid/*_ir.npy
Output: PNG, PDF and CSV frequency-response results.
Run: PYTHONPATH=. python A_ir/analyze_frequency_response.py
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from common.constants import (
    FS,
    SWEEP_F0,
    SWEEP_F1,
    FC1,
    FC2,
)

ROOT = Path(__file__).resolve().parents[1]

IR_DIR = ROOT / "data/processed/new_ir_valid"
FIG_DIR = ROOT / "figs/new_ir_valid"
RESULT_DIR = ROOT / "data/processed/results"

FIG_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 14,
    "axes.titlesize": 16,
    "axes.labelsize": 14,
    "legend.fontsize": 14,
})

files = sorted(IR_DIR.glob("*_ir.npy"))

if len(files) != 3:
    raise ValueError(f"Expected 3 IR files, found {len(files)}")

NFFT = 262144

freq = np.fft.rfftfreq(NFFT, d=1 / FS)

band = (
    (freq >= SWEEP_F0) &
    (freq <= SWEEP_F1)
)

f = freq[band]

responses = []

print("========== CLASSROOM FREQUENCY RESPONSE ==========")

for i, path in enumerate(files, start=1):

    ir = np.load(path).astype(np.float64)

    if ir.ndim != 1 or not np.all(np.isfinite(ir)):
        raise ValueError(f"Invalid IR: {path.name}")

    # Fade the final 50 ms to reduce truncation artifacts.
    h = ir.copy()

    fade = min(round(0.05 * FS), len(h))

    h[-fade:] *= np.linspace(1.0, 0.0, fade)

    # Frequency response magnitude.
    H = np.fft.rfft(h, n=NFFT)
    magnitude = np.abs(H[band])

    # Relative response within the measured frequency band.
    magnitude /= np.max(magnitude)

    db = 20 * np.log10(
        np.maximum(magnitude, 1e-12)
    )

    responses.append(db)

    print("\nFile:", path.name)
    print("IR duration:", len(ir) / FS, "s")

    for fc in [FC1, FC2]:
        region = np.abs(f - fc) <= 50

        value = 20 * np.log10(
            np.sqrt(np.mean(magnitude[region] ** 2))
        )

        print(
            f"{fc} Hz (+/-50 Hz) response: "
            f"{value:.3f} dB"
        )

responses = np.asarray(responses)

# Average normalized power response.
mean_db = 10 * np.log10(
    np.maximum(
        np.mean(10 ** (responses / 10), axis=0),
        1e-24
    )
)

fig, ax = plt.subplots(figsize=(13, 6))

for i, db in enumerate(responses, start=1):
    ax.semilogx(
        f, db,
        linewidth=0.65,
        alpha=0.65,
        label=f"Take {i}"
    )

ax.semilogx(
    f, mean_db,
    color="black",
    linewidth=1.5,
    label="Mean power response"
)

for fc in [FC1, FC2]:
    ax.axvline(
        fc,
        linestyle="--",
        linewidth=1,
        label=f"{fc / 1000:g} kHz carrier"
    )

ax.set_xlim(SWEEP_F0, SWEEP_F1)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Relative magnitude (dB)")
ax.set_title("Measured Classroom Frequency Responses")
ax.grid(True, which="both", alpha=0.3)
ax.legend()
fig.tight_layout()

fig.savefig(
    FIG_DIR / "classroom_frequency_response.png",
    dpi=300
)

fig.savefig(
    FIG_DIR / "classroom_frequency_response.pdf"
)

plt.close(fig)

table = np.column_stack([
    f,
    responses[0],
    responses[1],
    responses[2],
    mean_db
])

np.savetxt(
    RESULT_DIR / "result_classroom_frequency_response.csv",
    table,
    delimiter=",",
    header="Frequency_Hz,Take1_dB,Take2_dB,Take3_dB,MeanPower_dB",
    comments="",
    fmt="%.6f"
)

print("\n========== OUTPUT FILES ==========")
print(FIG_DIR / "classroom_frequency_response.png")
print(FIG_DIR / "classroom_frequency_response.pdf")
print(RESULT_DIR / "result_classroom_frequency_response.csv")

print("\nFREQUENCY RESPONSE ANALYSIS COMPLETE")
