# Member B: rt60_real; inputs and outputs are relative to repository root.
# Input: B_reverb/inputs (prepared dry audio and frozen A IR); outputs: B_reverb/real_v1.
# Run: python B_reverb/rt60_real.py
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import csv

root = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(root))
from common.constants import FS
output = root / "B_reverb/real_v1"
ir_dir = root / "B_reverb/inputs/ir"

fs = FS

plt.rcParams.update({"font.size": 14})


# Schroeder energy decay curve
def energy_decay(h):
    energy = np.cumsum(h[::-1] ** 2)[::-1]

    return 10 * np.log10(
        np.maximum(energy / energy[0], 1e-15)
    )


# Estimate RT60 and fitting quality
def estimate_rt60(t, edc, lower):
    mask = (edc <= -5) & (edc >= lower)

    if np.sum(mask) < 10:
        return np.nan, np.nan, np.nan, np.nan

    slope, intercept = np.polyfit(
        t[mask], edc[mask], 1
    )

    fitted = slope * t[mask] + intercept

    error = np.sum((edc[mask] - fitted) ** 2)
    total = np.sum(
        (edc[mask] - np.mean(edc[mask])) ** 2
    )

    r2 = 1 - error / max(total, 1e-15)

    rt60 = -60 / slope if slope < 0 else np.nan

    return rt60, r2, slope, intercept


records = []
room_rt60 = {}

fig, axes = plt.subplots(
    2, 1, figsize=(12, 10)
)

for ax, room in zip(
    axes, ["classroom", "corridor"]
):

    h = np.load(output / f"ir_{room}_mean.npy")

    t = np.arange(len(h)) / fs
    edc = energy_decay(h)

    ax.plot(t, edc, label="Energy decay")

    print(f"\n===== {room.upper()} =====")

    for method, lower in [
        ("T10", -15),
        ("T20", -25),
        ("T30", -35)
    ]:

        rt60, r2, slope, intercept = estimate_rt60(
            t, edc, lower
        )

        records.append([
            room, "Representative IR",
            method, rt60, r2
        ])

        print(
            f"{method}: {rt60:.6f} s, "
            f"R2={r2:.6f}"
        )

        if method == "T10":
            room_rt60[room] = rt60

            fit_t = np.linspace(0, rt60, 500)

            ax.plot(
                fit_t,
                slope * fit_t + intercept,
                "--",
                label=f"T10 estimate: {rt60:.3f} s"
            )

    for level in [-5, -15, -25, -35]:
        ax.axhline(
            level, color="gray",
            linestyle=":", alpha=0.6
        )

    ax.axhline(-60, color="red", linestyle=":")

    ax.set_title(f"{room.title()} Energy Decay")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Relative Energy (dB)")
    ax.set_ylim(-80, 5)
    ax.legend()
    ax.grid(alpha=0.3)

    # Check all three original measurements
    files = sorted(
        (ir_dir / f"{room}_ir").glob("*.npy")
    )

    for i, file in enumerate(files, start=1):

        h_take = np.load(file)
        t_take = np.arange(len(h_take)) / fs
        edc_take = energy_decay(h_take)

        for method, lower in [
            ("T10", -15),
            ("T20", -25),
            ("T30", -35)
        ]:

            rt60, r2, _, _ = estimate_rt60(
                t_take, edc_take, lower
            )

            records.append([
                room, f"Take {i}",
                method, rt60, r2
            ])

            if method == "T10":
                print(
                    f"Take {i}: {rt60:.6f} s, "
                    f"R2={r2:.6f}"
                )

fig.tight_layout()
fig.savefig(
    output / "real_rt60_decay.png", dpi=300
)

# Compare representative RT60 values
fig2, ax2 = plt.subplots(figsize=(8, 6))

labels = ["Classroom", "Corridor"]

values = [
    room_rt60["classroom"],
    room_rt60["corridor"]
]

bars = ax2.bar(labels, values)

ax2.bar_label(bars, fmt="%.3f s", padding=5)
ax2.set_title("Estimated RT60 Comparison (T10)")
ax2.set_ylabel("RT60 (s)")
ax2.margins(y=0.2)
ax2.grid(axis="y", alpha=0.3)

fig2.tight_layout()
fig2.savefig(
    output / "real_rt60_comparison.png", dpi=300
)

# Save all numerical results
with open(
    output / "real_rt60_results.csv",
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Room", "Measurement",
        "Method", "RT60_s", "R_squared"
    ])

    writer.writerows(records)

difference = (
    room_rt60["corridor"] /
    room_rt60["classroom"] - 1
) * 100

print("\n===== FINAL COMPARISON =====")
print(f"Classroom: {values[0]:.6f} s")
print(f"Corridor: {values[1]:.6f} s")
print(f"Difference: {difference:.2f}%")
print("RT60 analysis completed successfully!")

plt.show()