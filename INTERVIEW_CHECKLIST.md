# Project interview checklist

Before describing this as your project, be able to answer these without notes.

## Market microstructure
- What is a bid? What is an ask?
- What is a spread?
- Limit order vs market order?
- Maker vs taker?
- Price priority vs time priority?
- What is adverse selection?
- Why can informed flow hurt a market maker?

## Probability
- State Bayes' rule.
- Why does a buy change the posterior fair value?
- Why is `NONE` also potentially informative?
- What changes if informed traders become noisier?
- What happens if `p_informed = 0`?

## Strategy
- Derive the sign of the inventory skew.
- Why should uncertainty widen spreads?
- Why can't you quote an arbitrarily wide spread in the revised model?
- What is the difference between spread capture and inventory risk?

## Engineering
- How does FIFO work in the order book?
- How are partial fills represented?
- How do cancellations work?
- Why are seeds important?
- What do common random numbers do in strategy comparison?

## Research integrity
- Which results are mechanically imposed by the model?
- Which results are empirical simulation outputs?
- Why is the model not evidence of a profitable trading strategy?
- What assumptions are least realistic?
- What would you implement next?
