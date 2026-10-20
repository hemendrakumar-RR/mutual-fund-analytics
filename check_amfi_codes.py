import pandas as pd

funds = pd.read_csv("data/processed/01_fund_master_cleaned.csv")
nav = pd.read_csv("data/processed/02_nav_history_cleaned.csv")

fund_codes = set(funds["amfi_code"])
nav_codes = set(nav["amfi_code"])

print("Fund master codes:", len(fund_codes))
print("NAV codes:", len(nav_codes))
print("NAV codes missing from fund master:", len(nav_codes - fund_codes))
print("Examples:", sorted(nav_codes - fund_codes)[:10])