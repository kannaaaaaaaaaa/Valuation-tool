# Valuation Tool (Python Notebook)

This project provides a Python-based financial valuation workflow with:

- DCF using projected free cash flow with terminal value by Gordon Growth and Exit Multiple methods
- Trading comps valuation using median EV/EBITDA from peers
- Precedent transactions valuation using median deal multiples
- Monte Carlo simulation across key assumptions
- Transparent investment recommendation layer based on simulated outcomes

## Structure

- `notebooks/valuation_workbench.ipynb`: Main notebook entry point
- `src/valuation/models.py`: Core deterministic valuation models
- `src/valuation/monte_carlo.py`: Simulation and recommendation logic
- `data/peer_comps.csv`: Example peer multiples
- `data/precedent_deals.csv`: Example precedent transaction multiples

## Quick Start

1. Create a virtual environment and install dependencies.
2. Open `notebooks/valuation_workbench.ipynb` in Jupyter or VS Code.
3. Run cells top to bottom.

## Install

```bash
pip install -r requirements.txt
```

## Recommendation Rules

- `Buy`: probability of at least +15% upside is >= 60%
- `Hold`: probability of fair value band (-10% to +15%) is >= 50%
- `Sell`: probability of at least -10% downside is >= 60%
- Otherwise: `Hold (Low Conviction)`

Confidence is estimated from valuation spread (interquartile range relative to median).
