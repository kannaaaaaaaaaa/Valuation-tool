# Valuation Workbench

Python notebook and reusable models for comparing enterprise valuation methods and exploring how assumptions affect implied value. This is a modeling demonstration using example inputs, not a live market-data product or investment recommendation.

## Methods

- Unlevered free cash flow projection and discounted cash flow (Gordon growth and exit multiple).
- Trading comparables and precedent transactions using median EV/EBITDA multiples.
- Seeded Monte Carlo simulations with bounded assumptions and a terminal-growth guard.
- Percentile summaries and illustrative rule-based classifications.

## Reproduce

From the repository root, using Python 3.11+:

```bash
python -m venv .venv
# Activate .venv using the command appropriate to your shell.
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
jupyter notebook
```

Open `notebooks/valuation_workbench.ipynb` and run cells in order from a clean kernel. The tests use synthetic inputs only and exercise deterministic arithmetic, repeatability and the simulated terminal-growth constraint. Dependencies are not yet pinned to an exact environment, and the notebook run is a separate verification step.

## Source map

- `src/valuation/models.py`: deterministic valuation formulas.
- `src/valuation/monte_carlo.py`: simulated assumptions, valuation distribution and classification rules.
- `data/`: example comparables and precedent transaction inputs. Verify provenance before using as market evidence.
- `tests/`: offline model smoke tests.

## Interpretation and limitations

Classification rules use fixed upside/downside-probability thresholds and spread-based confidence. These are illustrative model conventions, not calibrated investment signals. Outputs depend heavily on WACC, growth, forecast inputs and comparables; the simulation is not a guarantee of returns. Deterministic Gordon growth calls require WACC above terminal growth. Further input validation, data provenance, dependency locking and independent model reconciliation are needed before practical decision use.
