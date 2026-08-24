# Bayesian Market Making under Adverse Selection

A research-style Python project exploring **electronic market making under asymmetric information**.

> **Research question:** How should a market maker update fair value, set bid/ask spreads, and manage inventory when order flow may contain private information?

The project combines an event-driven limit-order-book engine, Bayesian inference from signed order flow, inventory-aware quoting, Monte Carlo experiments, parameter search, and out-of-sample evaluation.

<p align="center">
  <img src="results/strategy_comparison.png" alt="Strategy comparison" width="760">
</p>

## At a glance

- **Event-driven limit order book** with price-time priority
- Limit orders, market orders, **cancellations and partial fills**
- **Bayesian posterior** over latent fair value
- **Order-flow inference** from buys, sells, and no-trade events
- **Inventory-aware reservation price**
- Spread adjustment for uncertainty and adverse selection
- Reproducible Monte Carlo experiments
- Parameter search + separate **out-of-sample validation**

## Main results

The repository ships with a reproducible quick-mode experiment set. These numbers are intended as a transparent sanity check of the model rather than evidence of real-world profitability.

| Strategy | Mean PnL | PnL Std. | Loss probability | Mean max \|inventory\| | Final belief error |
|---|---:|---:|---:|---:|---:|
| Naive | -234.0 | 216.0 | 86.7% | 38.62 | 7.12 |
| Signal only | 10.1 | 28.9 | 25.0% | 18.05 | 0.72 |
| Order-flow aware | 28.9 | 11.0 | 1.7% | 9.02 | 0.32 |
| Full | 29.2 | 10.8 | 1.7% | 7.63 | 0.33 |

### Key observations

1. **Order-flow inference materially improves estimation.**  
   The final fair-value error falls from **7.12** for the naive benchmark to **0.32** for the order-flow-aware strategy.

2. **Inventory aversion reduces position risk.**  
   Across the inventory sweep, mean maximum absolute inventory falls from **10.10** at zero inventory aversion to **7.47** at the strongest tested setting.

3. **Parameter selection transfers out of sample in the supplied experiment.**  
   Mean PnL changes from **26.9** for the baseline full strategy to **32.6** for the selected parameter set on a different seed set.

<p align="center">
  <img src="results/adverse_selection.png" alt="Adverse selection experiment" width="48%">
  <img src="results/inventory_risk.png" alt="Inventory risk experiment" width="48%">
</p>

## Model intuition

The market maker maintains a posterior distribution over the latent fair value \(V\).

A noisy signal is modeled as

\[
S_t = V + \epsilon_t,
\qquad \epsilon_t \sim \mathcal N(0,\sigma_s^2).
\]

An informed trader observes a noisy estimate of \(V\) and buys when the ask appears cheap or sells when the bid appears rich. Therefore, observing a customer buy changes the posterior via

\[
p(V\mid Buy) \propto P(Buy\mid V)p(V).
\]

The market maker then quotes around an inventory-adjusted reservation price

\[
r_t = \hat V_t - \gamma q_t,
\]

so a long inventory position shifts quotes downward and encourages inventory reduction.

For the full derivation and assumptions, see **[TECHNICAL_README.md](TECHNICAL_README.md)**.

## Repository structure

```text
bayesian-market-making/
├── README.md                    # recruiter-friendly overview
├── TECHNICAL_README.md          # model, equations, assumptions
├── src/market_sim/
│   ├── order_book.py            # price-time-priority matching engine
│   ├── exchange.py
│   ├── belief.py                # Bayesian posterior updates
│   ├── agents.py
│   ├── strategy.py              # quoting policy
│   ├── simulation.py
│   ├── metrics.py
│   └── optimize.py
├── experiments/
│   └── run_research.py
├── tests/
├── results/                     # tables, plots, research report
├── docs/                        # recruiter-facing HTML overview
├── LEARNING_GUIDE.md
└── INTERVIEW_CHECKLIST.md
```

## Run locally

Requires Python 3.11+.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python experiments/run_research.py
```

For the larger Monte Carlo run:

```bash
python experiments/run_research.py --full
```

On Windows, you can also use:

```text
run_tests.bat
run_research.bat
```

## Tests

The test suite covers:

- price priority
- FIFO time priority at equal price
- partial fills
- cancellations
- posterior movement after signals
- posterior movement after signed order flow
- inventory-driven quote shifts
- adverse-selection spread widening
- deterministic simulation under fixed seeds

## Recruiter / reader entry points

If you only have a minute:

1. Read this page.
2. Open **[results/research_report.md](results/research_report.md)**.
3. Inspect `src/market_sim/belief.py` and `src/market_sim/order_book.py`.
4. Open the local presentation at `docs/index.html`.

## Limitations

This is intentionally a transparent educational simulator, **not a production trading engine**:

- fair value is constant within each simulated session;
- trader behavior follows a stylized known generative model;
- the informed-trader probability is known by the market maker;
- only one strategic market maker is modeled;
- real latency, fees, hidden liquidity, venue rules, and queue uncertainty are omitted.

Those limitations are explicit so the model remains inspectable and the results can be explained.

## Possible next extensions

- infer the informed-trader probability online;
- introduce stochastic fair-value dynamics;
- add competing market makers and non-MM resting liquidity;
- implement an Avellaneda–Stoikov benchmark;
- calibrate event rates to public order-book data;
- reimplement the matching engine in OCaml or Rust and benchmark latency.

## CV summary

**Bayesian Market Making under Adverse Selection — Python**

- Developed an event-driven limit-order-book simulator with price-time priority, cancellations, and partial fills.
- Implemented Bayesian fair-value inference from noisy signals and signed order flow under informed and liquidity traders.
- Designed inventory- and uncertainty-aware quoting policies and evaluated strategy risk through Monte Carlo simulation, parameter search, and out-of-sample testing.

---

**Educational/research use only. The simulated results do not imply real-world trading profitability.**
