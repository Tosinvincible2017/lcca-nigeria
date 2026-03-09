"""
monte_carlo.py
--------------
Monte Carlo simulation for LCCA uncertainty quantification.

Assigns probability distributions to key input parameters and runs
n iterations to produce confidence intervals for NPC and LCOE.

Reference: Chapter 4, Section 4.2.5 — Monte Carlo Simulation (n=1,000)
"""

import numpy as np
import matplotlib.pyplot as plt
import os
from dataclasses import replace
from lcca import LCCAEngine, TARIFF_BANDS, CONSUMER_PROFILES, TechParameters

RESULTS_DIR = "results"


def _sample_params(rng: np.random.Generator) -> TechParameters:
    """
    Sample a TechParameters instance from defined probability distributions.

    Distributions:
        Capital costs:   Triangular (min=0.75×base, mode=base, max=1.30×base)
        Diesel price:    Log-normal (mu=base, sigma=0.20)
        Discount rate:   Normal (mean=0.10, std=0.02), clipped to [0.04, 0.20]
    """
    def tri(base, lo=0.75, hi=1.30):
        return rng.triangular(base * lo, base, base * hi)

    discount = float(np.clip(rng.normal(0.10, 0.02), 0.04, 0.20))

    return TechParameters(
        solar_capex_per_kwp    = tri(450_000),
        battery_capex_per_kwh  = tri(285_000),
        diesel_capex_per_kw    = tri(120_000),
        diesel_price_per_litre = float(rng.lognormal(
            np.log(1_300), 0.20)),
        discount_rate          = discount,
        solar_om_rate          = tri(0.01, 0.80, 1.20),
        diesel_om_rate         = tri(0.025, 0.80, 1.20),
    )


def run_simulation(band_key: str, segment: str,
                   config_name: str = "Grid + Solar",
                   n_iterations: int = 1_000,
                   seed: int = 42) -> dict:
    """
    Run Monte Carlo simulation for a specific band / segment / configuration.

    Returns
    -------
    dict with keys: npc_samples, lcoe_samples, lolp_samples,
                    npc_mean, lcoe_mean, npc_p5, npc_p95, lcoe_p5, lcoe_p95
    """
    band     = TARIFF_BANDS[band_key]
    consumer = CONSUMER_PROFILES[segment]
    rng      = np.random.default_rng(seed)

    npc_samples  = []
    lcoe_samples = []

    for _ in range(n_iterations):
        params  = _sample_params(rng)
        engine  = LCCAEngine(band, consumer, params)
        results = engine.run()
        cfg     = results["configs"].get(config_name)
        if cfg:
            npc_samples.append(cfg["npc"])
            lcoe_samples.append(cfg["lcoe"])

    npc_arr  = np.array(npc_samples)
    lcoe_arr = np.array(lcoe_samples)

    summary = {
        "band":          band.label,
        "segment":       segment,
        "config":        config_name,
        "n":             n_iterations,
        "npc_mean":      float(np.mean(npc_arr)),
        "npc_p5":        float(np.percentile(npc_arr, 5)),
        "npc_p95":       float(np.percentile(npc_arr, 95)),
        "lcoe_mean":     float(np.mean(lcoe_arr)),
        "lcoe_p5":       float(np.percentile(lcoe_arr, 5)),
        "lcoe_p95":      float(np.percentile(lcoe_arr, 95)),
        "npc_samples":   npc_arr,
        "lcoe_samples":  lcoe_arr,
    }

    print(f"[MC] {band.label} {segment} | {config_name}")
    print(f"     NPC:  ₦{summary['npc_mean']/1e6:.2f}M "
          f"(P5=₦{summary['npc_p5']/1e6:.2f}M, P95=₦{summary['npc_p95']/1e6:.2f}M)")
    print(f"     LCOE: ₦{summary['lcoe_mean']:.1f}/kWh "
          f"(P5=₦{summary['lcoe_p5']:.1f}, P95=₦{summary['lcoe_p95']:.1f})")
    return summary


def plot_distributions(summary: dict, save_dir: str = None):
    """Plot NPC and LCOE probability distributions side by side."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # NPC distribution
    ax1.hist(summary["npc_samples"] / 1e6, bins=50,
             color="#2196F3", edgecolor="white", alpha=0.85)
    ax1.axvline(summary["npc_mean"] / 1e6, color="navy",
                linestyle="--", label=f"Mean: ₦{summary['npc_mean']/1e6:.2f}M")
    ax1.axvline(summary["npc_p5"] / 1e6,  color="red",
                linestyle=":", label=f"P5: ₦{summary['npc_p5']/1e6:.2f}M")
    ax1.axvline(summary["npc_p95"] / 1e6, color="red",
                linestyle=":", label=f"P95: ₦{summary['npc_p95']/1e6:.2f}M")
    ax1.set_xlabel("Net Present Cost (₦M)")
    ax1.set_ylabel("Frequency")
    ax1.set_title(f"NPC Distribution\n{summary['band']} {summary['segment'].title()}")
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.3)

    # LCOE distribution
    ax2.hist(summary["lcoe_samples"], bins=50,
             color="#4CAF50", edgecolor="white", alpha=0.85)
    ax2.axvline(summary["lcoe_mean"], color="darkgreen",
                linestyle="--", label=f"Mean: ₦{summary['lcoe_mean']:.1f}/kWh")
    ax2.axvline(summary["lcoe_p5"],  color="red",
                linestyle=":", label=f"P5: ₦{summary['lcoe_p5']:.1f}/kWh")
    ax2.axvline(summary["lcoe_p95"], color="red",
                linestyle=":", label=f"P95: ₦{summary['lcoe_p95']:.1f}/kWh")
    ax2.set_xlabel("LCOE (₦/kWh)")
    ax2.set_ylabel("Frequency")
    ax2.set_title(f"LCOE Distribution  (n={summary['n']:,})\n"
                  f"{summary['config']}")
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.3)

    plt.suptitle(f"Monte Carlo Simulation — {summary['band']} "
                 f"{summary['segment'].title()} | {summary['config']}",
                 fontsize=11, fontweight="bold")
    plt.tight_layout()

    save_dir = save_dir or os.path.join(
        RESULTS_DIR, summary["segment"],
        f"band_{summary['band'][-1].lower()}")
    os.makedirs(save_dir, exist_ok=True)
    path = os.path.join(save_dir, "monte_carlo_distributions.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[✓] Saved: {path}")


if __name__ == "__main__":
    for band in ["A", "B", "C", "D"]:
        for seg in ["residential", "commercial"]:
            s = run_simulation(band, seg, n_iterations=1_000)
            plot_distributions(s)
