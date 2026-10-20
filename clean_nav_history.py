
from pathlib import Path
import pandas as pd

RAW_FILE = Path("data/raw/02_nav_history.csv")
OUTPUT_DIR = Path("data/processed")
OUTPUT_FILE = OUTPUT_DIR / "02_nav_history_cleaned.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load source data
df = pd.read_csv(RAW_FILE)

print("Original rows:", len(df))

# Convert columns to the correct types
df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce")
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

# Remove records with invalid codes, dates, or NAV values
invalid_mask = (
    df["amfi_code"].isna()
    | df["date"].isna()
    | df["nav"].isna()
    | (df["nav"] <= 0)
)

invalid_count = int(invalid_mask.sum())
df = df.loc[~invalid_mask].copy()

# Restore the integer type for valid AMFI codes
df["amfi_code"] = df["amfi_code"].astype("int64")

# Remove duplicate fund-date records
duplicate_count = int(
    df.duplicated(subset=["amfi_code", "date"]).sum()
)
df = df.drop_duplicates(
    subset=["amfi_code", "date"],
    keep="last"
)

# Sort chronologically within each fund
df = df.sort_values(
    ["amfi_code", "date"]
).reset_index(drop=True)

# Save dates in YYYY-MM-DD format
df["date"] = df["date"].dt.strftime("%Y-%m-%d")

df.to_csv(OUTPUT_FILE, index=False)

print("\nCleaning complete!")
print("Invalid rows removed:", invalid_count)
print("Duplicate rows removed:", duplicate_count)
print("Cleaned rows:", len(df))
print("Output:", OUTPUT_FILE)
print("All NAV values positive:", (df["nav"] > 0).all())
print(
    "Duplicate fund-date records remaining:",
    df.duplicated(["amfi_code", "date"]).sum()
)
