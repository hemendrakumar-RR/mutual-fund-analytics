"""Compute fund daily returns and risk/performance metrics.
Run from project root: python scripts/compute_metrics.py

Inputs:
 data/processed/02_nav_history_cleaned.csv
 data/processed/10_benchmarks_cleaned.csv

Outputs:
 data/processed/daily_returns.csv
 data/processed/performance_metrics.csv
"""
from pathlib import Path
import math
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
NAV_FILE = DATA / "02_nav_history_cleaned.csv"
BENCH_FILE = DATA / "10_benchmark_indices_cleaned.csv"

def pick(df, options, label, required=True):
    lookup = {str(c).strip().lower(): c for c in df.columns}
    for option in options:
        if option.lower() in lookup:
            return lookup[option.lower()]
    if required:
        raise ValueError(f"Cannot detect {label}. Columns found: {list(df.columns)}")
    return None

def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing input: {path}")
    df = pd.read_csv(path, low_memory=False)
    if df.empty:
        raise ValueError(f"Input is empty: {path}")
    return df

def calc_metrics(nav, returns, benchmark_returns):
    r = returns.dropna().astype(float)
    if len(r) < 2:
        return {"observations": len(r)}
    rf_daily = (1 + 0.065) ** (1 / 252) - 1
    std = r.std(ddof=1)
    excess = r - rf_daily
    downside = np.minimum(excess.to_numpy(), 0)
    downside_dev = np.sqrt(np.mean(downside ** 2)) * np.sqrt(252)
    nav = nav.dropna()
    cagr = np.nan
    if len(nav) >= 2 and nav.iloc[0] > 0 and nav.iloc[-1] > 0:
        days = (nav.index[-1] - nav.index[0]).days
        if days > 0:
            cagr = (nav.iloc[-1] / nav.iloc[0]) ** (365.25 / days) - 1
    beta = alpha = tracking_error = information_ratio = np.nan
    aligned = pd.concat([r.rename("fund"), benchmark_returns.rename("benchmark")], axis=1).dropna()
    if len(aligned) >= 3 and aligned["benchmark"].var(ddof=1) > 0:
        beta = aligned["fund"].cov(aligned["benchmark"]) / aligned["benchmark"].var(ddof=1)
        alpha = (aligned["fund"].mean() - rf_daily - beta * (aligned["benchmark"].mean() - rf_daily)) * 252
        active = aligned["fund"] - aligned["benchmark"]
        tracking_error = active.std(ddof=1) * np.sqrt(252)
        information_ratio = active.mean() * 252 / tracking_error if tracking_error > 0 else np.nan
    return {
        "observations": len(r),
        "CAGR": cagr,
        "annualized_volatility": std * np.sqrt(252),
        "Sharpe_ratio": excess.mean() / std * np.sqrt(252) if std > 0 else np.nan,
        "Sortino_ratio": excess.mean() * 252 / downside_dev if downside_dev > 0 else np.nan,
        "max_drawdown": (nav / nav.cummax() - 1).min() if len(nav) else np.nan,
        "beta_vs_benchmark": beta,
        "alpha_annualized": alpha,
        "tracking_error": tracking_error,
        "information_ratio": information_ratio,
    }

def main():
    DATA.mkdir(parents=True, exist_ok=True)
    nav = read_csv(NAV_FILE)
    bench = read_csv(BENCH_FILE)
    nd = pick(nav, ["date", "nav_date", "record_date", "valuation_date"], "NAV date")
    fid = pick(nav, ["amfi_code", "scheme_code", "fund_code", "scheme_id", "fund_id"], "fund identifier")
    nv = pick(nav, ["nav", "net_asset_value", "value"], "NAV value")
    bd = pick(bench, ["date", "nav_date", "record_date", "valuation_date"], "benchmark date")
    bv = pick(bench, ["close", "index_value", "value", "closing_value", "price", "nav"], "benchmark value")
    bn = pick(bench, ["benchmark", "index_name", "index", "benchmark_name", "name"], "benchmark name", False)

    nav[nd] = pd.to_datetime(nav[nd], errors="coerce")
    nav[nv] = pd.to_numeric(nav[nv], errors="coerce")
    nav = nav.dropna(subset=[nd, fid, nv])
    nav = nav[nav[nv] > 0].drop_duplicates([fid, nd]).sort_values([fid, nd])

    bench[bd] = pd.to_datetime(bench[bd], errors="coerce")
    bench[bv] = pd.to_numeric(bench[bv], errors="coerce")
    bench = bench.dropna(subset=[bd, bv])
    bench = bench[bench[bv] > 0]
    if bn:
        names = bench[bn].dropna().astype(str).unique().tolist()
        chosen = next((x for x in names if "nifty 100" in x.lower()), names[0] if names else None)
        if chosen:
            bench = bench[bench[bn].astype(str) == chosen]
            print("Benchmark selected:", chosen)
    bseries = bench.drop_duplicates(bd).sort_values(bd).set_index(bd)[bv]
    breturns = bseries.pct_change().rename("benchmark_return")

    returns_frames, metric_rows = [], []
    for fund, group in nav.groupby(fid):
        series = group.set_index(nd)[nv].sort_index()
        r = series.pct_change().dropna()
        frame = r.rename("daily_return").reset_index().rename(columns={nd: "date"})
        frame.insert(0, "fund_id", fund)
        returns_frames.append(frame)
        row = {"fund_id": fund}
        row.update(calc_metrics(series, r, breturns.reindex(r.index)))
        metric_rows.append(row)
    if not returns_frames:
        raise ValueError("No valid fund NAV series found.")
    pd.concat(returns_frames, ignore_index=True).to_csv(DATA / "daily_returns.csv", index=False)
    pd.DataFrame(metric_rows).to_csv(DATA / "performance_metrics.csv", index=False)
    print(f"Processed {len(metric_rows)} funds.")
    print("Saved daily_returns.csv and performance_metrics.csv")
    print("Check benchmark alignment and CAGR convention before reporting results.")

if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
