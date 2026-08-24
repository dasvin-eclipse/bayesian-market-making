from __future__ import annotations
from dataclasses import replace
from pathlib import Path
import sys
import argparse
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import matplotlib.pyplot as plt
import pandas as pd
from market_sim.metrics import summarize
from market_sim.optimize import grid_search
from market_sim.simulation import SimulationConfig, run_monte_carlo
from market_sim.strategy import StrategyConfig

RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)


def strategy_library():
    return {
        "Naive": StrategyConfig(name="Naive", use_signals=False, use_order_flow=False, base_half_spread=0.70, uncertainty_coeff=0.0, adverse_selection_coeff=0.0, inventory_aversion=0.0),
        "Signal only": StrategyConfig(name="Signal only", use_signals=True, use_order_flow=False, base_half_spread=0.45, uncertainty_coeff=0.07, adverse_selection_coeff=0.80, inventory_aversion=0.0),
        "Order-flow aware": StrategyConfig(name="Order-flow aware", use_signals=True, use_order_flow=True, base_half_spread=0.42, uncertainty_coeff=0.07, adverse_selection_coeff=0.95, inventory_aversion=0.0),
        "Full": StrategyConfig(name="Full", use_signals=True, use_order_flow=True, base_half_spread=0.40, uncertainty_coeff=0.08, adverse_selection_coeff=1.10, inventory_aversion=0.035),
    }


def strategy_comparison(base_sim, runs):
    rows = []
    for name, strategy in strategy_library().items():
        rows.append({"strategy": name, **summarize(run_monte_carlo(base_sim, strategy, runs, 9001))})
    df = pd.DataFrame(rows); df.to_csv(RESULTS / "strategy_comparison.csv", index=False)
    plt.figure(figsize=(8,5)); plt.bar(df["strategy"], df["mean_penalized_pnl"]); plt.ylabel("Mean penalized PnL"); plt.title("Strategy comparison"); plt.xticks(rotation=15); plt.tight_layout(); plt.savefig(RESULTS / "strategy_comparison.png", dpi=180); plt.close()
    return df


def adverse_selection_experiment(base_sim, runs):
    full = strategy_library()["Full"]; rows=[]
    for p in [0.0,0.10,0.20,0.30,0.45,0.60]:
        sim=replace(base_sim,informed_probability=p)
        rows.append({"informed_probability":p, **summarize(run_monte_carlo(sim,full,runs,11000+int(p*1000)))})
    df=pd.DataFrame(rows); df.to_csv(RESULTS/"adverse_selection.csv",index=False)
    plt.figure(figsize=(8,5)); plt.plot(df["informed_probability"],df["mean_spread"],marker="o"); plt.xlabel("Probability customer is informed"); plt.ylabel("Mean quoted spread"); plt.title("Adverse selection and quoted spreads"); plt.tight_layout(); plt.savefig(RESULTS/"adverse_selection.png",dpi=180); plt.close(); return df


def inventory_risk_experiment(base_sim, runs):
    base=strategy_library()["Full"]; rows=[]
    for gamma in [0.0,0.01,0.02,0.035,0.055,0.08]:
        rows.append({"inventory_aversion":gamma, **summarize(run_monte_carlo(base_sim,replace(base,inventory_aversion=gamma),runs,12000))})
    df=pd.DataFrame(rows); df.to_csv(RESULTS/"inventory_risk.csv",index=False)
    plt.figure(figsize=(8,5)); plt.plot(df["inventory_aversion"],df["mean_max_abs_inventory"],marker="o"); plt.xlabel("Inventory aversion"); plt.ylabel("Mean maximum |inventory|"); plt.title("Inventory aversion reduces position risk"); plt.tight_layout(); plt.savefig(RESULTS/"inventory_risk.png",dpi=180); plt.close(); return df




def spread_frontier_experiment(base_sim, runs):
    """Empirically search the spread/risk trade-off at several toxicity levels."""
    base = StrategyConfig(
        name="Spread frontier",
        use_signals=True,
        use_order_flow=True,
        base_half_spread=0.7,
        uncertainty_coeff=0.06,
        adverse_selection_coeff=0.0,
        inventory_aversion=0.035,
    )
    rows = []
    half_spreads = [0.4, 0.7, 1.0, 1.3, 1.6, 2.0]
    toxicity_levels = [0.0, 0.2, 0.4, 0.6]

    for p_inf in toxicity_levels:
        sim = replace(base_sim, informed_probability=p_inf)
        for hs in half_spreads:
            strategy = replace(base, base_half_spread=hs)
            stats = summarize(
                run_monte_carlo(
                    sim,
                    strategy,
                    runs,
                    424242 + int(p_inf * 1000),
                )
            )
            score = (
                stats["mean_pnl"]
                - 0.30 * stats["std_pnl"]
                - 0.10 * stats["mean_max_abs_inventory"]
            )
            rows.append({
                "informed_probability": p_inf,
                "base_half_spread": hs,
                "objective": score,
                **stats,
            })

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "spread_frontier.csv", index=False)

    plt.figure(figsize=(8, 5))
    for p_inf in toxicity_levels:
        part = df[df["informed_probability"] == p_inf]
        plt.plot(part["base_half_spread"], part["objective"], marker="o", label=f"p_informed={p_inf:.1f}")
    plt.xlabel("Base half-spread")
    plt.ylabel("Risk-adjusted simulation objective")
    plt.title("Spread frontier under different order-flow toxicity")
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS / "spread_frontier.png", dpi=180)
    plt.close()
    return df

def optimize_and_validate(base_sim, search_runs, validation_runs, full_mode=False):
    base=strategy_library()["Full"]
    search=grid_search(base_sim,base,([0.25,0.40,0.55,0.70] if full_mode else [0.30,0.50,0.70]),([0.0,0.02,0.04,0.07] if full_mode else [0.0,0.035,0.07]),([0.6,1.0,1.4] if full_mode else [0.6,1.0,1.4]),search_runs,20260824)
    search.to_csv(RESULTS/"parameter_search.csv",index=False)
    best=search.iloc[0]
    optimized=replace(base,name="Optimized",base_half_spread=float(best.base_half_spread),inventory_aversion=float(best.inventory_aversion),adverse_selection_coeff=float(best.adverse_selection_coeff))
    oos=pd.DataFrame([
        {"strategy":"Baseline full", **summarize(run_monte_carlo(base_sim,base,validation_runs,777777))},
        {"strategy":"Optimized out-of-sample", **summarize(run_monte_carlo(base_sim,optimized,validation_runs,777777))},
    ])
    oos.to_csv(RESULTS/"out_of_sample.csv",index=False); return search,oos


def write_report(strategies,adverse,inventory,frontier,search,oos):
    best=search.iloc[0]; full=strategies[strategies.strategy=="Full"].iloc[0]; naive=strategies[strategies.strategy=="Naive"].iloc[0]
    text=f"""# Research report\n\n## Research question\nHow should a market maker adapt beliefs, spreads, and inventory when counterparties may be informed?\n\n## Strategy comparison\n\n{strategies.round(4).to_markdown(index=False)}\n\nThe full model's mean penalized PnL is **{full.mean_penalized_pnl:.3f}**, versus **{naive.mean_penalized_pnl:.3f}** for the naive benchmark in this stylized simulation.\n\n## Adverse selection\n\n{adverse.round(4).to_markdown(index=False)}\n\nThe quoting rule charges an explicit adverse-selection premium, so mean spread should rise with the assumed informed-trader probability.\n\n## Inventory risk\n\n{inventory.round(4).to_markdown(index=False)}\n\nHigher inventory aversion shifts quotes against the current position and generally reduces inventory excursions.\n\n## Empirical spread frontier\n\n{frontier.round(4).to_markdown(index=False)}\n\nUnlike the explicit adverse-selection premium experiment, this sweep does not force the base half-spread to increase with toxicity. It exposes the actual simulated trade-off between fill rate, adverse selection, and spread capture.\n\n## Parameter search\n\nTop training candidates:\n\n{search.head(10).round(4).to_markdown(index=False)}\n\nBest training parameters: base half-spread **{best.base_half_spread:.3f}**, inventory aversion **{best.inventory_aversion:.3f}**, adverse-selection coefficient **{best.adverse_selection_coeff:.3f}**.\n\n## Out-of-sample validation\n\n{oos.round(4).to_markdown(index=False)}\n\nThe validation set uses a different master seed from parameter selection.\n\n## Limitations\n- Latent fair value is constant within a session.\n- Agent behavior follows a known stylized model.\n- The market maker knows the informed-trader probability.\n- There is one strategic liquidity provider.\n- Latency, fees, queue-position uncertainty, and real exchange rules are omitted.\n\nThese limitations are intentional: the Bayesian mechanics remain transparent enough to derive and test.\n"""
    (RESULTS/"research_report.md").write_text(text,encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="run larger Monte Carlo experiments")
    args = parser.parse_args()

    if args.full:
        sim = SimulationConfig(steps=220, grid_size=301)
        strategy_runs, sweep_runs, search_runs, validation_runs = 240, 180, 70, 350
        mode = "FULL"
    else:
        sim = SimulationConfig(steps=140, grid_size=181)
        strategy_runs, sweep_runs, search_runs, validation_runs = 60, 40, 18, 80
        mode = "QUICK"

    print(f"Research mode: {mode}")
    print("1/5 strategy comparison"); strategies=strategy_comparison(sim, strategy_runs)
    print("2/5 adverse selection"); adverse=adverse_selection_experiment(sim, sweep_runs)
    print("3/5 inventory risk"); inventory=inventory_risk_experiment(sim, sweep_runs)
    print("4/5 spread frontier"); frontier=spread_frontier_experiment(sim, 35 if args.full else 10)
    print("5/5 optimize and validate"); search,oos=optimize_and_validate(sim, search_runs, validation_runs, args.full)
    write_report(strategies,adverse,inventory,frontier,search,oos)
    print("\nStrategy comparison:\n",strategies.round(3).to_string(index=False))
    print("\nBest parameters:\n",search.head(1).round(4).to_string(index=False))
    print("\nOut-of-sample:\n",oos.round(3).to_string(index=False))

if __name__ == "__main__": main()
