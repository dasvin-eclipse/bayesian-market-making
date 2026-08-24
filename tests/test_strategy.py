import sys
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from market_sim.belief import GridBelief
from market_sim.strategy import StrategyConfig, MarketMakerStrategy

class TestStrategy(unittest.TestCase):
    def test_positive_inventory_shifts_quotes_down(self):
        belief = GridBelief.gaussian_prior(100.0, 4.0, grid_size=201)
        strategy = MarketMakerStrategy(StrategyConfig(inventory_aversion=0.1))
        flat_bid, flat_ask = strategy.quote(belief, 0, 0.3)
        long_bid, long_ask = strategy.quote(belief, 10, 0.3)
        self.assertLess(long_bid, flat_bid)
        self.assertLess(long_ask, flat_ask)

    def test_more_informed_flow_widens_spread(self):
        belief = GridBelief.gaussian_prior(100.0, 4.0, grid_size=201)
        strategy = MarketMakerStrategy(StrategyConfig(adverse_selection_coeff=2.0))
        bid1, ask1 = strategy.quote(belief, 0, 0.1)
        bid2, ask2 = strategy.quote(belief, 0, 0.6)
        self.assertGreater(ask2 - bid2, ask1 - bid1)

if __name__ == "__main__": unittest.main()
