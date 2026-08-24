import sys
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from market_sim.agents import NoiseTrader

class TestAgents(unittest.TestCase):
    def test_noise_flow_decreases_with_spread(self):
        trader = NoiseTrader(base_trade_probability=0.8, spread_scale=2.0)
        narrow = trader.effective_trade_probability(99.5, 100.5)
        wide = trader.effective_trade_probability(98.0, 102.0)
        self.assertGreater(narrow, wide)

if __name__ == "__main__": unittest.main()
