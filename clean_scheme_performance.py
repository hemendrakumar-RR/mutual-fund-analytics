
from pathlib import Path
import pandas as pd

RAW_FILE = Path("data/raw/07_scheme_performance.csv")
OUTPUT_DIR = Path("data/processed")
OUTPUT_FILE = OUTPUT_DIR / "07_scheme_performance_cleaned.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_FILE)
print("Original rows:", len(df))

# Columns that must contain numeric values
numeric_columns = [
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
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Identify invalid numeric values in required columns
required_numeric = [
    "amfi_code",
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "expense_ratio_pct",
    "aum_crore",
]

invalid_mask = df[required_numeric].isna().any(axis=1)
print("Rows with missing/invalid required numbers:", int(invalid_mask.sum()))

df = df.loc[~invalid_mask].copy()
df["amfi_code"] = df["amfi_code"].astype("int64")

# Flag unusual returns for review; do not delete them automatically
return_columns = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
]

for col in return_columns:
    unusual = (df[col] < -100) | (df[col] > 200)
    print(f"{col}: unusual values =", int(unusual.sum()))

# Expense ratio validation: values are expressed as percentages
expense_outside_range = (
    (df["expense_ratio_pct"] < 0.1)
    | (df["expense_ratio_pct"] > 2.5)
)
print("Expense ratios outside 0.1%-2.5%:", int(expense_outside_range.sum()))

# Preserve out-of-range expense ratios but flag them for review
df["expense_ratio_flag"] = expense_outside_range.map({
    True: "Review",
    False: "OK"
})

# Report duplicate scheme codes
print("Duplicate AMFI codes:", int(df.duplicated(["amfi_code"]).sum()))

df = df.drop_duplicates(subset=["amfi_code"], keep="last")
df = df.sort_values("amfi_code").reset_index(drop=True)

df.to_csv(OUTPUT_FILE, index=False)

print("\nCleaning complete!")
print("Cleaned rows:", len(df))
print("Output:", OUTPUT_FILE)
