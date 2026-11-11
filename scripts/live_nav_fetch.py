
import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

# Project folder
BASE_DIR = Path(__file__).resolve().parent

# Folder to save raw NAV data
RAW_DIR = BASE_DIR / "data" / "raw" / "live_nav"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Folder to save error reports
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Six mutual fund schemes
SCHEMES = {
    "125497": "HDFC Top 100 Direct",
    "119551": "SBI Bluechip",
    "120503": "ICICI Bluechip",
    "118632": "Nippon Large Cap",
    "119092": "Axis Bluechip",
    "120841": "Kotak Bluechip"
}


def fetch_nav(scheme_code, scheme_name):
    """Fetch NAV history for one mutual fund scheme."""

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching: {scheme_name}")
    print(f"Scheme code: {scheme_code}")

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    result = response.json()

    # Extract metadata and NAV records
    metadata = result.get("meta") or {}
    nav_records = result.get("data") or []

    if not nav_records:
        raise ValueError("API returned no NAV records.")

    # Convert NAV records into a DataFrame
    df = pd.DataFrame(nav_records)

    # Add scheme information
    df["amfi_code"] = int(scheme_code)
    df["requested_scheme_name"] = scheme_name
    df["api_scheme_name"] = metadata.get("scheme_name")
    df["fund_house"] = metadata.get("fund_house")
    df["scheme_category"] = metadata.get("scheme_category")
    df["scheme_type"] = metadata.get("scheme_type")
    df["fetched_at_utc"] = datetime.now(
        timezone.utc
    ).isoformat()

    # Convert NAV and date columns
    if "nav" in df.columns:
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    if "date" in df.columns:
        df["date"] = pd.to_datetime(
            df["date"], dayfirst=True, errors="coerce"
        )

    # Save individual scheme CSV
    output_file = RAW_DIR / f"nav_{scheme_code}.csv"
    df.to_csv(output_file, index=False)

    print("API scheme name:", metadata.get("scheme_name"))
    print("NAV records:", len(df))
    print("Latest API record:", nav_records[0])
    print("Saved to:", output_file)

    return df


def main():
    all_data = []
    errors = []

    for code, name in SCHEMES.items():
        try:
            df = fetch_nav(code, name)
            all_data.append(df)

        except (requests.RequestException, ValueError,
                KeyError) as error:
            message = f"{name} ({code}): {error}"
            errors.append(message)
            print("ERROR:", message)

    # Save combined NAV data
    if all_data:
        combined_df = pd.concat(
            all_data, ignore_index=True
        )

        combined_file = RAW_DIR / "nav_all_six_schemes.csv"
        combined_df.to_csv(combined_file, index=False)

        print("\nCombined NAV data saved to:")
        print(combined_file)
        print("Combined dataset shape:", combined_df.shape)

    # Save errors if any request failed
    if errors:
        error_file = REPORT_DIR / "nav_fetch_errors.txt"

        with open(error_file, "w", encoding="utf-8") as file:
            file.write("\n".join(errors))

        print("\nSome schemes could not be fetched.")
        print("Check:", error_file)

    elif all_data:
        print("\nAll six scheme requests completed successfully.")

    else:
        print("\nNo NAV data was downloaded.")


if __name__ == "__main__":
    main()
