from __future__ import annotations
import numpy as np
import pandas as pd
from .simulation import SimulationResult


def summarize(results: list[SimulationResult]) -> dict[str, float]:
    if not results:
        raise ValueError("results cannot be empty")
    pnl = np.array([r.pnl for r in results], dtype=float)
    ppnl = np.array([r.penalized_pnl for r in results], dtype=float)
    max_inv = np.array([r.max_abs_inventory for r in results], dtype=float)
    ending_inv = np.array([r.ending_inventory for r in results], dtype=float)
    spreads = np.array([r.mean_spread for r in results], dtype=float)
    errors = np.array([r.final_belief_error for r in results], dtype=float)
    trades = np.array([r.trades for r in results], dtype=float)
    std = pnl.std(ddof=1) if len(pnl) > 1 else 0.0
    return {
        "mean_pnl": float(pnl.mean()),
        "std_pnl": float(std),
        "p05_pnl": float(np.quantile(pnl, 0.05)),
        "loss_probability": float(np.mean(pnl < 0.0)),
        "mean_penalized_pnl": float(ppnl.mean()),
        "mean_max_abs_inventory": float(max_inv.mean()),
        "mean_abs_ending_inventory": float(np.abs(ending_inv).mean()),
        "mean_spread": float(spreads.mean()),
        "mean_final_belief_error": float(errors.mean()),
        "mean_trades": float(trades.mean()),
        "pnl_to_risk": float(pnl.mean() / std) if std > 0 else float("nan"),
    }


def results_frame(results: list[SimulationResult]) -> pd.DataFrame:
    return pd.DataFrame([r.__dict__ for r in results])
