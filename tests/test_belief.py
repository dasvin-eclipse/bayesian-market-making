import sys
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from market_sim.belief import GridBelief

class TestBelief(unittest.TestCase):
    def test_signal_moves_mean_toward_signal(self):
        b = GridBelief.gaussian_prior(100.0, 8.0, grid_size=301)
        b.update_signal(110.0, 4.0)
        self.assertGreater(b.mean, 100.0)
        self.assertLess(b.mean, 110.0)

    def test_signal_reduces_uncertainty(self):
        b = GridBelief.gaussian_prior(100.0, 8.0, grid_size=301)
        prior_std = b.std
        b.update_signal(103.0, 5.0)
        self.assertLess(b.std, prior_std)

    def test_buy_moves_mean_up(self):
        b = GridBelief.gaussian_prior(100.0, 8.0, grid_size=301)
        prior = b.mean
        b.update_order_flow("BUY", 99.0, 101.0, 0.5, 1.5, 0.8, 2.0)
        self.assertGreater(b.mean, prior)

    def test_sell_moves_mean_down(self):
        b = GridBelief.gaussian_prior(100.0, 8.0, grid_size=301)
        prior = b.mean
        b.update_order_flow("SELL", 99.0, 101.0, 0.5, 1.5, 0.8, 2.0)
        self.assertLess(b.mean, prior)

if __name__ == "__main__": unittest.main()
