import sys
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from market_sim.exchange import Exchange
from market_sim.orders import Side

class TestLimitOrderBook(unittest.TestCase):
    def test_price_priority(self):
        ex = Exchange()
        ex.limit_order("A", Side.SELL, 101.0, 1)
        ex.limit_order("B", Side.SELL, 100.5, 1)
        _, trades = ex.market_order("T", Side.BUY, 1)
        self.assertEqual(trades[0].maker_agent_id, "B")
        self.assertAlmostEqual(trades[0].price, 100.5)

    def test_time_priority_same_price(self):
        ex = Exchange()
        a_id, _ = ex.limit_order("A", Side.SELL, 101.0, 1)
        b_id, _ = ex.limit_order("B", Side.SELL, 101.0, 1)
        _, trades = ex.market_order("T", Side.BUY, 1)
        self.assertEqual(trades[0].maker_order_id, a_id)
        self.assertIsNotNone(ex.book.get_order(b_id))

    def test_partial_fill(self):
        ex = Exchange()
        oid, _ = ex.limit_order("A", Side.SELL, 101.0, 3)
        _, trades = ex.market_order("T", Side.BUY, 2)
        self.assertEqual(sum(t.quantity for t in trades), 2)
        self.assertEqual(ex.book.get_order(oid).remaining, 1)

    def test_cancel(self):
        ex = Exchange()
        oid, _ = ex.limit_order("A", Side.BUY, 99.0, 2)
        self.assertTrue(ex.cancel(oid))
        self.assertIsNone(ex.book.best_bid)

if __name__ == "__main__": unittest.main()
