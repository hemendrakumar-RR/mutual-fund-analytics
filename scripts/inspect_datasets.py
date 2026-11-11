
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")

files = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]

for filename in files:
    path = RAW_DIR / filename

    print(f"\n{'=' * 60}")
    print(f"FILE: {filename}")

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    print("Rows:", len(df))
    print("Columns:", list(df.columns))
    print("Data types:")
    print(df.dtypes.to_string())
    print("First 3 rows:")
    print(df.head(3).to_string(index=False))
    print("Missing values:")
    print(df.isna().sum().to_string())
