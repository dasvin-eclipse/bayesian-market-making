from __future__ import annotations

from dataclasses import dataclass
from .belief import GridBelief


@dataclass(frozen=True)
class StrategyConfig:
    name: str = "Full"
    use_signals: bool = True
    use_order_flow: bool = True
    base_half_spread: float = 0.40
    uncertainty_coeff: float = 0.08
    adverse_selection_coeff: float = 1.10
    inventory_aversion: float = 0.035
    quote_size: int = 2


class MarketMakerStrategy:
    def __init__(self, config: StrategyConfig):
        self.config = config

    def quote(self, belief: GridBelief, inventory: int, informed_probability: float) -> tuple[float, float]:
        cfg = self.config
        reservation = belief.mean - cfg.inventory_aversion * inventory
        half_spread = (
            cfg.base_half_spread
            + cfg.uncertainty_coeff * belief.std
            + cfg.adverse_selection_coeff * informed_probability
        )
        half_spread = max(half_spread, 0.01)
        return reservation - half_spread, reservation + half_spread
