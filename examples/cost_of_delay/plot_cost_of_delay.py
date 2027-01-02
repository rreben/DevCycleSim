"""Draws the chart for the results of cost_of_delay.py.

Usage: python plot_cost_of_delay.py results.csv chart.png
"""
import csv
import sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

INK, MUTED = "#191919", "#666666"
COLORS = {1: "#257de0", 10: "#f47230", 20: "#00b894", 60: "#f2a600"}
NAMES = {1: "Fluss", 10: "Batch 10", 20: "Batch 20", 60: "Batch 60"}

features, durations = defaultdict(list), defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    # The chart shows the fixed team with the default rework factor only
    if r["team"] == "fixed" and float(r["factor"]) == 0.05:
        batch = int(r["batch"])
        features[batch] += [int(r[n]) for n in r if n.startswith("feature_")]
        durations[batch].append(int(r["duration"]))

days = np.arange(0, 231)
fig, axes = plt.subplots(2, 1, figsize=(9, 7.6))
for ax, data, title, ylabel in zip(axes, (features, durations), (
        "Ertragsprojekt: Jedes fertige Feature bringt Nutzen",
        "Regulatorisches Projekt: Nur der Termin zählt"), (
        "Anteil am vollen Nutzen", "Anteil fertiger Läufe")):
    for b, color in COLORS.items():
        y = [np.mean(np.array(data[b]) <= d) * 100 for d in days]
        ax.plot(days, y, color=color, lw=2, label=NAMES[b])
        if data is features:
            delay = np.mean(data[b]) - np.mean(data[1])
            note = f"\n+{delay:.0f} Tage" if b > 1 else ""
        else:
            safe = np.quantile(data[b], 0.95, method="inverted_cdf")
            note = f"\nTag {safe:.0f}"
        ax.annotate(NAMES[b] + note, (np.mean(durations[b]), 103),
                    ha="center", va="bottom", color=INK, fontsize=9.5,
                    annotation_clip=False)
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=34)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.set_xlabel("Arbeitstag", color=MUTED)
    ax.set_ylim(0, 102)
    ax.set_xlim(0, 230)
    ax.set_yticks(range(0, 101, 25), [f"{v} %" for v in range(0, 101, 25)])
    ax.grid(axis="y", color="#e7e7e7", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[1].axhline(95, color=MUTED, lw=1.5, ls=(0, (6, 4)), zorder=1)
axes[1].annotate("95 %", (230, 95), xytext=(4, 0), va="center", color=MUTED,
                 textcoords="offset points", annotation_clip=False)
fig.suptitle("Große Batches liefern Wochen später", x=0.012, y=0.985,
             ha="left", fontsize=14, fontweight="bold", color=INK)
fig.text(0.012, 0.915, "Festes Team, Rework-Faktor 0,05, simulierte Läufe. "
         "Oben: mittlere Verspätung der Features gegenüber dem Fluss.\n"
         "Unten: erster Tag, bis zu dem 95 % der Läufe ganz fertig sind.",
         color=MUTED, fontsize=10)
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left",
           bbox_to_anchor=(0.005, 0.91), ncol=4, frameon=False,
           labelcolor=MUTED)
fig.tight_layout(rect=(0, 0, 1, 0.875), h_pad=2)
fig.savefig(sys.argv[2], dpi=200, facecolor="white")
