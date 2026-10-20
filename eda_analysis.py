
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "bluestock_mf.db"
OUTPUT_DIR = BASE_DIR / "outputs"

# Create output folder
OUTPUT_DIR.mkdir(exist_ok=True)

# Connect to database
connection = sqlite3.connect(DB_PATH)

# Load monthly SIP data
sip_df = pd.read_sql_query(
    "SELECT month, sip_inflow_crore FROM fact_sip_inflows ORDER BY month",
    connection
)

connection.close()

# Convert month to datetime
sip_df["month"] = pd.to_datetime(sip_df["month"])

print("\nMonthly SIP Inflow Data:")
print(sip_df.head())

# Plot monthly SIP inflows
plt.figure(figsize=(12, 6))
plt.plot(
    sip_df["month"],
    sip_df["sip_inflow_crore"],
    marker="o"
)

plt.title("Monthly SIP Inflows (2022–2025)")
plt.xlabel("Month")
plt.ylabel("SIP Inflow (₹ Crore)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

# Save chart
chart_path = OUTPUT_DIR / "monthly_sip_inflows.png"
plt.savefig(chart_path, dpi=300)
plt.show()

print(f"\nChart saved to: {chart_path}")


# Load fund category data
connection = sqlite3.connect(DB_PATH)

category_df = pd.read_sql_query(
    """
    SELECT category, COUNT(*) AS total_funds
    FROM dim_fund
    GROUP BY category
    ORDER BY total_funds DESC
    """,
    connection
)

connection.close()

print("\nFunds by Category:")
print(category_df)

# Create category bar chart
plt.figure(figsize=(8, 5))
plt.bar(category_df["category"], category_df["total_funds"])

plt.title("Number of Mutual Funds by Category")
plt.xlabel("Fund Category")
plt.ylabel("Number of Funds")
plt.tight_layout()

# Save chart
category_chart_path = OUTPUT_DIR / "funds_by_category.png"
plt.savefig(category_chart_path, dpi=300)
plt.show()

print(f"Category chart saved to: {category_chart_path}")


# Chart 3: Top 10 Funds by AUM
connection = sqlite3.connect(DB_PATH)

aum_df = pd.read_sql_query(
    """
    SELECT f.scheme_name, p.aum_crore
    FROM fact_performance AS p
    JOIN dim_fund AS f
        ON p.amfi_code = f.amfi_code
    ORDER BY p.aum_crore DESC
    LIMIT 10
    """,
    connection
)
connection.close()

plt.figure(figsize=(12, 7))
plt.barh(aum_df["scheme_name"], aum_df["aum_crore"])
plt.gca().invert_yaxis()
plt.title("Top 10 Mutual Funds by AUM")
plt.xlabel("AUM (₹ Crore)")
plt.ylabel("Fund Name")
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "top_10_funds_by_aum.png", dpi=300)
plt.show()


# Chart 4: Average Returns by Category
connection = sqlite3.connect(DB_PATH)

returns_df = pd.read_sql_query(
    """
    SELECT f.category,
           AVG(p.return_1yr_pct) AS avg_return
    FROM dim_fund AS f
    JOIN fact_performance AS p
        ON f.amfi_code = p.amfi_code
    GROUP BY f.category
    ORDER BY avg_return DESC
    """,
    connection
)
connection.close()

print("\nAverage Returns by Category:")
print(returns_df.round(2))

plt.figure(figsize=(8, 5))
plt.bar(returns_df["category"], returns_df["avg_return"])
plt.title("Average 1-Year Returns by Fund Category")
plt.xlabel("Fund Category")
plt.ylabel("Average Return (%)")
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "average_returns_by_category.png", dpi=300)
plt.show()


# Chart 5: Transactions by Type
connection = sqlite3.connect(DB_PATH)

transactions_df = pd.read_sql_query(
    """
    SELECT transaction_type,
           COUNT(*) AS total_transactions
    FROM fact_transactions
    GROUP BY transaction_type
    ORDER BY total_transactions DESC
    """,
    connection
)
connection.close()

print("\nTransactions by Type:")
print(transactions_df)

plt.figure(figsize=(8, 5))
plt.bar(
    transactions_df["transaction_type"],
    transactions_df["total_transactions"]
)
plt.title("Transactions by Type")
plt.xlabel("Transaction Type")
plt.ylabel("Number of Transactions")
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "transactions_by_type.png", dpi=300)
plt.show()


# Chart 6: SIP Year-on-Year Growth
connection = sqlite3.connect(DB_PATH)

sip_growth_df = pd.read_sql_query(
    """
    SELECT month, yoy_growth_pct
    FROM fact_sip_inflows
    WHERE yoy_growth_pct IS NOT NULL
    ORDER BY month
    """,
    connection
)
connection.close()

sip_growth_df["month"] = pd.to_datetime(sip_growth_df["month"])

print("\nSIP Year-on-Year Growth:")
print(sip_growth_df.head())

plt.figure(figsize=(12, 6))
plt.plot(
    sip_growth_df["month"],
    sip_growth_df["yoy_growth_pct"],
    marker="o"
)
plt.axhline(y=0, linestyle="--")
plt.title("Monthly SIP Inflow Year-on-Year Growth")
plt.xlabel("Month")
plt.ylabel("YoY Growth (%)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "sip_yoy_growth.png", dpi=300)
plt.show()
