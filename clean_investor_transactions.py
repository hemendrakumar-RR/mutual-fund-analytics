
from pathlib import Path
import pandas as pd

RAW_FILE = Path("data/raw/08_investor_transactions.csv")
OUTPUT_DIR = Path("data/processed")
OUTPUT_FILE = OUTPUT_DIR / "08_investor_transactions_cleaned.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_FILE)
print("Original rows:", len(df))

# Clean text fields without changing the original file
text_columns = [
    "investor_id", "transaction_type", "state", "city",
    "city_tier", "age_group", "gender", "payment_mode",
    "kyc_status"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

# Standardize transaction type capitalization
df["transaction_type"] = (
    df["transaction_type"].str.lower()
    .map({
        "sip": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "redemption": "Redemption"
    })
)

# Parse and validate fields
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"], errors="coerce"
)
df["amfi_code"] = pd.to_numeric(
    df["amfi_code"], errors="coerce"
)
df["amount_inr"] = pd.to_numeric(
    df["amount_inr"], errors="coerce"
)

# Report transaction types not recognized by our mapping
print("\nUnrecognized transaction types after standardization:")
print(df.loc[df["transaction_type"].isna(), "transaction_type"].unique())

# KYC values are reported before applying any enum rule
print("\nKYC status values found:")
print(sorted(df["kyc_status"].dropna().unique().tolist()))

# Remove records with invalid required fields or non-positive amounts
invalid_mask = (
    df["transaction_date"].isna()
    | df["amfi_code"].isna()
    | df["amount_inr"].isna()
    | (df["amount_inr"] <= 0)
    | df["transaction_type"].isna()
    | df["investor_id"].isna()
    | df["investor_id"].eq("")
    | df["kyc_status"].isna()
    | df["kyc_status"].eq("")
)

print("\nInvalid rows to remove:", int(invalid_mask.sum()))
df = df.loc[~invalid_mask].copy()

df["amfi_code"] = df["amfi_code"].astype("int64")
df["amount_inr"] = df["amount_inr"].astype("int64")

# Remove exact duplicate records only
duplicates = int(df.duplicated().sum())
df = df.drop_duplicates().copy()

# Keep KYC labels unchanged for now; report values for review
print("\nFinal KYC status counts:")
print(df["kyc_status"].value_counts(dropna=False).to_string())

# Save dates in ISO format
df["transaction_date"] = (
    df["transaction_date"].dt.strftime("%Y-%m-%d")
)

df = df.sort_values(
    ["transaction_date", "investor_id", "amfi_code"]
).reset_index(drop=True)

df.to_csv(OUTPUT_FILE, index=False)

print("\nCleaning complete!")
print("Exact duplicate rows removed:", duplicates)
print("Cleaned rows:", len(df))
print("All amounts positive:", (df["amount_inr"] > 0).all())
print("Output:", OUTPUT_FILE)
