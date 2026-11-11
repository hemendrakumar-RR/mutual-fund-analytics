
from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "01_fund_master.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]

DATE_COLUMNS = {
    "01_fund_master.csv": ["launch_date"],
    "03_aum_by_fund_house.csv": ["date"],
    "04_monthly_sip_inflows.csv": ["month"],
    "05_category_inflows.csv": ["month"],
    "06_industry_folio_count.csv": ["month"],
    "09_portfolio_holdings.csv": ["portfolio_date"],
    "10_benchmark_indices.csv": ["date"],
}

for filename in FILES:
    df = pd.read_csv(RAW / filename)
    original_rows = len(df)

    # Trim whitespace in text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()

    # Parse date columns
    for col in DATE_COLUMNS.get(filename, []):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Report invalid dates; don't silently delete records
    date_cols = DATE_COLUMNS.get(filename, [])
    invalid_dates = sum(
        int(df[col].isna().sum()) for col in date_cols
    )

    # Remove exact duplicate rows only
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Standardize saved dates
    for col in date_cols:
        df[col] = df[col].dt.strftime("%Y-%m-%d")

    output_file = OUT / filename.replace(".csv", "_cleaned.csv")
    df.to_csv(output_file, index=False)

    print(f"\n{filename}")
    print("Source rows:", original_rows)
    print("Exact duplicates removed:", duplicate_count)
    print("Invalid/missing dates:", invalid_dates)
    print("Cleaned rows:", len(df))
    print("Saved:", output_file)
