"""Monte Carlo simulation and recommendation logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd

from .models import dcf_gordon, project_fcf


@dataclass
class SimulationInputs:
    revenue_0: float = 1000.0
    years: int = 5
    growth_mu: float = 0.08
    growth_sigma: float = 0.03
    ebitda_margin_mu: float = 0.24
    ebitda_margin_sigma: float = 0.03
    wacc_mu: float = 0.10
    wacc_sigma: float = 0.015
    terminal_growth_mu: float = 0.025
    terminal_growth_sigma: float = 0.005
    tax_rate: float = 0.25
    da_pct_revenue: float = 0.03
    capex_pct_revenue: float = 0.04
    nwc_pct_revenue: float = 0.02
    net_debt: float = 350.0
    shares_outstanding: float = 100.0



def _bounded_normal(rng: np.random.Generator, mu: float, sigma: float, low: float, high: float) -> float:
    val = rng.normal(mu, sigma)
    return float(np.clip(val, low, high))


def run_monte_carlo(n_sims: int = 10000, seed: int = 42, inputs: SimulationInputs | None = None) -> pd.DataFrame:
    """Run Monte Carlo DCF (Gordon method) and return per-sim valuation outputs."""
    cfg = inputs or SimulationInputs()
    rng = np.random.default_rng(seed)

    records = []
    for _ in range(n_sims):
        growth = _bounded_normal(rng, cfg.growth_mu, cfg.growth_sigma, -0.05, 0.30)
        ebitda_margin = _bounded_normal(rng, cfg.ebitda_margin_mu, cfg.ebitda_margin_sigma, 0.05, 0.60)
        wacc = _bounded_normal(rng, cfg.wacc_mu, cfg.wacc_sigma, 0.05, 0.20)
        terminal_growth = _bounded_normal(rng, cfg.terminal_growth_mu, cfg.terminal_growth_sigma, 0.00, 0.05)

        # Keep model mathematically valid for Gordon terminal value.
        if terminal_growth >= wacc - 0.002:
            terminal_growth = max(0.0, wacc - 0.002)

        growth_vector = [growth] * cfg.years
        fcf = project_fcf(
            revenue_0=cfg.revenue_0,
            revenue_growth=growth_vector,
            ebitda_margin=ebitda_margin,
            tax_rate=cfg.tax_rate,
            da_pct_revenue=cfg.da_pct_revenue,
            capex_pct_revenue=cfg.capex_pct_revenue,
            nwc_pct_revenue=cfg.nwc_pct_revenue,
        )

        ev = dcf_gordon(fcf=fcf, wacc=wacc, terminal_growth=terminal_growth)
        equity_value = ev - cfg.net_debt
        implied_price = equity_value / cfg.shares_outstanding

        records.append(
            {
                "growth": growth,
                "ebitda_margin": ebitda_margin,
                "wacc": wacc,
                "terminal_growth": terminal_growth,
                "enterprise_value": ev,
                "equity_value": equity_value,
                "implied_price": implied_price,
            }
        )

    return pd.DataFrame.from_records(records)


def summarize_simulation(df: pd.DataFrame) -> Dict[str, float]:
    """Return key valuation percentiles and spread stats."""
    px = df["implied_price"]
    summary = {
        "p10": float(np.percentile(px, 10)),
        "p25": float(np.percentile(px, 25)),
        "p50": float(np.percentile(px, 50)),
        "p75": float(np.percentile(px, 75)),
        "p90": float(np.percentile(px, 90)),
    }
    summary["iqr"] = summary["p75"] - summary["p25"]
    summary["iqr_over_p50"] = summary["iqr"] / summary["p50"] if summary["p50"] != 0 else np.nan
    return summary


def make_recommendation(df: pd.DataFrame, current_price: float) -> Dict[str, float | str]:
    """Rule-based recommendation from simulated upside/downside probabilities."""
    px = df["implied_price"]
    upside = (px / current_price) - 1.0

    p_up_15 = float(np.mean(upside >= 0.15))
    p_flat = float(np.mean((upside > -0.10) & (upside < 0.15)))
    p_down_10 = float(np.mean(upside <= -0.10))

    if p_up_15 >= 0.60:
        rating = "Buy"
    elif p_down_10 >= 0.60:
        rating = "Sell"
    elif p_flat >= 0.50:
        rating = "Hold"
    else:
        rating = "Hold (Low Conviction)"

    stats = summarize_simulation(df)
    ratio = stats["iqr_over_p50"]
    if ratio <= 0.30:
        confidence = "High"
    elif ratio <= 0.60:
        confidence = "Medium"
    else:
        confidence = "Low"

    return {
        "rating": rating,
        "confidence": confidence,
        "p_upside_15": p_up_15,
        "p_fair_band": p_flat,
        "p_downside_10": p_down_10,
        "median_implied_price": stats["p50"],
        "p10": stats["p10"],
        "p90": stats["p90"],
    }
