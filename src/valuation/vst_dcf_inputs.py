"""
Vistra Corp (VST) - DCF Inputs & Assumptions
=============================================
Sources:
  - VST FY2024 10-K / Earnings Release (Feb 27, 2025): sec.gov, investor.vistracorp.com
  - VST FY2024 Annual Report: revenue, EBITDA, capex, net income, debt, shares
  - FRED / US Treasury: risk-free rate (10-yr UST ~4.3%, Feb 2025)
  - Yahoo Finance / Bloomberg: beta, peer data
  - Vistra 2025/2026 guidance from earnings call

All figures in USD millions unless noted.
"""

# ─────────────────────────────────────────────
# 1. HISTORICAL FINANCIALS  (FY2022 - FY2024)
# ─────────────────────────────────────────────
HISTORICAL = {
    "revenue":    {2022: 13_730, 2023: 14_779, 2024: 17_224},
    "ebitda":     {2022: 2_810,  2023: 4_140,  2024: 5_900},   # GAAP EBITDA
    "adj_ebitda": {2022: 2_810,  2023: 4_140,  2024: 5_656},   # Ongoing Ops Adj. EBITDA
    "ebit":       {2022: 1_200,  2023: 2_400,  2024: 4_079},   # Revenue × 23.7% op margin
    "da":         {2022: 1_610,  2023: 1_740,  2024: 1_821},   # EBITDA - EBIT (approx.)
    "capex":      {2022: 1_210,  2023: 1_694,  2024: 2_100},
    "net_income": {2022: 580,    2023: 1_492,  2024: 2_812},
    "fcf":        {2022: 1_050,  2023: 3_800,  2024: 2_500},   # Adj. FCFbG
}

# ─────────────────────────────────────────────
# 2. BALANCE SHEET SNAPSHOT  (Dec 31, 2024)
# ─────────────────────────────────────────────
BALANCE_SHEET = {
    "cash":             1_188,    # Cash & equivalents
    "long_term_debt":  16_300,    # Total LT debt
    "net_debt":        15_112,    # LT debt - cash
    "shares_out_mm":     338.9,   # Millions of shares outstanding
}

# ─────────────────────────────────────────────
# 3. MANAGEMENT GUIDANCE
# ─────────────────────────────────────────────
GUIDANCE = {
    2025: {"adj_ebitda_low": 5_500, "adj_ebitda_high": 6_100, "adj_ebitda_mid": 5_800,
           "fcf_low": 3_000, "fcf_high": 3_600},
    2026: {"adj_ebitda_target": 6_000},   # "more than $6B" per earnings call
}

# ─────────────────────────────────────────────
# 4. DCF SCENARIOS  (Base / Bull / Bear)
# ─────────────────────────────────────────────
# Revenue growth: driven by AI/data center power demand + nuclear PTC credits
# EBITDA margin: improving as nuclear + retail mix grows vs. legacy coal
# Capex: growth capex for solar/storage + maintenance; normalized post-2026

SCENARIOS = {
    "base": {
        "revenue_growth":    [0.10, 0.10, 0.08, 0.06, 0.05],  # FY25-FY29
        "ebitda_margin":     [0.337, 0.348, 0.355, 0.360, 0.365],
        "da_pct_revenue":    0.106,      # D&A as % of revenue (stable)
        "capex_pct_revenue": 0.122,      # Capex as % of revenue
        "tax_rate":          0.23,
        "nwc_change_pct":    0.01,       # NWC change as % of revenue
        "terminal_growth":   0.025,      # Gordon Growth terminal rate
        "exit_multiple":     10.0,       # EV/EBITDA exit multiple (peer median ex-TLN)
        "wacc":              0.085,      # See WACC derivation below
        "label": "Base — AI demand materializes in line with company guidance",
    },
    "bull": {
        "revenue_growth":    [0.15, 0.14, 0.12, 0.09, 0.07],
        "ebitda_margin":     [0.350, 0.368, 0.378, 0.385, 0.390],
        "da_pct_revenue":    0.106,
        "capex_pct_revenue": 0.118,
        "tax_rate":          0.21,       # Lower effective rate (more PTCs)
        "nwc_change_pct":    0.008,
        "terminal_growth":   0.030,
        "exit_multiple":     13.0,       # Premium for nuclear scarcity + long-term contracts
        "wacc":              0.080,      # Lower cost of capital; IG upgrade achieved
        "label": "Bull — Hyperscaler contracts + nuclear PTC expansion + ERCOT demand surge",
    },
    "bear": {
        "revenue_growth":    [0.04, 0.03, 0.03, 0.02, 0.02],
        "ebitda_margin":     [0.320, 0.318, 0.315, 0.312, 0.310],
        "da_pct_revenue":    0.106,
        "capex_pct_revenue": 0.130,      # Higher capex; regulatory requirements
        "tax_rate":          0.25,
        "nwc_change_pct":    0.015,
        "terminal_growth":   0.015,
        "exit_multiple":     7.5,        # Compression toward precedent deal multiples
        "wacc":              0.095,      # Higher cost of capital; debt burden + BB+ rating
        "label": "Bear — Soft power prices, ERCOT demand delays, PTC policy reversal",
    },
}

# ─────────────────────────────────────────────
# 5. WACC DERIVATION  (Base Case)
# ─────────────────────────────────────────────
WACC_INPUTS = {
    "risk_free_rate":     0.043,   # 10-yr UST yield, Feb 2025 (FRED)
    "equity_risk_premium": 0.055,  # Damodaran US ERP (Jan 2025)
    "beta":               1.45,    # VST levered beta (Yahoo Finance; merchant utility)
    "cost_of_debt":       0.060,   # ~6% blended; reflects BB+ rating + high leverage
    "tax_rate":           0.23,
    # Capital structure (approx. market value weights)
    "equity_weight":      0.55,
    "debt_weight":        0.45,
    # Derived: WACC = 0.55 × (4.3% + 1.45 × 5.5%) + 0.45 × 6.0% × (1 - 23%)
    #                = 0.55 × 12.275% + 0.45 × 4.62%
    #                = 6.75% + 2.08% = ~8.5%
    "wacc_derived":       0.085,
}

# ─────────────────────────────────────────────
# 6. MONTE CARLO PARAMETER DISTRIBUTIONS
# ─────────────────────────────────────────────
# Sample these around the BASE CASE assumptions.
# All ranges are (low, high) for uniform distributions,
# or (mean, std) for normal distributions.

MONTE_CARLO = {
    "n_simulations":     10_000,
    "revenue_growth_yr1": {"dist": "normal", "mean": 0.10,  "std": 0.04},
    "revenue_growth_yr2": {"dist": "normal", "mean": 0.10,  "std": 0.04},
    "revenue_growth_yr3": {"dist": "normal", "mean": 0.08,  "std": 0.035},
    "revenue_growth_yr4": {"dist": "normal", "mean": 0.06,  "std": 0.030},
    "revenue_growth_yr5": {"dist": "normal", "mean": 0.05,  "std": 0.025},
    "ebitda_margin":      {"dist": "normal", "mean": 0.348, "std": 0.025},
    "wacc":               {"dist": "normal", "mean": 0.085, "std": 0.010},
    "terminal_growth":    {"dist": "normal", "mean": 0.025, "std": 0.008},
    "exit_multiple":      {"dist": "uniform","low": 7.5,    "high": 14.0},
}

# ─────────────────────────────────────────────
# 7. CURRENT MARKET DATA  (Feb 2025)
# ─────────────────────────────────────────────
MARKET = {
    "current_price":       168.00,   # VST ~$168 at time of analysis (verify live)
    "consensus_target":    230.00,   # Analyst consensus price target (35%+ implied upside)
    "shares_out_mm":       338.9,
    "enterprise_value":    69_983,   # EV as of Feb 2025 (valueinvesting.io)
    "ttm_ev_ebitda":       4.53,     # VST TTM EV/EBITDA (depressed; forward looks better)
}
