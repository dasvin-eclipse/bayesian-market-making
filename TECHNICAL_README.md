# Bayesian Market Making under Adverse Selection

A research-style Python project studying how an electronic market maker should quote when counterparties may be informed.

> **Research question:** How should a market maker adjust beliefs, spreads, and inventory when order flow may contain private information?

The project combines an event-driven limit-order-book engine, Bayesian inference from signed order flow, inventory-aware quoting, Monte Carlo experiments, and parameter optimization.

## Core ideas

### 1. Latent fair value
A session has an unobserved fundamental value

\[
V \sim \mathcal N(\mu_0,\sigma_0^2).
\]

The market maker starts with a discretized Gaussian prior over possible values of \(V\).

### 2. Noisy signals
With some probability it observes

\[
S_t = V + \epsilon_t,\qquad \epsilon_t\sim\mathcal N(0,\sigma_s^2),
\]

and updates by Bayes' rule.

### 3. Informed order flow
An informed trader sees

\[
X_t = V + \eta_t,\qquad \eta_t\sim\mathcal N(0,\sigma_I^2)
\]

and buys if its estimate is sufficiently above the ask, sells if sufficiently below the bid, and otherwise does nothing.

Noise/liquidity traders are directionally random, but their probability of crossing the market falls exponentially with the quoted spread:

\[
p_N(s)=p_{N,0}e^{-s/k}.
\]

This prevents the unrealistic loophole in which a market maker could quote arbitrarily wide spreads and still receive the same uninformed flow. Therefore, for a customer buy,

\[
P(Buy\mid V)=p_I P(X_t>ask+c\mid V)+(1-p_I)\frac{p_N}{2}.
\]

The market maker treats the observed trade sign as evidence:

\[
p(V\mid Buy)\propto P(Buy\mid V)p(V).
\]

A buy therefore tends to move the posterior fair value upward, while a sell moves it downward.

### 4. Inventory-aware quoting
The posterior mean is the current fair-value estimate \(\hat V_t\). The reservation price is

\[
r_t=\hat V_t-\gamma q_t,
\]

where positive \(q_t\) means the market maker is long. A long position therefore shifts both quotes downward to encourage inventory reduction.

The half-spread is

\[
h_t=h_0+\alpha\sigma_t+\beta p_I,
\]

so uncertainty and a higher probability of informed trading both widen the market.

## Exchange engine

The included limit order book supports:

- limit orders
- market orders
- cancellations
- partial fills
- multiple price levels
- **price-time priority**

The simulation cancels and replaces the market maker's quotes each event, while informed/noise customers send market orders.

## Compared strategies

1. **Naive** — fixed belief, fixed spread, no inventory skew.
2. **Signal only** — learns from noisy exogenous signals.
3. **Order-flow aware** — additionally performs Bayesian inference from buys/sells/no-trades.
4. **Full** — order-flow inference + uncertainty/adverse-selection spread + inventory-aware reservation price.

## Repository layout

```text
bayesian_market_making_v1/
├── src/market_sim/
│   ├── orders.py
│   ├── order_book.py
│   ├── exchange.py
│   ├── belief.py
│   ├── agents.py
│   ├── strategy.py
│   ├── simulation.py
│   ├── metrics.py
│   └── optimize.py
├── experiments/
│   └── run_research.py
├── tests/
├── results/
├── pyproject.toml
└── README.md
```

## Run

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python experiments/run_research.py          # quick/reproducible check
python experiments/run_research.py --full   # larger Monte Carlo study
```

The research script produces CSV tables, plots, a parameter search, an out-of-sample comparison, and `results/research_report.md`. The repository ships with outputs from **quick mode** as a reproducibility/sanity check; rerun with `--full` before treating Monte Carlo numbers as presentation-quality estimates.

## Reproducibility

Every Monte Carlo experiment uses explicit seeds. Strategy comparisons and the parameter grid use common random numbers where useful so differences are less contaminated by different random draws.

## What the parameter optimizer does

It searches combinations of:

- baseline half-spread
- inventory aversion
- adverse-selection coefficient

using an objective of the form

\[
J=E[PnL]-\lambda\,\mathrm{Std}(PnL)-\eta E[\max_t |q_t|].
\]

The selected parameters are then evaluated on a different Monte Carlo seed set rather than reported only in-sample.

## Tests

Tests verify that:

- better prices execute first;
- equal-price orders respect FIFO time priority;
- partial fills preserve residual quantity;
- cancellation removes resting liquidity;
- a positive signal raises the Bayesian posterior mean;
- a buy moves the order-flow posterior upward;
- a sell moves it downward;
- positive inventory lowers both quotes;
- more assumed informed trading widens spreads;
- complete simulations are reproducible.

## Limitations

This is intentionally a transparent research simulator rather than a production trading engine:

- fair value is constant within a session;
- behavior follows a known stylized generative model;
- informed-trader probability is known by the market maker;
- there is only one strategic market maker;
- latency, fees, venue-specific rules, hidden liquidity, and real queue uncertainty are omitted.

These limitations are useful discussion points rather than things to hide.

## Strong next extensions

- infer the informed-trader probability online;
- introduce stochastic fair-value dynamics;
- add competing market makers;
- add non-MM resting liquidity and queue-position risk;
- implement an Avellaneda–Stoikov benchmark;
- calibrate event rates to public order-book data;
- reimplement the matching engine in OCaml or Rust and benchmark it.

## Possible CV wording — only after you understand the project

**Bayesian Market Making under Adverse Selection — Python**

- Developed an event-driven limit-order-book simulator with price-time priority, cancellations, and partial fills.
- Implemented Bayesian fair-value inference from noisy signals and signed order flow under a mixture of informed and noise traders.
- Designed inventory- and uncertainty-aware quoting policies and evaluated PnL/risk across reproducible Monte Carlo experiments.
- Performed parameter selection on simulated training sessions and out-of-sample strategy evaluation.

## Important

This project is educational. It does **not** claim that a simulated strategy is profitable in real markets.
