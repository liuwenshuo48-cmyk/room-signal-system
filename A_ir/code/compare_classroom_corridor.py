"""
Purpose:
Compare classroom and corridor measurement results.

Inputs:
- data/processed/results/result_classroom_frequency_response.csv
- data/processed/results/result_corridor_frequency_response.csv

Outputs:
- figs/comparison/classroom_vs_corridor_comparison.png
- data/processed/results/result_classroom_vs_corridor_summary.csv

Run:
PYTHONPATH=. python A_ir/compare_classroom_corridor.py
"""

from pathlib import Path
import csv
import math
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

CLASSROOM_CSV = ROOT / "data/processed/results/result_classroom_frequency_response.csv"
CORRIDOR_CSV = ROOT / "data/processed/results/result_corridor_frequency_response.csv"

FIG_DIR = ROOT / "figs/comparison"
OUT_CSV = ROOT / "data/processed/results/result_classroom_vs_corridor_summary.csv"

FIG_DIR.mkdir(parents=True, exist_ok=True)

# These are your measured mean T10 RT60 values from the previous scripts
classroom_rt60 = 0.7435
classroom_std = 0.0207
classroom_cv = 2.78

corridor_rt60 = 0.8704
corridor_std = 0.0170
corridor_cv = 1.95


def load_csv_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def band_mean_response(rows, fc, bw=50):
    vals_mean = []
    vals_t1 = []
    vals_t2 = []
    vals_t3 = []

    for r in rows:
        freq = float(r["Frequency_Hz"])
        if abs(freq - fc) <= bw:
            vals_t1.append(float(r["Take1_dB"]))
            vals_t2.append(float(r["Take2_dB"]))
            vals_t3.append(float(r["Take3_dB"]))
            vals_mean.append(float(r["MeanPower_dB"]))

    if not vals_mean:
        raise ValueError(f"No data found around {fc} Hz")

    return {
        "Take1_dB": float(np.mean(vals_t1)),
        "Take2_dB": float(np.mean(vals_t2)),
        "Take3_dB": float(np.mean(vals_t3)),
        "MeanPower_dB": float(np.mean(vals_mean)),
    }


classroom_rows = load_csv_rows(CLASSROOM_CSV)
corridor_rows = load_csv_rows(CORRIDOR_CSV)

classroom_4k = band_mean_response(classroom_rows, 4000, 50)
classroom_7k = band_mean_response(classroom_rows, 7000, 50)

corridor_4k = band_mean_response(corridor_rows, 4000, 50)
corridor_7k = band_mean_response(corridor_rows, 7000, 50)

print("========== CLASSROOM VS CORRIDOR SUMMARY ==========")
print(f"Classroom RT60 (T10 mean): {classroom_rt60:.4f} s")
print(f"Corridor  RT60 (T10 mean): {corridor_rt60:.4f} s")
print()

print("Classroom 4 kHz mean power response:", round(classroom_4k["MeanPower_dB"], 3), "dB")
print("Classroom 7 kHz mean power response:", round(classroom_7k["MeanPower_dB"], 3), "dB")
print("Corridor  4 kHz mean power response:", round(corridor_4k["MeanPower_dB"], 3), "dB")
print("Corridor  7 kHz mean power response:", round(corridor_7k["MeanPower_dB"], 3), "dB")

# ---------- Plot ----------
fig, axes = plt.subplots(2, 1, figsize=(10, 10))

# 1) RT60 comparison
rooms = ["Classroom", "Corridor"]
rt_vals = [classroom_rt60, corridor_rt60]
rt_err = [classroom_std, corridor_std]

axes[0].bar(rooms, rt_vals, yerr=rt_err, capsize=8)
axes[0].set_ylabel("RT60 from T10 (s)")
axes[0].set_title("Reverberation Time Comparison")
axes[0].grid(True, axis="y", alpha=0.3)

for i, v in enumerate(rt_vals):
    axes[0].text(i, v + 0.02, f"{v:.4f} s", ha="center", va="bottom", fontsize=11)

# 2) Carrier-frequency response comparison
freq_labels = ["4 kHz", "7 kHz"]
x = np.arange(len(freq_labels))
width = 0.35

classroom_resp = [
    classroom_4k["MeanPower_dB"],
    classroom_7k["MeanPower_dB"],
]
corridor_resp = [
    corridor_4k["MeanPower_dB"],
    corridor_7k["MeanPower_dB"],
]

axes[1].bar(x - width/2, classroom_resp, width, label="Classroom")
axes[1].bar(x + width/2, corridor_resp, width, label="Corridor")
axes[1].set_xticks(x)
axes[1].set_xticklabels(freq_labels)
axes[1].set_ylabel("Mean power response (dB)")
axes[1].set_title("Carrier-Frequency Response Comparison")
axes[1].grid(True, axis="y", alpha=0.3)
axes[1].legend()

for i, v in enumerate(classroom_resp):
    axes[1].text(i - width/2, v + 0.4, f"{v:.2f}", ha="center", va="bottom", fontsize=10)

for i, v in enumerate(corridor_resp):
    axes[1].text(i + width/2, v + 0.4, f"{v:.2f}", ha="center", va="bottom", fontsize=10)

fig.tight_layout()
out_fig = FIG_DIR / "classroom_vs_corridor_comparison.png"
fig.savefig(out_fig, dpi=300)
plt.close(fig)

# ---------- Save summary CSV ----------
with open(OUT_CSV, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Metric", "Classroom", "Corridor"])
    writer.writerow(["Mean_T10_RT60_s", f"{classroom_rt60:.4f}", f"{corridor_rt60:.4f}"])
    writer.writerow(["RT60_std_s", f"{classroom_std:.4f}", f"{corridor_std:.4f}"])
    writer.writerow(["RT60_CV_percent", f"{classroom_cv:.2f}", f"{corridor_cv:.2f}"])
    writer.writerow(["Response_4kHz_dB", f"{classroom_4k['MeanPower_dB']:.4f}", f"{corridor_4k['MeanPower_dB']:.4f}"])
    writer.writerow(["Response_7kHz_dB", f"{classroom_7k['MeanPower_dB']:.4f}", f"{corridor_7k['MeanPower_dB']:.4f}"])

print()
print("Saved figure:", out_fig)
print("Saved CSV:", OUT_CSV)
print("COMPARISON COMPLETE")
