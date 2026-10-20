
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

# --------------------------------------------------
# 1. Paths
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "bluestock_mf.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"

# --------------------------------------------------
# 2. Check required files
# --------------------------------------------------
required_files = [
    PROCESSED_DIR / "01_fund_master_cleaned.csv",
    PROCESSED_DIR / "02_nav_history_cleaned.csv",
    PROCESSED_DIR / "08_investor_transactions_cleaned.csv",
    PROCESSED_DIR / "07_scheme_performance_cleaned.csv",
    PROCESSED_DIR / "03_aum_by_fund_house_cleaned.csv",
    SCHEMA_PATH,
]

for file_path in required_files:
    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

# --------------------------------------------------
# 3. Read source datasets
# --------------------------------------------------
funds = pd.read_csv(
    PROCESSED_DIR / "01_fund_master_cleaned.csv"
)
nav = pd.read_csv(
    PROCESSED_DIR / "02_nav_history_cleaned.csv",
    parse_dates=["date"]
)
transactions = pd.read_csv(
    PROCESSED_DIR / "08_investor_transactions_cleaned.csv"
)
performance = pd.read_csv(
    PROCESSED_DIR / "07_scheme_performance_cleaned.csv"
)
aum = pd.read_csv(
    PROCESSED_DIR / "03_aum_by_fund_house_cleaned.csv"
)

print("Source row counts:")
print("Fund master:", len(funds))
print("NAV history:", len(nav))
print("Transactions:", len(transactions))
print("Performance:", len(performance))
print("AUM:", len(aum))

# --------------------------------------------------
# 4. Validate foreign-key relationships
# --------------------------------------------------
fund_codes = set(funds["amfi_code"].astype(int))
nav_codes = set(nav["amfi_code"].astype(int))
transaction_codes = set(transactions["amfi_code"].astype(int))
performance_codes = set(performance["amfi_code"].astype(int))

missing_nav_codes = sorted(nav_codes - fund_codes)
missing_transaction_codes = sorted(transaction_codes - fund_codes)
missing_performance_codes = sorted(performance_codes - fund_codes)

print("\nAMFI code validation:")
print("NAV codes missing from fund master:", len(missing_nav_codes))
print("Transaction codes missing from fund master:",
      len(missing_transaction_codes))
print("Performance codes missing from fund master:",
      len(missing_performance_codes))

if missing_nav_codes:
    print("Example missing NAV codes:", missing_nav_codes[:10])

if missing_transaction_codes:
    print("Example missing transaction codes:",
          missing_transaction_codes[:10])

if missing_performance_codes:
    print("Example missing performance codes:",
          missing_performance_codes[:10])

if missing_nav_codes or missing_transaction_codes or missing_performance_codes:
    raise ValueError(
        "Some AMFI codes do not exist in the fund master. "
        "Review the codes before loading the database."
    )

# --------------------------------------------------
# 5. Prepare date dimension and NAV fact
# --------------------------------------------------
nav["amfi_code"] = nav["amfi_code"].astype(int)
nav["date"] = pd.to_datetime(nav["date"], errors="raise")

unique_dates = (
    nav["date"].drop_duplicates().sort_values().reset_index(drop=True)
)

dates = pd.DataFrame({
    "full_date": unique_dates.dt.strftime("%Y-%m-%d")
})

dates["date_key"] = (
    pd.to_datetime(dates["full_date"])
    .dt.strftime("%Y%m%d")
    .astype(int)
)
dates["year"] = pd.to_datetime(dates["full_date"]).dt.year
dates["month"] = pd.to_datetime(dates["full_date"]).dt.month
dates["day"] = pd.to_datetime(dates["full_date"]).dt.day

nav["date_key"] = nav["date"].dt.strftime("%Y%m%d").astype(int)
nav = nav.drop(columns=["date"])

# Keep columns aligned with the schema
nav = nav[["amfi_code", "date_key", "nav"]]

# --------------------------------------------------
# 6. Prepare transactions
# --------------------------------------------------
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="raise"
).dt.strftime("%Y-%m-%d")

# --------------------------------------------------
# 7. Prepare performance
# --------------------------------------------------
performance = performance.drop(
    columns=["expense_ratio_flag"], errors="ignore"
)

performance = performance[
    [
        "amfi_code",
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
        "risk_grade",
    ]
]

# --------------------------------------------------
# 8. Prepare fund dimension columns
# --------------------------------------------------
funds = funds[
    [
        "amfi_code",
        "fund_house",
        "scheme_name",
        "category",
        "sub_category",
        "plan",
        "launch_date",
        "benchmark",
        "expense_ratio_pct",
        "risk_category",
    ]
].copy()

funds["launch_date"] = pd.to_datetime(
    funds["launch_date"], errors="coerce"
).dt.strftime("%Y-%m-%d")

# --------------------------------------------------
# 9. Create a fresh database
# --------------------------------------------------
# This removes only the existing database file.
# It does NOT delete or change the CSV source files.
if DB_PATH.exists():
    DB_PATH.unlink()
    print("\nRemoved previous database to prevent duplicate loads.")

engine = create_engine(f"sqlite:///{DB_PATH}")

# --------------------------------------------------
# 10. Create schema
# --------------------------------------------------
schema = SCHEMA_PATH.read_text(encoding="utf-8")

with engine.begin() as connection:
    connection.exec_driver_sql("PRAGMA foreign_keys = ON")

    for statement in schema.split(";"):
        if statement.strip():
            connection.exec_driver_sql(statement)

print("Database tables created.")

# --------------------------------------------------
# 11. Load dimension tables first
# --------------------------------------------------
funds.to_sql(
    "dim_fund", engine, if_exists="append", index=False
)
print("Loaded dim_fund:", len(funds))

dates.to_sql(
    "dim_date", engine, if_exists="append", index=False
)
print("Loaded dim_date:", len(dates))

# --------------------------------------------------
# 12. Load fact tables
# --------------------------------------------------
nav.to_sql(
    "fact_nav", engine, if_exists="append",
    index=False, chunksize=5000
)
print("Loaded fact_nav:", len(nav))

transactions.to_sql(
    "fact_transactions", engine, if_exists="append",
    index=False, chunksize=5000
)
print("Loaded fact_transactions:", len(transactions))

performance.to_sql(
    "fact_performance", engine, if_exists="append",
    index=False
)
print("Loaded fact_performance:", len(performance))

aum.to_sql(
    "fact_aum", engine, if_exists="append",
    index=False
)
print("Loaded fact_aum:", len(aum))


# Load the remaining five datasets
extra_datasets = {
    "fact_sip_inflows": "04_monthly_sip_inflows_cleaned.csv",
    "fact_category_inflows": "05_category_inflows_cleaned.csv",
    "fact_folio_count": "06_industry_folio_count_cleaned.csv",
    "fact_portfolio_holdings": "09_portfolio_holdings_cleaned.csv",
    "fact_benchmarks": "10_benchmark_indices_cleaned.csv",
}

for table, filename in extra_datasets.items():
    df = pd.read_csv(PROCESSED_DIR / filename)

    if table == "fact_portfolio_holdings":
        df["portfolio_date"] = pd.to_datetime(
            df["portfolio_date"], errors="raise"
        ).dt.strftime("%Y-%m-%d")

    if table == "fact_benchmarks":
        df["date"] = pd.to_datetime(
            df["date"], errors="raise"
        ).dt.strftime("%Y-%m-%d")

    df.to_sql(
        table,
        engine,
        if_exists="append",
        index=False,
        chunksize=5000
    )

    print(f"Loaded {table}: {len(df)} rows")


# --------------------------------------------------
# 13. Verify database row counts
# --------------------------------------------------
expected_counts = {
    "dim_fund": len(funds),
    "dim_date": len(dates),
    "fact_nav": len(nav),
    "fact_transactions": len(transactions),
    "fact_performance": len(performance),
    "fact_aum": len(aum),
    "fact_sip_inflows": 48,
"fact_category_inflows": 144,
"fact_folio_count": 21,
"fact_portfolio_holdings": 322,
"fact_benchmarks": 8050,
}

print("\nDATABASE VERIFICATION")

with engine.connect() as connection:
    for table, expected in expected_counts.items():
        actual = connection.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar_one()

        status = "OK" if actual == expected else "MISMATCH"
        print(
            f"{table}: {actual:,} rows "
            f"(expected {expected:,}) - {status}"
        )

    foreign_key_errors = connection.exec_driver_sql(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("Foreign-key violations:", len(foreign_key_errors))

engine.dispose()

print("\nDatabase saved at:", DB_PATH)
print("Database loading process finished.")
