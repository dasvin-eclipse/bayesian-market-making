from __future__ import annotations
from dataclasses import replace
from itertools import product
import pandas as pd
from .metrics import summarize
from .simulation import SimulationConfig, run_monte_carlo
from .strategy import StrategyConfig


def objective(stats: dict[str, float], risk_penalty: float = 0.30, inventory_penalty: float = 0.10) -> float:
    return stats["mean_pnl"] - risk_penalty * stats["std_pnl"] - inventory_penalty * stats["mean_max_abs_inventory"]


def grid_search(
    simulation: SimulationConfig,
    base_strategy: StrategyConfig,
    base_half_spreads: list[float],
    inventory_aversions: list[float],
    adverse_coeffs: list[float],
    runs_per_candidate: int = 100,
    master_seed: int = 12345,
) -> pd.DataFrame:
    rows = []
    for half_spread, gamma, beta in product(base_half_spreads, inventory_aversions, adverse_coeffs):
        cfg = replace(
            base_strategy,
            base_half_spread=half_spread,
            inventory_aversion=gamma,
            adverse_selection_coeff=beta,
        )
        stats = summarize(run_monte_carlo(simulation, cfg, runs_per_candidate, master_seed))
        rows.append({
            "base_half_spread": half_spread,
            "inventory_aversion": gamma,
            "adverse_selection_coeff": beta,
            **stats,
            "objective": objective(stats),
        })
    return pd.DataFrame(rows).sort_values("objective", ascending=False).reset_index(drop=True)
