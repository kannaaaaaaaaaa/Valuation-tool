"""Core deterministic valuation models."""

from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np


def project_fcf(
    revenue_0: float,
    revenue_growth: Sequence[float],
    ebitda_margin: float,
    tax_rate: float,
    da_pct_revenue: float,
    capex_pct_revenue: float,
    nwc_pct_revenue: float,
) -> np.ndarray:
    """Project annual unlevered free cash flow from operating assumptions."""
    revenues = [revenue_0]
    for g in revenue_growth:
        revenues.append(revenues[-1] * (1.0 + g))

    revenues = np.array(revenues[1:])
    ebitda = revenues * ebitda_margin
    da = revenues * da_pct_revenue
    ebit = ebitda - da
    nopat = ebit * (1.0 - tax_rate)
    capex = revenues * capex_pct_revenue

    nwc = revenues * nwc_pct_revenue
    delta_nwc = np.diff(np.concatenate(([revenue_0 * nwc_pct_revenue], nwc)))

    fcf = nopat + da - capex - delta_nwc
    return fcf


def dcf_gordon(fcf: Iterable[float], wacc: float, terminal_growth: float) -> float:
    """Enterprise value via Gordon Growth terminal value."""
    fcf = np.array(list(fcf), dtype=float)
    years = np.arange(1, len(fcf) + 1)
    discount_factors = 1.0 / (1.0 + wacc) ** years
    pv_fcf = np.sum(fcf * discount_factors)

    tv = fcf[-1] * (1.0 + terminal_growth) / (wacc - terminal_growth)
    pv_tv = tv / (1.0 + wacc) ** len(fcf)
    return float(pv_fcf + pv_tv)


def dcf_exit_multiple(fcf: Iterable[float], terminal_ebitda: float, exit_multiple: float, wacc: float) -> float:
    """Enterprise value via exit multiple terminal value."""
    fcf = np.array(list(fcf), dtype=float)
    years = np.arange(1, len(fcf) + 1)
    discount_factors = 1.0 / (1.0 + wacc) ** years
    pv_fcf = np.sum(fcf * discount_factors)

    tv = terminal_ebitda * exit_multiple
    pv_tv = tv / (1.0 + wacc) ** len(fcf)
    return float(pv_fcf + pv_tv)


def trading_comps_ev(target_ebitda: float, peer_ev_ebitda: Sequence[float]) -> float:
    """Implied enterprise value from median peer EV/EBITDA."""
    median_multiple = float(np.median(np.array(peer_ev_ebitda, dtype=float)))
    return target_ebitda * median_multiple


def precedent_transactions_ev(target_ebitda: float, deal_ev_ebitda: Sequence[float]) -> float:
    """Implied enterprise value from median precedent transaction EV/EBITDA."""
    median_multiple = float(np.median(np.array(deal_ev_ebitda, dtype=float)))
    return target_ebitda * median_multiple
