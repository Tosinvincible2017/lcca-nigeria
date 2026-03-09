"""
sensitivity.py
--------------
One-at-a-Time (OAT) and Tornado Chart sensitivity analysis for the
LCCA model.

Varies each input parameter independently across a defined range while
holding all others at base values, measuring the LCOE and NPC response.

Reference: Chapter 4, Sections 4.2.5, Figures 4.20–4.21, 4.33–4.34,
           4.40–4.41, 4.47–4.48, 4.54–4.55
"""

import numpy as np
import matplotlib.pyplot as plt
import os
from dataclasses import replace
from lcca import LCCAEngine, TARIFF_BANDS, CONSUMER_PROFILES, TechParameters

RESULTS_DIR = "results"

# ── Parameter ranges for OAT sweep ────────────────────────────────────────────
OAT_PARAMETERS = {
    "Solar Capital Cost (₦/kWp)":    ("solar_capex_per_kwp",    250_000, 750_000, 11),
    "Battery Capital Cost (₦/kWh)":  ("battery_capex_per_kwh",  150_000, 500_000, 11),
    "Diesel Price (₦/litre)":        ("diesel_price_per_litre",  600,    2_750,   11),
    "Discount Rate":                  ("discount_rate",           0.04,   0.16,    7),
    "Diesel Capital Cost (₦/kW)":    ("diesel_capex_per_kw",     80_000, 180_000, 11),
    "Battery Replacement (fraction)": ("battery_replacement_yr",  7,       15,     5),
}

# ── ±20% tornado variation ─────────────────────────────────────────────────────
TORNADO_PARAMETERS = [
    ("solar_capex_per_kwp",    "Solar Capital Cost"),
    ("battery_capex_per_kwh",  "Battery Capital Cost"),
    ("discount_rate",          "Discount Rate"),
    ("diesel_capex_per_kw",    "Diesel Capital Cost"),
    ("battery_replacement_yr", "Battery Replacement Year"),
    ("solar_om_rate",          "Solar O&M"),
    ("diesel_price_per_litre", "Diesel Fuel Price"),
    ("tariff_escalation",      "Grid Tariff Escalation"),
]


def _lcoe_for_config(band_key, segment, config_name, params):
    band     = TARIFF_BANDS[band_key]
    consumer = CONSUMER_PROFILES[segment]
    engine   = LCCAEngine(band, consumer, params)
    results  = engine.run()
    cfg      = results["configs"].get(config_name, {})
    return cfg.get("lcoe", 0.0)


def oat_analysis(band_key: str, segment: str,
                 config_name: str = "Grid + Solar") -> dict:
    """
    Run one-at-a-time sensitivity analysis.

    Returns dict mapping parameter label → (x_values, lcoe_values)
    """
    base_params = TechParameters()
    base_lcoe   = _lcoe_for_config(band_key, segment, config_name, base_params)
    print(f"[OAT] Base LCOE: ₦{base_lcoe:.1f}/kWh")

    results = {"base_lcoe": base_lcoe, "parameters": {}}

    for label, (attr, lo, hi, n_pts) in OAT_PARAMETERS.items():
        x_vals    = np.linspace(lo, hi, n_pts)
        lcoe_vals = []
        for x in x_vals:
            p = replace(base_params, **{attr: float(x)})
            lcoe_vals.append(_lcoe_for_config(band_key, segment, config_name, p))
        results["parameters"][label] = (x_vals, np.array(lcoe_vals))

    return results


def tornado_analysis(band_key: str, segment: str,
                     config_name: str = "Grid + Solar",
                     variation: float = 0.20) -> dict:
    """
    Compute ±variation% sensitivity for each parameter (Tornado chart).

    Returns list of (label, lcoe_low, lcoe_high) sorted by swing width.
    """
    base_params = TechParameters()
    base_lcoe   = _lcoe_for_config(band_key, segment, config_name, base_params)

    swings = []
    for attr, label in TORNADO_PARAMETERS:
        base_val = getattr(base_params, attr)
        p_low  = replace(base_params, **{attr: base_val * (1 - variation)})
        p_high = replace(base_params, **{attr: base_val * (1 + variation)})
        lcoe_low  = _lcoe_for_config(band_key, segment, config_name, p_low)
        lcoe_high = _lcoe_for_config(band_key, segment, config_name, p_high)
        swings.append((label, lcoe_low, lcoe_high, abs(lcoe_high - lcoe_low)))

    swings.sort(key=lambda x: x[3], reverse=True)
    return {"base_lcoe": base_lcoe, "swings": swings,
            "band": TARIFF_BANDS[band_key].label, "segment": segment,
            "config": config_name, "variation_pct": variation * 100}


# ── Plotting ───────────────────────────────────────────────────────────────────

def plot_oat(oat_results: dict, band_key: str, segment: str,
             config_name: str = "Grid + Solar", save_dir: str = None):
    """Plot OAT sensitivity curves."""
    params = oat_results["parameters"]
    n      = len(params)
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    axes = axes.flatten()

    for i, (label, (x_vals, lcoe_vals)) in enumerate(params.items()):
        ax = axes[i]
        ax.plot(x_vals, lcoe_vals, color="#1976D2", linewidth=2)
        ax.axhline(oat_results["base_lcoe"], color="gray",
                   linestyle="--", linewidth=1, alpha=0.6, label="Base")
        ax.set_title(label, fontsize=8, fontweight="bold")
        ax.set_ylabel("LCOE (₦/kWh)", fontsize=7)
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.3)

    for j in range(n, len(axes)):
        axes[j].set_visible(False)

    band = TARIFF_BANDS[band_key]
    plt.suptitle(f"OAT Sensitivity Analysis — LCOE Response\n"
                 f"{band.label} {segment.title()} | {config_name} "
                 f"(Base: ₦{oat_results['base_lcoe']:.1f}/kWh)",
                 fontsize=11, fontweight="bold")
    plt.tight_layout()

    save_dir = save_dir or os.path.join(
        RESULTS_DIR, segment, f"band_{band_key.lower()}")
    os.makedirs(save_dir, exist_ok=True)
    path = os.path.join(save_dir, "oat_sensitivity.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] Saved OAT: {path}")


def plot_tornado(tornado_results: dict, save_dir: str = None):
    """Plot horizontal tornado chart."""
    swings   = tornado_results["swings"]
    labels   = [s[0] for s in swings]
    lows     = [s[1] for s in swings]
    highs    = [s[2] for s in swings]
    base     = tornado_results["base_lcoe"]
    # Discount rate swings inversely — colour differently
    colors   = ["#E53935" if "Discount" in l else "#1565C0" for l in labels]

    fig, ax = plt.subplots(figsize=(10, max(5, len(labels) * 0.7)))
    y_pos   = range(len(labels))

    for i, (lo, hi, color) in enumerate(zip(lows, highs, colors)):
        left  = min(lo, hi)
        width = abs(hi - lo)
        ax.barh(i, width, left=left, color=color, alpha=0.80, height=0.6)

    ax.axvline(base, color="black", linewidth=1.5, linestyle="--", label=f"Base ₦{base:.1f}/kWh")
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("LCOE (₦/kWh)")
    ax.set_title(
        f"Tornado Chart — LCOE Sensitivity to ±{tornado_results['variation_pct']:.0f}% Variation\n"
        f"{tornado_results['band']} {tornado_results['segment'].title()} | "
        f"{tornado_results['config']} (Base: ₦{base:.2f}/kWh)",
        fontsize=10, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()

    band_key = tornado_results["band"][-1].lower()
    save_dir = save_dir or os.path.join(
        RESULTS_DIR, tornado_results["segment"], f"band_{band_key}")
    os.makedirs(save_dir, exist_ok=True)
    path = os.path.join(save_dir, "tornado_chart.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] Saved Tornado: {path}")


if __name__ == "__main__":
    for band in ["A", "B", "C", "D"]:
        for seg in ["residential", "commercial"]:
            oat = oat_analysis(band, seg)
            plot_oat(oat, band, seg)
            tor = tornado_analysis(band, seg)
            plot_tornado(tor)
