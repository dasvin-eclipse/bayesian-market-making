from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .agents import InformedTrader, NoiseTrader
from .belief import GridBelief
from .exchange import Exchange
from .orders import Side, Trade
from .strategy import MarketMakerStrategy, StrategyConfig

MM_ID = "market_maker"


@dataclass(frozen=True)
class SimulationConfig:
    prior_mean: float = 100.0
    prior_std: float = 8.0
    grid_size: int = 301
    tick_size: float = 0.01
    steps: int = 220
    informed_probability: float = 0.30
    informed_observation_std: float = 1.40
    informed_threshold: float = 0.05
    noise_trade_probability: float = 0.78
    noise_spread_scale: float = 2.0
    signal_probability: float = 0.18
    signal_std: float = 5.0
    max_customer_quantity: int = 1
    liquidation_penalty: float = 0.03


@dataclass(frozen=True)
class SimulationResult:
    pnl: float
    penalized_pnl: float
    ending_inventory: int
    max_abs_inventory: int
    trades: int
    informed_trades: int
    noise_trades: int
    mean_spread: float
    final_belief_error: float
    true_value: float


def _apply_mm_fills(trades: list[Trade], inventory: int, cash: float) -> tuple[int, float]:
    for trade in trades:
        if trade.maker_agent_id != MM_ID:
            continue
        qty = trade.quantity
        notional = trade.price * qty
        if trade.maker_side is Side.SELL:
            inventory -= qty
            cash += notional
        else:
            inventory += qty
            cash -= notional
    return inventory, cash


def run_session(simulation: SimulationConfig, strategy_config: StrategyConfig, seed: int) -> SimulationResult:
    rng = np.random.default_rng(seed)
    true_value = float(rng.normal(simulation.prior_mean, simulation.prior_std))
    belief = GridBelief.gaussian_prior(
        simulation.prior_mean, simulation.prior_std, grid_size=simulation.grid_size
    )
    exchange = Exchange(tick_size=simulation.tick_size)
    strategy = MarketMakerStrategy(strategy_config)
    informed = InformedTrader(simulation.informed_observation_std, simulation.informed_threshold)
    noise = NoiseTrader(simulation.noise_trade_probability, simulation.noise_spread_scale)

    inventory = 0
    cash = 0.0
    max_abs_inventory = 0
    active_quote_ids: list[int] = []
    spreads: list[float] = []
    trades_count = informed_trades = noise_trades = 0

    for t in range(simulation.steps):
        for oid in active_quote_ids:
            exchange.cancel(oid)
        active_quote_ids.clear()

        bid, ask = strategy.quote(belief, inventory, simulation.informed_probability)
        if bid >= ask:
            raise RuntimeError("invalid crossed market-maker quote")

        bid_id, bid_fills = exchange.limit_order(MM_ID, Side.BUY, bid, strategy_config.quote_size)
        ask_id, ask_fills = exchange.limit_order(MM_ID, Side.SELL, ask, strategy_config.quote_size)
        inventory, cash = _apply_mm_fills(bid_fills + ask_fills, inventory, cash)

        if exchange.book.get_order(bid_id) is not None:
            active_quote_ids.append(bid_id)
        if exchange.book.get_order(ask_id) is not None:
            active_quote_ids.append(ask_id)

        best_bid, best_ask = exchange.book.best_bid, exchange.book.best_ask
        if best_bid is None or best_ask is None:
            raise RuntimeError("market maker failed to establish two-sided market")
        spreads.append(best_ask - best_bid)

        is_informed = rng.random() < simulation.informed_probability
        action = (
            informed.choose_action(true_value, best_bid, best_ask, rng)
            if is_informed
            else noise.choose_action(best_bid, best_ask, rng)
        )
        action_label = "NONE"

        if action in (Side.BUY, Side.SELL):
            _, fills = exchange.market_order(
                agent_id=f"customer_{t}",
                side=action,
                quantity=simulation.max_customer_quantity,
            )
            inventory, cash = _apply_mm_fills(fills, inventory, cash)
            if fills:
                qty = sum(tr.quantity for tr in fills)
                trades_count += qty
                informed_trades += int(is_informed) * qty
                noise_trades += int(not is_informed) * qty
                action_label = action.value

        if strategy_config.use_order_flow:
            belief.update_order_flow(
                action=action_label,
                bid=best_bid,
                ask=best_ask,
                informed_probability=simulation.informed_probability,
                informed_observation_std=simulation.informed_observation_std,
                noise_trade_probability=simulation.noise_trade_probability,
                noise_spread_scale=simulation.noise_spread_scale,
                threshold=simulation.informed_threshold,
            )

        if strategy_config.use_signals and rng.random() < simulation.signal_probability:
            signal = true_value + rng.normal(0.0, simulation.signal_std)
            belief.update_signal(signal, simulation.signal_std)

        max_abs_inventory = max(max_abs_inventory, abs(inventory))

    mtm = cash + inventory * true_value
    penalized = mtm - simulation.liquidation_penalty * (inventory ** 2)
    return SimulationResult(
        pnl=float(mtm),
        penalized_pnl=float(penalized),
        ending_inventory=int(inventory),
        max_abs_inventory=int(max_abs_inventory),
        trades=int(trades_count),
        informed_trades=int(informed_trades),
        noise_trades=int(noise_trades),
        mean_spread=float(np.mean(spreads)),
        final_belief_error=float(abs(belief.mean - true_value)),
        true_value=true_value,
    )


def run_monte_carlo(simulation: SimulationConfig, strategy_config: StrategyConfig, runs: int, master_seed: int) -> list[SimulationResult]:
    seed_rng = np.random.default_rng(master_seed)
    seeds = seed_rng.integers(0, 2**32 - 1, size=runs, dtype=np.uint64)
    return [run_session(simulation, strategy_config, int(seed)) for seed in seeds]
