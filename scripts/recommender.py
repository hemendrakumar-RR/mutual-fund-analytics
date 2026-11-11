
import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "bluestock_mf.db"


def recommend_funds(risk_appetite):
    """Recommend up to 3 funds matching the selected risk appetite."""

    risk_mapping = {
        "Low": ["Low"],
        "Moderate": ["Moderate", "Moderately High"],
        "High": ["High", "Very High"]
    }

    if risk_appetite not in risk_mapping:
        print("Invalid choice. Select Low, Moderate, or High.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        funds = pd.read_sql_query(
            """
            SELECT f.scheme_name,
                   f.fund_house,
                   f.risk_category,
                   p.sharpe_ratio,
                   p.return_1yr_pct,
                   p.expense_ratio_pct
            FROM dim_fund AS f
            JOIN fact_performance AS p
                ON f.amfi_code = p.amfi_code
            WHERE f.risk_category IN (?, ?)
               OR (
                   ? = 'Low'
                   AND f.risk_category = 'Low'
               )
            """,
            conn,
            params=(
                risk_mapping[risk_appetite][0],
                risk_mapping[risk_appetite][-1],
                risk_appetite
            )
        )

    # Keep only funds matching the selected risk mapping
    funds = funds[
        funds["risk_category"].isin(risk_mapping[risk_appetite])
    ].copy()

    funds["sharpe_ratio"] = pd.to_numeric(
        funds["sharpe_ratio"], errors="coerce"
    )
    funds = funds.dropna(subset=["sharpe_ratio"])

    recommendations = funds.sort_values(
        "sharpe_ratio", ascending=False
    ).head(3)

    print(f"\nTop funds for {risk_appetite} risk appetite:\n")

    if recommendations.empty:
        print("No matching funds with valid Sharpe ratios found.")
    else:
        print(recommendations.to_string(index=False))


if __name__ == "__main__":
    print("Fund Recommender")
    print("1. Low risk")
    print("2. Moderate risk")
    print("3. High risk")

    choices = {"1": "Low", "2": "Moderate", "3": "High"}
    choice = input("Select risk appetite (1/2/3): ").strip()

    if choice in choices:
        recommend_funds(choices[choice])
    else:
        print("Invalid choice. Please run again and select 1, 2, or 3.")
