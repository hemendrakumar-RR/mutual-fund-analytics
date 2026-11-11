# Bluestock Mutual Fund Analytics

An end-to-end analytics capstone that combines mutual-fund scheme metadata, NAV history, benchmark indices, investor transactions, SIP and industry-level tables, SQLite/SQL analysis, and a four-page Power BI dashboard.

## Project objectives
- Build a repeatable data ingestion, cleaning, validation and loading workflow.
- Explore fund metadata, NAV histories, AUM, SIP inflows, investor transactions and category inflows.
- Calculate daily returns, 1/3/5-year CAGR where history permits, Sharpe and Sortino ratios, Alpha/Beta, maximum drawdown, a weighted 0–100 scorecard, and tracking error.
- Present insights through four Power BI pages: Industry Overview, Fund Performance, Investor Analytics, and SIP & Market Trends.

## Repository structure

```text
mutual-fund-analytics/
├── data/
│   ├── raw/                  # Original CSVs (keep large/private files out of Git if needed)
│   └── processed/            # 10 cleaned CSV datasets used by Power BI and analytics
├── sql/
│   ├── schema.sql
│   └── run_queries.py
├── dashboard/
│   ├── bluestock_mf_dashboard.pbix
│   ├── Dashboard.pdf
│   └── screenshots/
├── notebooks/
│   └── Performance_Analytics.ipynb
├── outputs/
│   ├── daily_returns.csv
│   ├── daily_return_validation.csv
│   ├── fund_scorecard.csv
│   ├── alpha_beta.csv
│   ├── tracking_error.csv
│   └── benchmark_comparison.png
├── scripts/
│   └── performance_analytics.py
├── run_pipeline.py
├── requirements.txt
└── README.md
```

## Dataset descriptions

| Dataset | Purpose |
|---|---|
| `01_fund_master_cleaned.csv` | Scheme identifiers, AMC, category, plan, benchmark, expense ratio and risk metadata (40 schemes). |
| `02_nav_history_cleaned.csv` | Scheme NAV observations for return and drawdown calculations (46,000 rows in the reported ETL run). |
| `03_aum_by_fund_house_cleaned.csv` | Fund-house-level AUM time series. |
| `04_monthly_sip_inflows_cleaned.csv` | Monthly SIP inflows, active/new SIP accounts and SIP AUM. |
| `05_category_inflows_cleaned.csv` | Category-wise monthly net inflows used for heatmap and top-category analysis. |
| `06_industry_folio_count_cleaned.csv` | Industry folio-count time series. |
| `07_scheme_performance_cleaned.csv` | Scheme-level performance and risk metadata. |
| `08_investor_transactions_cleaned.csv` | Investor transaction amount, type, location, age group, payment mode and KYC status. |
| `09_portfolio_holdings_cleaned.csv` | Portfolio holdings and allocation analysis. |
| `10_benchmark_indices_cleaned.csv` | Benchmark index close values, including NIFTY50 and NIFTY100 (8,050 rows in the reported ETL run). |

## Setup

Use Python 3.10+ (the original project was created with Python 3.13). From the repository root:

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the pipeline

```bash
python run_pipeline.py
```

The master runner calls the cleaning/database scripts when their expected files are present, then runs the performance analytics module. The original ETL script names in this repository may differ; update `run_pipeline.py` to match your final filenames before relying on it for a one-command full rebuild.

The analytics module expects:
- `data/processed/01_fund_master_cleaned.csv`
- `data/processed/02_nav_history_cleaned.csv`
- `data/processed/10_benchmark_indices_cleaned.csv`

It writes output CSVs and `benchmark_comparison.png` to `outputs/`.

## Open the Power BI dashboard

1. Install Power BI Desktop.
2. Open `dashboard/bluestock_mf_dashboard.pbix` (use the actual PBIX filename you saved).
3. If prompted, update the source paths to your local `data/processed/` folder.
4. Select **Refresh** and test slicers on all four pages.
5. Export a PDF from Power BI Desktop for submission.

Dashboard pages:
1. **Industry Overview** — AUM trend, fund-house comparison and industry KPI cards.
2. **Fund Performance** — Beta-versus-Alpha scatter, NAV-versus-NIFTY benchmark trend and fund scorecard.
3. **Investor Analytics** — Investment by state, transaction-type split, average SIP by age group and monthly transaction volume.
4. **SIP & Market Trends** — Monthly SIP inflows, category-wise inflow heatmap/table and top five categories.

## Performance metric definitions

- Daily return: `NAV_t / NAV_(t-1) - 1`.
- CAGR: `(ending NAV / starting NAV) ** (1 / elapsed years) - 1`, only when the requested lookback exists.
- Sharpe: mean daily excess return / daily-return standard deviation × `sqrt(252)`, with annual risk-free proxy 6.5% converted to a daily rate.
- Sortino: mean daily excess return / standard deviation of negative daily returns × `sqrt(252)`.
- Alpha/Beta: OLS regression of fund daily returns on NIFTY100 daily returns; alpha intercept annualized by 252, beta is the slope.
- Maximum drawdown: minimum of `NAV / running maximum - 1`.
- Tracking error: standard deviation of fund daily return minus benchmark daily return × `sqrt(252)`.
- Scorecard: 30% 3-year CAGR rank, 25% Sharpe rank, 20% Alpha rank, 15% inverse expense-ratio rank, and 10% inverse drawdown rank.

## Findings and interpretation cautions

- The supplied NAV and benchmark series cover approximately 2022-01-03 to 2026-05-29. The available history is shorter than five years, so five-year CAGR is not available.
- The current dataset contains 40 schemes and is a curated project sample, not a census of all Indian mutual funds.
- Benchmark regression R-squared values are very low in the supplied results. Validate index alignment, data provenance and fund/benchmark return comparability before using Alpha/Beta as investment conclusions.
- Industry AUM and folio tables are aggregated by fund house or date; do not force category slicers to filter aggregates that do not contain category-level data.
- Dashboard values depend on the current cleaned dataset and should not be represented as live market values unless refreshed from an authoritative current source.

## Git finalization checklist

Run these commands from the repository root after checking `.gitignore` and verifying that large databases, credentials, virtual environments and raw/private data are excluded as appropriate:

```bash
git status
git add README.md run_pipeline.py scripts/ outputs/ dashboard/ notebooks/
git commit -m "Final: Complete Bluestock MF Capstone"
git tag v1.0
git push origin main
git push origin v1.0
```

If your branch is not named `main`, replace `main` with the current branch. Confirm the commit and tag appear on GitHub after pushing.

## Dependencies

See `requirements.txt`. Main analytics packages: `pandas`, `numpy`, `matplotlib`, `scipy`, `reportlab`, `python-pptx`, and `jupyter`.

## Disclaimer

This project is for academic analysis and demonstration only. It is not financial advice or a recommendation to buy or sell any mutual fund.
