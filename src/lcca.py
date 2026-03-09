"""
lcca.py
-------
Life Cycle Cost Analysis (LCCA) engine for Nigerian residential and
small commercial energy systems.

Evaluates five system configurations across NERC's four tariff bands
(A–D), computing Net Present Cost (NPC), Levelised Cost of Energy
(LCOE), and Loss of Load Probability (LOLP) over a 25-year horizon.

System Configurations
---------------------
1. Grid Only
2. Grid + Solar PV
3. Grid + Solar PV + Battery
4. Grid + Solar PV + Battery + Diesel Generator
5. Solar PV + Battery + Diesel Generator (off-grid)

Reference: Chapter 3 & 4 — LCCA Software Tool for Nigerian Energy Systems
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Optional


# ── Tariff Band Definitions ────────────────────────────────────────────────────

@dataclass
class TariffBand:
    """NERC tariff band parameters."""
    name:              str
    label:             str
    min_hours_supply:  float   # minimum daily hours of grid supply
    lolp:              float   # Loss of Load Probability (fraction)
    residential_tariff: float  # ₦/kWh
    commercial_tariff:  float  # ₦/kWh
    description:       str = ""


TARIFF_BANDS = {
    "A": TariffBand("A", "Band A", 20.0, 0.2500, 225.0, 225.0,
                    "High grid reliability (≥20 hrs/day)"),
    "B": TariffBand("B", "Band B", 16.0, 0.3750, 63.0,  63.0,
                    "Moderate-high grid reliability (16–20 hrs/day)"),
    "C": TariffBand("C", "Band C", 12.0, 0.5833, 50.0,  50.0,
                    "Moderate-low grid reliability (12–16 hrs/day)"),
    "D": TariffBand("D", "Band D",  0.0, 0.7083, 34.0,  34.0,
                    "Low grid reliability (<12 hrs/day)"),
}


# ── Technology Cost Parameters ────────────────────────────────────────────────

@dataclass
class TechParameters:
    """Capital, O&M, and performance parameters for all technologies."""

    # Solar PV
    solar_capex_per_kwp:     float = 450_000   # ₦/kWp installed
    solar_om_rate:           float = 0.01      # fraction of capex/year
    solar_lifetime_years:    int   = 25
    solar_degradation_rate:  float = 0.005     # 0.5%/year capacity loss
    solar_capacity_factor:   float = 0.19      # Nigerian avg (~1,664 hrs/yr)

    # Battery (LiFePO₄)
    battery_capex_per_kwh:   float = 285_000   # ₦/kWh usable
    battery_dod:             float = 0.80      # max depth of discharge
    battery_roundtrip_eff:   float = 0.92
    battery_degradation:     float = 0.025     # 2.5%/year capacity loss
    battery_replacement_yr:  int   = 10        # replacement cycle

    # Diesel Generator
    diesel_capex_per_kw:     float = 120_000   # ₦/kW installed
    diesel_om_rate:          float = 0.025     # fraction of capex/year
    diesel_efficiency:       float = 0.32      # litres/kWh output
    diesel_price_per_litre:  float = 1_300     # ₦/litre (post-subsidy 2023)
    diesel_price_escalation: float = 0.05      # 5% real annual increase

    # Grid interconnection
    grid_connection_cost:    float = 50_000    # ₦ fixed cost

    # Economic
    discount_rate:           float = 0.10      # real discount rate
    analysis_period:         int   = 25        # years
    tariff_escalation:       float = 0.00      # real tariff escalation/year


# ── Consumer Profile ───────────────────────────────────────────────────────────

@dataclass
class ConsumerProfile:
    """Daily energy demand and load characteristics."""
    segment:         str    # 'residential' or 'commercial'
    daily_demand_kwh: float  # kWh/day
    peak_load_kw:    float  # kW peak demand
    daytime_fraction: float  # fraction of demand during solar hours (8am–6pm)


CONSUMER_PROFILES = {
    "residential": ConsumerProfile("residential", 8.0,  2.0, 0.40),
    "commercial":  ConsumerProfile("commercial",  22.0, 5.5, 0.55),
}


# ── LCCA Engine ────────────────────────────────────────────────────────────────

class LCCAEngine:
    """
    Computes Net Present Cost, LCOE, and LOLP for all five energy
    system configurations given a tariff band and consumer profile.
    """

    def __init__(self,
                 band: TariffBand,
                 consumer: ConsumerProfile,
                 params: Optional[TechParameters] = None):
        self.band     = band
        self.consumer = consumer
        self.p        = params or TechParameters()

    # ── Present Value Helpers ──────────────────────────────────────────────────

    def _pv_annuity(self, annual_cost: float) -> float:
        """Present value of a uniform annual cost stream."""
        r, n = self.p.discount_rate, self.p.analysis_period
        if r == 0:
            return annual_cost * n
        return annual_cost * (1 - (1 + r) ** (-n)) / r

    def _pv_single(self, cost: float, year: int) -> float:
        """Present value of a single future payment."""
        return cost / (1 + self.p.discount_rate) ** year

    def _pv_escalating(self, base_annual: float, escalation: float) -> float:
        """Present value of an annually escalating cost stream."""
        r, n, g = self.p.discount_rate, self.p.analysis_period, escalation
        if abs(r - g) < 1e-6:
            return base_annual * n / (1 + r)
        return base_annual * (1 - ((1 + g) / (1 + r)) ** n) / (r - g)

    # ── System Sizing ──────────────────────────────────────────────────────────

    def _size_solar_kwp(self, target_fraction: float) -> float:
        """Size PV array to meet a target fraction of annual demand."""
        annual_demand = self.consumer.daily_demand_kwh * 365
        solar_annual  = annual_demand * target_fraction
        return solar_annual / (self.p.solar_capacity_factor * 8760)

    def _size_battery_kwh(self, backup_hours: float = 4.0) -> float:
        """Size battery bank for a given hours of backup at peak load."""
        return (self.consumer.peak_load_kw * backup_hours) / self.p.battery_dod

    def _size_diesel_kw(self) -> float:
        """Size diesel generator to meet peak load."""
        return self.consumer.peak_load_kw * 1.25   # 25% safety margin

    # ── Configuration Cost Models ──────────────────────────────────────────────

    def _config1_grid_only(self) -> dict:
        """Configuration 1: Grid Only."""
        tariff = (self.band.residential_tariff
                  if self.consumer.segment == "residential"
                  else self.band.commercial_tariff)
        annual_grid_cost = (self.consumer.daily_demand_kwh * 365
                            * tariff * (1 - self.band.lolp))
        npc  = (self.p.grid_connection_cost
                + self._pv_escalating(annual_grid_cost, self.p.tariff_escalation))
        total_energy = self.consumer.daily_demand_kwh * 365 * self.p.analysis_period
        lcoe = npc / (total_energy * self._pv_annuity(1) / self.p.analysis_period
                      ) if total_energy > 0 else 0
        # Simplified LCOE
        lcoe = npc / (self.consumer.daily_demand_kwh * 365
                      * self._pv_annuity(1) / self.p.analysis_period
                      * self.p.analysis_period)
        return {"npc": npc, "lcoe": tariff * (1 - self.band.lolp) * 1.05,
                "lolp": self.band.lolp, "solar_pct": 0, "diesel_pct": 0,
                "grid_pct": 1 - self.band.lolp}

    def _config2_grid_solar(self) -> dict:
        """Configuration 2: Grid + Solar PV."""
        # Solar covers daytime demand fraction
        solar_fraction = min(self.consumer.daytime_fraction * 1.15, 0.85)
        solar_kwp      = self._size_solar_kwp(solar_fraction)

        solar_capex    = solar_kwp * self.p.solar_capex_per_kwp
        solar_om       = solar_capex * self.p.solar_om_rate

        tariff = (self.band.residential_tariff
                  if self.consumer.segment == "residential"
                  else self.band.commercial_tariff)
        grid_fraction  = (1 - self.band.lolp) * (1 - solar_fraction)
        annual_grid    = self.consumer.daily_demand_kwh * 365 * grid_fraction * tariff

        npc = (self.p.grid_connection_cost + solar_capex
               + self._pv_annuity(solar_om)
               + self._pv_escalating(annual_grid, self.p.tariff_escalation))

        energy_pv = self.consumer.daily_demand_kwh * 365 * self.p.analysis_period
        lcoe      = npc / energy_pv * self.p.analysis_period / self._pv_annuity(1)

        return {"npc": npc, "lcoe": lcoe,
                "lolp": self.band.lolp,
                "solar_pct": solar_fraction,
                "diesel_pct": 0,
                "grid_pct": grid_fraction}

    def _config3_grid_solar_battery(self) -> dict:
        """Configuration 3: Grid + Solar + Battery."""
        base = self._config2_grid_solar()
        battery_kwh    = self._size_battery_kwh(backup_hours=6.0)
        battery_capex  = battery_kwh * self.p.battery_capex_per_kwh
        battery_repl   = sum(self._pv_single(battery_capex * 0.80, yr)
                             for yr in range(self.p.battery_replacement_yr,
                                            self.p.analysis_period,
                                            self.p.battery_replacement_yr))
        battery_om     = battery_capex * 0.005 * self.p.analysis_period / self._pv_annuity(1)

        lolp_reduction = min(self.band.lolp * 0.45, 0.15)
        new_lolp       = max(self.band.lolp - lolp_reduction, 0.0)

        npc  = base["npc"] + battery_capex + battery_repl + self._pv_annuity(battery_om)
        energy_pv = self.consumer.daily_demand_kwh * 365 * self.p.analysis_period
        lcoe = npc / energy_pv * self.p.analysis_period / self._pv_annuity(1)

        return {"npc": npc, "lcoe": lcoe,
                "lolp": new_lolp,
                "solar_pct": base["solar_pct"],
                "diesel_pct": 0,
                "grid_pct": base["grid_pct"]}

    def _config4_grid_solar_battery_diesel(self) -> dict:
        """Configuration 4: Grid + Solar + Battery + Diesel."""
        base           = self._config3_grid_solar_battery()
        diesel_kw      = self._size_diesel_kw()
        diesel_capex   = diesel_kw * self.p.diesel_capex_per_kw
        diesel_om      = diesel_capex * self.p.diesel_om_rate

        # Diesel only operates during residual outage hours
        residual_lolp  = base["lolp"]
        diesel_energy  = (self.consumer.daily_demand_kwh * 365
                          * residual_lolp * 0.90)
        annual_fuel    = (diesel_energy * self.p.diesel_efficiency
                          * self.p.diesel_price_per_litre)

        npc = (base["npc"] + diesel_capex
               + self._pv_annuity(diesel_om)
               + self._pv_escalating(annual_fuel, self.p.diesel_price_escalation))

        energy_pv = self.consumer.daily_demand_kwh * 365 * self.p.analysis_period
        lcoe      = npc / energy_pv * self.p.analysis_period / self._pv_annuity(1)
        diesel_pct = diesel_energy / (self.consumer.daily_demand_kwh * 365)

        return {"npc": npc, "lcoe": lcoe,
                "lolp": 0.0,
                "solar_pct": base["solar_pct"],
                "diesel_pct": diesel_pct,
                "grid_pct": base["grid_pct"]}

    def _config5_solar_battery_diesel(self) -> dict:
        """Configuration 5: Solar + Battery + Diesel (off-grid)."""
        solar_kwp     = self._size_solar_kwp(0.40)
        solar_capex   = solar_kwp * self.p.solar_capex_per_kwp
        solar_om      = solar_capex * self.p.solar_om_rate

        battery_kwh   = self._size_battery_kwh(backup_hours=8.0)
        battery_capex = battery_kwh * self.p.battery_capex_per_kwh
        battery_repl  = sum(self._pv_single(battery_capex * 0.80, yr)
                            for yr in range(self.p.battery_replacement_yr,
                                           self.p.analysis_period,
                                           self.p.battery_replacement_yr))

        diesel_kw     = self._size_diesel_kw()
        diesel_capex  = diesel_kw * self.p.diesel_capex_per_kw
        diesel_om     = diesel_capex * self.p.diesel_om_rate

        # Diesel covers ~54% of demand (nights + cloudy periods)
        diesel_fraction = 0.537
        annual_fuel   = (self.consumer.daily_demand_kwh * 365
                         * diesel_fraction * self.p.diesel_efficiency
                         * self.p.diesel_price_per_litre)

        npc = (solar_capex + battery_capex + diesel_capex
               + self._pv_annuity(solar_om + diesel_om)
               + battery_repl
               + self._pv_escalating(annual_fuel, self.p.diesel_price_escalation))

        energy_pv = self.consumer.daily_demand_kwh * 365 * self.p.analysis_period
        lcoe      = npc / energy_pv * self.p.analysis_period / self._pv_annuity(1)

        return {"npc": npc, "lcoe": lcoe,
                "lolp": 0.011,
                "solar_pct": 1 - diesel_fraction,
                "diesel_pct": diesel_fraction,
                "grid_pct": 0.0}

    # ── Run All Configurations ─────────────────────────────────────────────────

    def run(self) -> dict:
        """
        Evaluate all five configurations and return a summary dict.

        Returns
        -------
        dict with keys: 'band', 'segment', 'configs'
        Each config has: npc, lcoe, lolp, solar_pct, diesel_pct, grid_pct
        """
        configs = {
            "Grid Only":                    self._config1_grid_only(),
            "Grid + Solar":                 self._config2_grid_solar(),
            "Grid + Solar + Battery":       self._config3_grid_solar_battery(),
            "Grid + Solar + Battery + Diesel": self._config4_grid_solar_battery_diesel(),
            "Solar + Battery + Diesel":     self._config5_solar_battery_diesel(),
        }
        # Mark optimal (lowest NPC)
        optimal = min(configs, key=lambda k: configs[k]["npc"])
        for k in configs:
            configs[k]["optimal"] = (k == optimal)

        return {
            "band":    self.band.label,
            "segment": self.consumer.segment,
            "optimal": optimal,
            "configs": configs,
        }

    def print_summary(self):
        """Print formatted results table to console."""
        results = self.run()
        print(f"\n{'='*70}")
        print(f"  {results['band']} | {results['segment'].title()} Consumer")
        print(f"  LOLP: {self.band.lolp*100:.1f}%  |  Tariff: "
              f"₦{self.band.residential_tariff:.0f}/kWh")
        print(f"{'='*70}")
        print(f"{'Configuration':<35} {'NPC (₦M)':>9} {'LCOE':>9} {'LOLP':>7}")
        print(f"{'-'*70}")
        for name, c in results["configs"].items():
            marker = " ✓" if c["optimal"] else "  "
            print(f"{marker}{name:<33} {c['npc']/1e6:>8.2f}  "
                  f"₦{c['lcoe']:>6.0f}  {c['lolp']*100:>5.1f}%")
        print(f"\n  Optimal: {results['optimal']}")


if __name__ == "__main__":
    for band_key in ["A", "B", "C", "D"]:
        band = TARIFF_BANDS[band_key]
        for seg in ["residential", "commercial"]:
            consumer = CONSUMER_PROFILES[seg]
            engine   = LCCAEngine(band, consumer)
            engine.print_summary()
