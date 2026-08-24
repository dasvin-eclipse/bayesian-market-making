# Learning guide: understand the project well enough to defend it

Do not memorize the code. Work through these stages until you can derive the logic yourself.

## Stage 1 — The exchange
Read in this order:

1. `orders.py`
2. `order_book.py`
3. `exchange.py`

You should be able to answer:

- Why is the best bid the **maximum** bid price?
- Why is the best ask the **minimum** ask price?
- What does price-time priority mean?
- What happens when a market buy of size 3 meets ask orders of sizes 1 and 5?
- Why does a market order normally not rest in the book?

Exercise: manually predict the trades from a three-level order book, then reproduce them with `Exchange`.

## Stage 2 — Bayesian fair value
Read `belief.py`.

Start from Bayes' rule:

\[
p(V\mid D)\propto p(D\mid V)p(V).
\]

The code keeps a grid of possible values of \(V\), for example 60.0, 60.2, ..., 140.0. Each grid point has a posterior weight.

For a noisy signal \(S\):

\[
p(V\mid S)\propto p(S\mid V)p(V).
\]

You should understand why a signal of 110 shifts a prior centered at 100 upward but not necessarily all the way to 110.

## Stage 3 — Order flow as information
This is the most important part.

An informed trader buys when its noisy private estimate is above the ask. Therefore a buy is more likely when the latent value is high.

For each candidate value \(v\), the model computes

\[
P(Buy\mid V=v).
\]

Then:

\[
p(V=v\mid Buy)\propto P(Buy\mid V=v)p(V=v).
\]

You should be able to explain in words why a customer buy pushes the market maker's posterior upward.

Exercise: run the `test_buy_moves_mean_up` case manually and print the posterior mean before/after.

## Stage 4 — Why noise flow depends on spread
A naive simulator that lets random traders cross any spread creates an arbitrage-like flaw: a market maker can quote infinitely wide and still receive the same random flow.

This project therefore models the noise/liquidity-trader arrival probability as

\[
p_N(s)=p_{N,0}e^{-s/k},
\]

where \(s=ask-bid\).

This creates a real trade-off:

- wider spread -> more revenue per fill;
- wider spread -> fewer uninformed fills;
- wider spread -> protection against informed traders.

This modeling correction is itself a useful discussion point in an interview.

## Stage 5 — Inventory
Read `strategy.py`.

The reservation price is

\[
r_t=\hat V_t-\gamma q_t.
\]

If inventory is positive, both bid and ask move down. That makes buying less attractive and selling to customers more attractive, helping reduce the long position.

Be able to explain why this is a **skew**, not merely a wider spread.

## Stage 6 — Experiments
Read `experiments/run_research.py`.

Understand each experiment:

- strategy comparison;
- adverse-selection sweep;
- inventory-aversion sweep;
- empirical spread frontier;
- train-set parameter search;
- out-of-sample validation.

The most important scientific habit is separating:

**a result caused mechanically by the model definition**

from

**a result discovered by simulation.**

Example: the explicit adverse-selection coefficient mechanically widens the spread when `p_informed` rises. The spread-frontier experiment is stronger because it searches candidate spreads instead of forcing that relationship.

## Stage 7 — Be ready to criticize your own model
You should volunteer limitations rather than hide them:

- fair value is constant within a session;
- informed-trader probability is known;
- only one strategic market maker exists;
- agent behavior is stylized;
- latency, fees, queue uncertainty, and real venue rules are omitted.

A good answer is: *I deliberately kept the generative model simple enough that I could write down the likelihood and verify every Bayesian update. The next extension I would build is ...*

## Minimum standard before putting it on a CV

You should be able to:

1. explain every equation in the README;
2. explain the order-flow likelihood without looking at code;
3. modify one strategy parameter and predict the qualitative result;
4. implement one small extension yourself;
5. explain one weakness you discovered and how you fixed it;
6. discuss why simulated profitability is not evidence of real-market profitability.
