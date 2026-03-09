# LCCA Nigeria: Life Cycle Cost Analysis of Residential & Commercial Energy Systems

> A Python-based LCCA software tool evaluating five energy system configurations across Nigeria's four NERC tariff bands (A–D) — computing Net Present Cost (NPC), Levelised Cost of Energy (LCOE), and Loss of Load Probability (LOLP) over a 25-year horizon. Includes Monte Carlo simulation (n=1,000), one-at-a-time sensitivity analysis, and tornado charts.

---

## System Configurations Evaluated

| # | Configuration | Grid | Solar PV | Battery | Diesel |
|---|---|:---:|:---:|:---:|:---:|
| 1 | Grid Only | ✓ | | | |
| 2 | Grid + Solar | ✓ | ✓ | | |
| 3 | Grid + Solar + Battery | ✓ | ✓ | ✓ | |
| 4 | Grid + Solar + Battery + Diesel | ✓ | ✓ | ✓ | ✓ |
| 5 | Solar + Battery + Diesel (off-grid) | | ✓ | ✓ | ✓ |

---

## NERC Tariff Bands

| Band | Daily Supply | LOLP | Residential Tariff |
|------|-------------|------|-------------------|
| A | ≥ 20 hrs/day | 25.00% | ₦225/kWh |
| B | 16–20 hrs/day | 37.50% | ₦63/kWh |
| C | 12–16 hrs/day | 58.33% | ₦50/kWh |
| D | < 12 hrs/day | 70.83% | ₦34/kWh |

---

## Key Findings

### Residential Consumers

**Band A** — Grid + Solar is optimal at ₦52.30M NPC, a **38.3% saving** over Grid Only (₦84.80M). Solar provides 45.7% of energy.

**Band B** — Grid + Solar remains optimal at ₦16.05M, a **22.2% saving**. Solar contribution rises to 52.6% as grid reliability falls.

**Band C** — Grid + Solar optimal at ₦8.32M (**12.4% saving**). Solar reaches 80.8% contribution. Battery storage costs 154% more for only 5.76pp LOLP improvement — decisively uneconomical.

**Band D** — Counterintuitively, **Grid Only** (₦6.23M) is optimal. Extremely low tariffs mean solar capital cost cannot be recovered, creating a structural energy poverty trap.

### Commercial Consumers
All trends mirror residential findings at a consistent **2.9× scale multiplier**, confirming scale-invariant cost structure. VoLL-adjusted analysis reverses Band C optimal to Grid + Solar + Battery + Diesel.

### Cross-Cutting Findings
- Battery storage premium is **technology-cost-driven** and nearly constant (₦12.80M) across bands — not tariff-driven
- Solar + Battery + Diesel NPC is **invariant across all bands** (~₦97.6M), confirming full grid independence from tariff variation
- Post-subsidy diesel prices (₦1,300+/litre) have rendered diesel-dependent systems non-competitive
- Renewable-dominant systems offer **energy price insurance** — fixing lifetime costs at point of installation

---

## Results Gallery

### Band A — Residential

| NPC Comparison | LCOE Comparison |
|:---:|:---:|
| ![NPC Band A](results/residential/band_a/npc_comparison.png) | ![LCOE Band A](results/residential/band_a/lcoe_comparison.png) |

| LOLP Comparison | Energy Source Contribution |
|:---:|:---:|
| ![LOLP Band A](results/residential/band_a/lolp_comparison.png) | ![Energy Band A](results/residential/band_a/energy_source_contribution.png) |

| Monte Carlo Distributions |
|:---:|
| ![MC Band A](results/residential/band_a/monte_carlo_distributions.png) |

---

### Band B — Residential

| NPC Comparison | LCOE Comparison |
|:---:|:---:|
| ![NPC Band B](results/residential/band_b/npc_comparison.png) | ![LCOE Band B](results/residential/band_b/lcoe_comparison.png) |

| LOLP Comparison | Energy Source Contribution |
|:---:|:---:|
| ![LOLP Band B](results/residential/band_b/lolp_comparison.png) | ![Energy Band B](results/residential/band_b/energy_source_contribution.png) |

| Monte Carlo Distributions |
|:---:|
| ![MC Band B](results/residential/band_b/monte_carlo_distributions.png) |

---

### Band C — Residential

| NPC Comparison | LCOE Comparison |
|:---:|:---:|
| ![NPC Band C](results/residential/band_c/npc_comparison.png) | ![LCOE Band C](results/residential/band_c/lcoe_comparison.png) |

| LOLP Comparison | Energy Source Contribution |
|:---:|:---:|
| ![LOLP Band C](results/residential/band_c/lolp_comparison.png) | ![Energy Band C](results/residential/band_c/energy_source_contribution.png) |

| Monte Carlo Distributions | OAT Sensitivity | Tornado Chart |
|:---:|:---:|:---:|
| ![MC Band C](results/residential/band_c/monte_carlo_distributions.png) | ![OAT Band C](results/residential/band_c/oat_sensitivity.png) | ![Tornado Band C](results/residential/band_c/tornado_chart.png) |

---

### Band D — Residential

| NPC Comparison | LCOE Comparison |
|:---:|:---:|
| ![NPC Band D](results/residential/band_d/npc_comparison.png) | ![LCOE Band D](results/residential/band_d/lcoe_comparison.png) |

| LOLP Comparison | Energy Source Contribution |
|:---:|:---:|
| ![LOLP Band D](results/residential/band_d/lolp_comparison.png) | ![Energy Band D](results/residential/band_d/energy_source_contribution.png) |

---

### Band A — Commercial

| NPC | LCOE | LOLP | Energy Source |
|:---:|:---:|:---:|:---:|
| ![NPC](results/commercial/band_a/npc_comparison.png) | ![LCOE](results/commercial/band_a/lcoe_comparison.png) | ![LOLP](results/commercial/band_a/lolp_comparison.png) | ![Energy](results/commercial/band_a/energy_source_contribution.png) |

| Monte Carlo | OAT Sensitivity | Tornado Chart |
|:---:|:---:|:---:|
| ![MC](results/commercial/band_a/monte_carlo_distributions.png) | ![OAT](results/commercial/band_a/oat_sensitivity.png) | ![Tornado](results/commercial/band_a/tornado_chart.png) |

---

### Band B — Commercial

| NPC | LCOE | LOLP | Energy Source |
|:---:|:---:|:---:|:---:|
| ![NPC](results/commercial/band_b/npc_comparison.png) | ![LCOE](results/commercial/band_b/lcoe_comparison.png) | ![LOLP](results/commercial/band_b/lolp_comparison.png) | ![Energy](results/commercial/band_b/energy_source_contribution.png) |

| Monte Carlo | OAT Sensitivity | Tornado Chart |
|:---:|:---:|:---:|
| ![MC](results/commercial/band_b/monte_carlo_distributions.png) | ![OAT](results/commercial/band_b/oat_sensitivity.png) | ![Tornado](results/commercial/band_b/tornado_chart.png) |

---

### Band C — Commercial

| NPC | LCOE | LOLP | Energy Source |
|:---:|:---:|:---:|:---:|
| ![NPC](results/commercial/band_c/npc_comparison.png) | ![LCOE](results/commercial/band_c/lcoe_comparison.png) | ![LOLP](results/commercial/band_c/lolp_comparison.png) | ![Energy](results/commercial/band_c/energy_source_contribution.png) |

| Monte Carlo | OAT Sensitivity | Tornado Chart |
|:---:|:---:|:---:|
| ![MC](results/commercial/band_c/monte_carlo_distributions.png) | ![OAT](results/commercial/band_c/oat_sensitivity.png) | ![Tornado](results/commercial/band_c/tornado_chart.png) |

---

### Band D — Commercial

| NPC | LCOE | LOLP | Energy Source |
|:---:|:---:|:---:|:---:|
| ![NPC](results/commercial/band_d/npc_comparison.png) | ![LCOE](results/commercial/band_d/lcoe_comparison.png) | ![LOLP](results/commercial/band_d/lolp_comparison.png) | ![Energy](results/commercial/band_d/energy_source_contribution.png) |

| Monte Carlo | OAT Sensitivity | Tornado Chart |
|:---:|:---:|:---:|
| ![MC](results/commercial/band_d/monte_carlo_distributions.png) | ![OAT](results/commercial/band_d/oat_sensitivity.png) | ![Tornado](results/commercial/band_d/tornado_chart.png) |

---

## Repository Structure

```
lcca-nigeria/
│
├── src/
│   ├── lcca.py            # Core LCCA engine — NPC, LCOE, LOLP for all 5 configs
│   ├── monte_carlo.py     # Monte Carlo uncertainty simulation (n=1,000)
│   ├── sensitivity.py     # OAT sensitivity + tornado chart analysis
│   ├── visualise.py       # Chart generation (NPC, LCOE, LOLP, energy source)
│   └── __init__.py
│
├── results/
│   ├── residential/
│   │   ├── band_a/        # NPC, LCOE, LOLP, energy source, Monte Carlo
│   │   ├── band_b/        # + Monte Carlo
│   │   ├── band_c/        # + OAT sensitivity + tornado chart
│   │   └── band_d/
│   ├── commercial/
│   │   ├── band_a/        # NPC, LCOE, LOLP, energy source, MC, OAT, tornado
│   │   ├── band_b/
│   │   ├── band_c/
│   │   └── band_d/
│   └── cross_band/        # Supplementary cross-band comparisons
│
├── notebooks/             # Jupyter analysis notebooks
├── data/                  # Input data (tariff schedules, load profiles)
├── docs/figures/
├── requirements.txt
├── README.md
└── LICENSE
```

---

## Getting Started

```bash
git clone https://github.com/YOUR_USERNAME/lcca-nigeria.git
cd lcca-nigeria
pip install -r requirements.txt
```

Run analysis for all bands:
```bash
cd src
python lcca.py           # Print NPC/LCOE/LOLP tables to console
python visualise.py      # Generate all charts
python monte_carlo.py    # Run Monte Carlo simulations
python sensitivity.py    # OAT and tornado charts
```

Run a single band interactively:
```python
from src.lcca import LCCAEngine, TARIFF_BANDS, CONSUMER_PROFILES

engine = LCCAEngine(
    band=TARIFF_BANDS["A"],
    consumer=CONSUMER_PROFILES["residential"]
)
engine.print_summary()
```

---

## Methodology

- **Analysis Period:** 25 years
- **Discount Rate:** 10% real (base case)
- **Diesel Price:** ₦1,300/litre (post-subsidy 2023 average)
- **Solar Capacity Factor:** 19% (Nigerian average, ~1,664 hrs/year)
- **Battery Chemistry:** LiFePO₄ (10-year replacement cycle, 80% DoD)
- **Monte Carlo:** n=1,000 iterations; triangular distributions for capex, log-normal for fuel price, normal for discount rate
- **Sensitivity:** ±20% parameter variation for tornado charts; full range sweep for OAT curves

---

## License

MIT — see [LICENSE](LICENSE)
