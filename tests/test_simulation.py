import sys
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from market_sim.simulation import SimulationConfig, run_session
from market_sim.strategy import StrategyConfig

class TestSimulation(unittest.TestCase):
    def test_reproducible(self):
        sim = SimulationConfig(steps=50, grid_size=151)
        strategy = StrategyConfig()
        self.assertEqual(run_session(sim, strategy, 123), run_session(sim, strategy, 123))

    def test_runs_and_trades(self):
        sim = SimulationConfig(steps=80, grid_size=151, informed_probability=0.2, noise_trade_probability=1.0)
        result = run_session(sim, StrategyConfig(), 456)
        self.assertGreater(result.trades, 0)
        self.assertGreater(result.mean_spread, 0)

if __name__ == "__main__": unittest.main()
