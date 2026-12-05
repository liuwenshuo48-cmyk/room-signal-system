r"""用途：从完整去重账本绘制真实距离/音量结果，保留失败和追加样本。

运行：.venv\Scripts\python.exe -W error -m C_modem.plot_field_results
输出：materials/C/10_final_figures/中的PNG/PDF/SVG、CSV、数据与说明。
统计：观察比例及名义95%精确二项区间；假设组内独立同概率，未控制时变混杂。
"""

import csv
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT.parent / "cache" / "matplotlib"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binomtest

from C_modem.field_trials import rebuild_index


OUTPUT = ROOT / "materials" / "C" / "10_final_figures"


def draw(rows, title, subtitle, xlabels, xlabel, stem):
    values = np.array([row["successes"] / row["trials"] for row in rows])
    lower = np.array([row["ci_low"] for row in rows])
    upper = np.array([row["ci_high"] for row in rows])
    assert np.all((0 <= lower) & (lower <= values) & (values <= upper) & (upper <= 1))
    x = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    fig.subplots_adjust(left=0.13, right=0.96, bottom=0.16, top=0.73)
    fig.suptitle(title, fontsize=18, y=0.97)
    fig.text(0.5, 0.90, subtitle, ha="center", fontsize=14)
    fig.text(0.5, 0.83, "Whiskers: nominal 95% exact binomial intervals", ha="center", fontsize=14)
    ax.bar(x, values, width=0.52, color="#9EBBD5", edgecolor="#2463A0", linewidth=1)
    ax.errorbar(x, values, yerr=np.vstack((values-lower, upper-values)),
                fmt="o", color="#26394D", markersize=6, linewidth=1.5, capsize=6)
    for index, row in enumerate(rows):
        ax.text(index, row["ci_high"] + 0.055, f"{row['successes']}/{row['trials']}",
                ha="center", va="bottom", fontsize=14)
    ax.set(xticks=x, xticklabels=xlabels, xlabel=xlabel, ylabel="Observed frame success proportion",
           ylim=(-0.04, 1.20), yticks=[0, 0.25, 0.5, 0.75, 1])
    ax.grid(axis="y", color="#D9DEE5", linewidth=0.6)
    ax.set_axisbelow(True)
    fig.canvas.draw()
    (OUTPUT / f"{stem}.layout.json").write_text(json.dumps(
        dict(figure_inches=list(fig.get_size_inches()), axes_bounds=list(ax.get_position().bounds),
             panel_alignment="not applicable: single panel"), indent=2)+"\n", encoding="utf-8")
    fig.savefig(OUTPUT / f"{stem}.png", dpi=300)
    fig.savefig(OUTPUT / f"{stem}.pdf")
    fig.savefig(OUTPUT / f"{stem}.svg")
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    all_results = rebuild_index()
    eligible = [g for g in all_results["groups"] if g["source"] == "acoustic"
                and g["distance_m"] is not None and g["phone"] == "iPhone 15 Pro"
                and g["room"] == "宿舍" and g["carrier_hz"] == 4000 and g["baud"] == 50]
    distance = sorted([g for g in eligible if g["volume_percent"] == 50
                       and g["distance_m"] in (0.3, 1.0, 2.0)], key=lambda g: g["distance_m"])
    volume = sorted([g for g in eligible if g["distance_m"] == 1.0
                     and g["volume_percent"] in (30, 50, 70)], key=lambda g: g["volume_percent"])
    if len(distance) != 3 or len(volume) != 3:
        raise ValueError("Expected all three measured distance and volume groups")
    data = {}
    for kind, groups, key in (("distance", distance, "distance_m"), ("volume", volume, "volume_percent")):
        rows = []
        for group in groups:
            n, successes = group["trials"], group["message_successes"]
            assert successes == group["crc_passes"]
            interval = binomtest(successes, n).proportion_ci(confidence_level=0.95, method="exact")
            rows.append(dict(condition=group[key], successes=successes, trials=n,
                             success_proportion=successes/n, ci_low=float(interval.low), ci_high=float(interval.high),
                             payload_errors=group["payload_bit_errors"] if group["payload_bits_compared"] else None,
                             payload_bits=group["payload_bits_compared"],
                             conditional_payload_ber=group["conditional_payload_ber"],
                             ber_unavailable_trials=group["ber_unavailable_trials"]))
        data[kind] = rows
        with (OUTPUT / f"{kind}_figure_data.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
    data["provenance"] = dict(uses_all_original_and_additional_trials=True,
                              selected_three_sample_table_not_used=True,
                              known_condition_unique_recordings=sum(g["trials"] for g in eligible),
                              unknown_distance_acoustic_recordings=sum(g["trials"] for g in all_results["groups"]
                                                                        if g["source"] == "acoustic" and g["distance_m"] is None),
                              note="Overlapping 1 m/50% group appears in both figures; do not count it twice. No acoustic failures excluded.")
    (OUTPUT / "figure_data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"],
                         "font.size": 14, "axes.labelsize": 14, "xtick.labelsize": 14,
                         "ytick.labelsize": 14, "pdf.fonttype": 42, "svg.fonttype": "none",
                         "axes.spines.top": False, "axes.spines.right": False})
    draw(data["distance"], "Observed reception differed across the tested distances",
         "Acoustic trials | Phone volume ≈50% | Same OUC packet | All repeats retained",
         ["0.3", "1", "2"], "Phone-to-microphone distance (m)", "01_distance_success")
    draw(data["volume"], "Reception varied across volume settings and recording batches",
         "Acoustic trials | Distance 1 m | Same OUC packet | All repeats retained",
         ["30", "50", "70"], "Approximate phone volume setting (%)", "02_volume_success")
    print(json.dumps(data, indent=2, ensure_ascii=True))
    print("PASS: all-trial field figures and source data exported")


if __name__ == "__main__":
    main()
