
# Recruiter README

## What this project is
This project simulates an electronic market maker operating in a limit-order-book environment under adverse selection.

## What was built
- An event-driven **limit order book**
- **Price-time priority**, cancellations, and partial fills
- A **Bayesian belief model** over latent fair value
- **Order-flow inference** from buys and sells
- **Inventory-aware quoting**
- Monte Carlo experiments and out-of-sample evaluation

## Main comparison
| Strategy | Mean PnL | PnL Std | Loss Probability | Belief Error |
|---|---:|---:|---:|---:|
| Naive | -234.0 | 216.0 | 86.7% | 7.12 |
| Signal only | 10.1 | 28.9 | 25.0% | 0.72 |
| Order-flow aware | 28.9 | 11.0 | 1.7% | 0.32 |
| Full | 29.2 | 10.8 | 1.7% | 0.33 |

## Recommended CV bullets
**Bayesian Market Making under Adverse Selection — Python**
- Developed an event-driven limit-order-book simulator with price-time priority, cancellations, and partial fills.
- Implemented Bayesian fair-value inference from noisy signals and signed order flow under informed and liquidity traders.
- Designed inventory- and uncertainty-aware quoting policies and evaluated strategy risk through Monte Carlo simulation, parameter search, and out-of-sample testing.
