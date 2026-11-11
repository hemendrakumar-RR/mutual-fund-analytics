import pandas as pd
from pathlib import Path

# Get the project folder
BASE_DIR = Path(__file__).resolve().parent

# Define folder paths
RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"

# Create reports folder if it does not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Store data and report messages
datasets = {}
report = []


def load_csv_files():
    """Load and inspect all CSV files in data/raw."""

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        print("ERROR: No CSV files found in data/raw!")
        print(f"Please place your 10 CSV files inside: {RAW_DIR}")
        return False

    print(f"Found {len(csv_files)} CSV files.\n")

    for file_path in csv_files:
        print("=" * 70)
        print(f"FILE: {file_path.name}")

        try:
            df = pd.read_csv(file_path, low_memory=False)
            datasets[file_path.name] = df

            print("\nShape (rows, columns):")
            print(df.shape)

            print("\nColumn data types:")
            print(df.dtypes)

            print("\nFirst five rows:")
            print(df.head())

            print("\nMissing values:")
            print(df.isnull().sum())

            duplicate_count = df.duplicated().sum()
            print("\nDuplicate rows:", duplicate_count)

            # Record basic quality information
            report.append(f"\nDataset: {file_path.name}")
            report.append(f"Shape: {df.shape}")
            report.append(f"Duplicate rows: {duplicate_count}")
            report.append(
                f"Total missing values: {df.isnull().sum().sum()}"
            )

            if df.empty:
                report.append("WARNING: Dataset is empty.")

            if df.columns.duplicated().any():
                report.append("WARNING: Duplicate column names detected.")

            if df.isnull().values.any():
                report.append("WARNING: Missing values detected.")

            if duplicate_count > 0:
                report.append("WARNING: Duplicate rows detected.")

        except Exception as error:
            print("Error reading file:", error)
            report.append(
                f"ERROR: Could not read {file_path.name}: {error}"
            )

    return True


def find_column(df, possible_names):
    """Find a column using common alternative column names."""

    normalized_columns = {
        str(column).strip().lower().replace(" ", "_"): column
        for column in df.columns
    }

    for name in possible_names:
        key = name.strip().lower().replace(" ", "_")

        if key in normalized_columns:
            return normalized_columns[key]

    return None


def explore_fund_master():
    """Explore important columns in the fund master dataset."""

    filename = "01_fund_master.csv"

    if filename not in datasets:
        report.append("\nFund master dataset not found.")
        return

    df = datasets[filename]

    print("\n" + "=" * 70)
    print("FUND MASTER EXPLORATION")

    fields = {
        "Fund houses": [
            "fund_house", "amc", "asset_management_company"
        ],
        "Categories": [
            "category", "scheme_category"
        ],
        "Sub-categories": [
            "sub_category", "scheme_sub_category"
        ],
        "Risk grades": [
            "risk_grade", "risk_category", "risk_level", "risk"
        ],
    }

    for label, possible_names in fields.items():
        column = find_column(df, possible_names)

        print(f"\n{label}:")

        if column is None:
            print("Column not found.")
            report.append(f"{label}: Column not found.")
        else:
            values = sorted(
                df[column].dropna().astype(str).unique().tolist()
            )

            print(values)
            report.append(f"\n{label} ({column}):")
            report.extend(values)


def validate_scheme_codes():
    """Compare scheme codes in fund master and NAV history."""

    master_name = "01_fund_master.csv"
    nav_name = "02_nav_history.csv"

    print("\n" + "=" * 70)
    print("AMFI SCHEME CODE VALIDATION")

    if master_name not in datasets or nav_name not in datasets:
        message = (
            "Validation skipped: fund master or NAV history "
            "dataset is missing."
        )
        print(message)
        report.append(message)
        return

    master = datasets[master_name]
    nav = datasets[nav_name]

    possible_code_names = [
        "scheme_code", "amfi_code", "code"
    ]

    master_code_col = find_column(master, possible_code_names)
    nav_code_col = find_column(nav, possible_code_names)

    if master_code_col is None or nav_code_col is None:
        message = (
            "Scheme-code validation could not run. "
            f"Master columns: {master.columns.tolist()}; "
            f"NAV columns: {nav.columns.tolist()}"
        )
        print(message)
        report.append(message)
        return

    # Convert codes to numeric values, ignoring invalid entries
    master_codes = pd.to_numeric(
        master[master_code_col], errors="coerce"
    ).dropna()

    nav_codes = pd.to_numeric(
        nav[nav_code_col], errors="coerce"
    ).dropna()

    master_codes = set(master_codes.astype("int64"))
    nav_codes = set(nav_codes.astype("int64"))

    missing_codes = sorted(master_codes - nav_codes)

    print("Unique codes in fund master:", len(master_codes))
    print("Unique codes in NAV history:", len(nav_codes))
    print("Codes absent from NAV history:", len(missing_codes))

    if missing_codes:
        print("Missing codes (first 50):", missing_codes[:50])
        report.append(
            f"\nCodes absent from NAV history: {len(missing_codes)}"
        )
        report.append(f"Missing codes: {missing_codes}")
        report.append("Validation result: REVIEW REQUIRED")
    else:
        print("All fund master codes exist in NAV history.")
        report.append(
            "\nValidation result: PASS - all fund master codes "
            "exist in NAV history."
        )

    # Codes in NAV history that do not occur in the master
    extra_codes = sorted(nav_codes - master_codes)

    print("NAV codes absent from fund master:", len(extra_codes))
    report.append(
        f"NAV codes absent from fund master: {len(extra_codes)}"
    )


def save_report():
    """Save the data-quality report."""

    report_path = REPORT_DIR / "data_quality_summary.txt"

    with open(report_path, "w", encoding="utf-8") as file:
        file.write("MUTUAL FUND DATA QUALITY REPORT\n")
        file.write("=" * 50 + "\n")
        file.write("\n".join(report))

    print("\n" + "=" * 70)
    print("Data-quality report saved to:")
    print(report_path)


def main():
    print("MUTUAL FUND ANALYTICS - DAY 1")
    print("DATA INGESTION AND QUALITY CHECKS\n")

    success = load_csv_files()

    if success:
        explore_fund_master()
        validate_scheme_codes()
        save_report()

    print("\nDay 1 data inspection finished.")


if __name__ == "__main__":
    main()
