"""
visualise.py
------------
Chart generation for LCCA results across all bands and segments.

Produces:
  - NPC comparison bar charts
  - LCOE comparison bar charts
  - LOLP comparison bar charts
  - Energy source contribution stacked bar charts
  - Cross-band summary charts

Reference: Chapter 4, Figures 4.1–4.55
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os
from lcca import LCCAEngine, TARIFF_BANDS, CONSUMER_PROFILES

RESULTS_DIR = "results"

CONFIGS = [
    "Grid Only",
    "Grid + Solar",
    "Grid + Solar + Battery",
    "Grid + Solar + Battery + Diesel",
    "Solar + Battery + Diesel",
]

CONFIG_COLORS = {
    "Grid Only":                      "#9E9E9E",
    "Grid + Solar":                   "#4CAF50",
    "Grid + Solar + Battery":         "#2196F3",
    "Grid + Solar + Battery + Diesel": "#FF9800",
    "Solar + Battery + Diesel":        "#F44336",
}

SHORT_LABELS = ["Grid\nOnly", "Grid +\nSolar", "Grid+Solar\n+Battery",
                "Grid+Solar\n+Bat+Diesel", "Solar+Bat\n+Diesel"]


def _run(band_key, segment):
    band     = TARIFF_BANDS[band_key]
    consumer = CONSUMER_PROFILES[segment]
    return LCCAEngine(band, consumer).run()


def _save_dir(segment, band_key):
    d = os.path.join(RESULTS_DIR, segment, f"band_{band_key.lower()}")
    os.makedirs(d, exist_ok=True)
    return d


def plot_npc(band_key: str, segment: str):
    results = _run(band_key, segment)
    npcs    = [results["configs"][c]["npc"] / 1e6 for c in CONFIGS]
    optimal = results["optimal"]
    colors  = [CONFIG_COLORS[c] for c in CONFIGS]
    edge    = ["gold" if c == optimal else "white" for c in CONFIGS]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(SHORT_LABELS, npcs, color=colors, edgecolor=edge,
                  linewidth=2, width=0.6)
    ax.bar_label(bars, labels=[f"₦{v:.1f}M" for v in npcs],
                 padding=4, fontsize=8)

    ax.set_ylabel("Net Present Cost (₦ Million)")
    ax.set_title(f"Net Present Cost Comparison — {TARIFF_BANDS[band_key].label} "
                 f"{segment.title()} Consumers (25-Year Analysis)",
                 fontweight="bold")
    ax.grid(axis="y", alpha=0.3)

    patch = mpatches.Patch(edgecolor="gold", facecolor="none",
                           linewidth=2, label=f"Optimal: {optimal}")
    ax.legend(handles=[patch], fontsize=8)
    plt.tight_layout()
    path = os.path.join(_save_dir(segment, band_key), "npc_comparison.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] {path}")


def plot_lcoe(band_key: str, segment: str):
    results = _run(band_key, segment)
    lcoes   = [results["configs"][c]["lcoe"] for c in CONFIGS]
    optimal = results["optimal"]
    colors  = [CONFIG_COLORS[c] for c in CONFIGS]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(SHORT_LABELS, lcoes, color=colors, width=0.6,
                  edgecolor=["gold" if c == optimal else "white" for c in CONFIGS],
                  linewidth=2)
    ax.bar_label(bars, labels=[f"₦{v:.0f}" for v in lcoes],
                 padding=4, fontsize=8)
    ax.set_ylabel("Levelised Cost of Energy (₦/kWh)")
    ax.set_title(f"LCOE Comparison — {TARIFF_BANDS[band_key].label} "
                 f"{segment.title()} Consumers",
                 fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = os.path.join(_save_dir(segment, band_key), "lcoe_comparison.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] {path}")


def plot_lolp(band_key: str, segment: str):
    results = _run(band_key, segment)
    lolps   = [results["configs"][c]["lolp"] * 100 for c in CONFIGS]
    colors  = [CONFIG_COLORS[c] for c in CONFIGS]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(SHORT_LABELS, lolps, color=colors, width=0.6, edgecolor="white")
    ax.bar_label(bars, labels=[f"{v:.1f}%" for v in lolps],
                 padding=4, fontsize=8)
    ax.set_ylabel("Loss of Load Probability (%)")
    ax.set_title(f"System Reliability — {TARIFF_BANDS[band_key].label} "
                 f"{segment.title()} Consumers",
                 fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = os.path.join(_save_dir(segment, band_key), "lolp_comparison.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] {path}")


def plot_energy_source(band_key: str, segment: str):
    results = _run(band_key, segment)

    solar_vals  = [results["configs"][c]["solar_pct"]  * 100 for c in CONFIGS]
    diesel_vals = [results["configs"][c]["diesel_pct"] * 100 for c in CONFIGS]
    grid_vals   = [results["configs"][c]["grid_pct"]   * 100 for c in CONFIGS]

    x = np.arange(len(CONFIGS))
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(x, grid_vals,   label="Grid",   color="#9E9E9E", width=0.6)
    ax.bar(x, solar_vals,  label="Solar",  color="#FFEB3B", width=0.6,
           bottom=grid_vals)
    ax.bar(x, diesel_vals, label="Diesel", color="#FF5722", width=0.6,
           bottom=[g + s for g, s in zip(grid_vals, solar_vals)])

    ax.set_xticks(x)
    ax.set_xticklabels(SHORT_LABELS, fontsize=8)
    ax.set_ylabel("Energy Contribution (%)")
    ax.set_title(f"Energy Source Contribution — {TARIFF_BANDS[band_key].label} "
                 f"{segment.title()} Consumers",
                 fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = os.path.join(_save_dir(segment, band_key), "energy_source_contribution.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] {path}")


def plot_cross_band_summary():
    """NPC and LCOE for optimal config across all bands — residential."""
    bands    = ["A", "B", "C", "D"]
    opt_npcs = []
    opt_lcoes = []
    opt_names = []

    for bk in bands:
        r = _run(bk, "residential")
        opt = r["optimal"]
        opt_names.append(opt)
        opt_npcs.append(r["configs"][opt]["npc"] / 1e6)
        opt_lcoes.append(r["configs"][opt]["lcoe"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    colors = [CONFIG_COLORS.get(n, "#607D8B") for n in opt_names]

    ax1.bar([f"Band {b}" for b in bands], opt_npcs, color=colors, edgecolor="white", width=0.5)
    ax1.set_ylabel("NPC (₦ Million)")
    ax1.set_title("Optimal NPC by Tariff Band\n(Residential)", fontweight="bold")
    for i, (v, name) in enumerate(zip(opt_npcs, opt_names)):
        ax1.text(i, v + 0.5, f"₦{v:.1f}M\n({name.replace(' + ', '+')[:12]})",
                 ha="center", fontsize=7)
    ax1.grid(axis="y", alpha=0.3)

    ax2.bar([f"Band {b}" for b in bands], opt_lcoes, color=colors, edgecolor="white", width=0.5)
    ax2.set_ylabel("LCOE (₦/kWh)")
    ax2.set_title("Optimal LCOE by Tariff Band\n(Residential)", fontweight="bold")
    for i, v in enumerate(opt_lcoes):
        ax2.text(i, v + 0.5, f"₦{v:.0f}", ha="center", fontsize=8)
    ax2.grid(axis="y", alpha=0.3)

    plt.suptitle("Cross-Band Summary — Economically Optimal Configurations",
                 fontweight="bold", fontsize=11)
    plt.tight_layout()
    os.makedirs(os.path.join(RESULTS_DIR, "cross_band"), exist_ok=True)
    path = os.path.join(RESULTS_DIR, "cross_band", "cross_band_summary.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] {path}")


if __name__ == "__main__":
    for band in ["A", "B", "C", "D"]:
        for seg in ["residential", "commercial"]:
            plot_npc(band, seg)
            plot_lcoe(band, seg)
            plot_lolp(band, seg)
            plot_energy_source(band, seg)
    plot_cross_band_summary()
    print("\n[✓] All charts generated.")
