from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from .orders import Side


@dataclass(frozen=True)
class InformedTrader:
    observation_std: float = 1.5
    threshold: float = 0.0

    def choose_action(self, true_value: float, bid: float, ask: float, rng: np.random.Generator) -> Side | None:
        estimate = true_value + rng.normal(0.0, self.observation_std)
        if estimate > ask + self.threshold:
            return Side.BUY
        if estimate < bid - self.threshold:
            return Side.SELL
        return None


@dataclass(frozen=True)
class NoiseTrader:
    base_trade_probability: float = 0.78
    spread_scale: float = 2.0

    def effective_trade_probability(self, bid: float, ask: float) -> float:
        spread = max(ask - bid, 0.0)
        return float(self.base_trade_probability * np.exp(-spread / self.spread_scale))

    def choose_action(self, bid: float, ask: float, rng: np.random.Generator) -> Side | None:
        p_trade = self.effective_trade_probability(bid, ask)
        if rng.random() >= p_trade:
            return None
        return Side.BUY if rng.random() < 0.5 else Side.SELL
