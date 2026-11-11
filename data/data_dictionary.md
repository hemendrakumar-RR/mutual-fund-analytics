

# Mutual Fund Analytics — Data Dictionary

## 1. Project Overview

This document describes the datasets used in the Mutual Fund Analytics project, including column names, data types, business definitions, and source files.

The project uses CSV datasets cleaned with Python, a SQLite database for structured storage, SQL for analysis, and Python for exploratory data analysis (EDA).

## 2. Fund Master

**Source:** `01_fund_master_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| amfi_code | Integer | Unique identifier for a mutual fund scheme |

| fund_house | Text | Mutual fund company managing the scheme |

| scheme_name | Text | Name of the mutual fund scheme |

| category | Text | Broad fund category, such as Equity or Debt |

| sub_category | Text | More specific fund classification |

| plan | Text | Plan type, such as Regular or Direct |

| launch_date | Date | Scheme launch date |

| benchmark | Text | Benchmark index associated with the scheme |

| expense_ratio_pct | Decimal | Scheme expense ratio in percentage |

| exit_load_pct | Decimal | Exit load percentage |

| min_sip_amount | Decimal | Minimum SIP investment amount |

| min_lumpsum_amount | Decimal | Minimum lump-sum investment amount |

| fund_manager | Text | Fund manager name |

| risk_category | Text | Risk classification of the scheme |

| sebi_category_code | Text | SEBI category code recorded in the source |

## 3. NAV History

**Source:** `02_nav_history_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| amfi_code | Integer | Scheme identifier |

| date | Date | Date of the NAV observation |

| nav | Decimal | Net Asset Value per unit |

## 4. Assets Under Management by Fund House

**Source:** `03_aum_by_fund_house_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| date | Date | Reporting date |

| fund_house | Text | Mutual fund company |

| aum_lakh_crore | Decimal | AUM expressed in lakh crore rupees |

| aum_crore | Decimal | AUM expressed in crore rupees |

| num_schemes | Integer | Number of schemes reported |

## 5. Monthly SIP Inflows

**Source:** `04_monthly_sip_inflows_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| month | Date | Reporting month |

| sip_inflow_crore | Decimal | SIP inflows in crore rupees |

| active_sip_accounts_crore | Decimal | Active SIP accounts in crore |

| new_sip_accounts_lakh | Decimal | New SIP accounts in lakh |

| sip_aum_lakh_crore | Decimal | SIP assets under management in lakh crore rupees |

| yoy_growth_pct | Decimal | Year-on-year SIP inflow growth percentage |

## 6. Category-wise Inflows

**Source:** `05_category_inflows_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| month | Date | Reporting month |

| category | Text | Mutual fund category |

| net_inflow_crore | Decimal | Net inflow in crore rupees |

## 7. Industry Folio Count

**Source:** `06_industry_folio_count_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| month | Date | Reporting month |

| total_folios_crore | Decimal | Total folios in crore |

| equity_folios_crore | Decimal | Equity folios in crore |

| debt_folios_crore | Decimal | Debt folios in crore |

| hybrid_folios_crore | Decimal | Hybrid folios in crore |

| others_folios_crore | Decimal | Other-category folios in crore |

## 8. Scheme Performance

**Source:** `07_scheme_performance_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| amfi_code | Integer | Scheme identifier |

| scheme_name | Text | Scheme name |

| fund_house | Text | Mutual fund company |

| category | Text | Broad scheme category |

| plan | Text | Plan type |

| return_1yr_pct | Decimal | One-year return percentage |

| return_3yr_pct | Decimal | Three-year return percentage |

| return_5yr_pct | Decimal | Five-year return percentage |

| benchmark_3yr_pct | Decimal | Three-year benchmark return percentage |

| alpha | Decimal | Alpha metric recorded in the source |

| beta | Decimal | Beta metric recorded in the source |

| sharpe_ratio | Decimal | Sharpe ratio |

| sortino_ratio | Decimal | Sortino ratio |

| std_dev_ann_pct | Decimal | Annualised standard deviation percentage |

| max_drawdown_pct | Decimal | Maximum drawdown percentage |

| aum_crore | Decimal | Scheme AUM in crore rupees |

| expense_ratio_pct | Decimal | Expense ratio percentage |

| morningstar_rating | Numeric | Rating recorded in the source |

| risk_grade | Text | Risk grade recorded in the source |

## 9. Investor Transactions

**Source:** `08_investor_transactions_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| investor_id | Text | Investor identifier in the dataset |

| transaction_date | Date | Date of transaction |

| amfi_code | Integer | Scheme identifier |

| transaction_type | Text | SIP, Lumpsum, or Redemption |

| amount_inr | Decimal | Transaction amount in Indian rupees |

| state | Text | Investor state |

| city | Text | Investor city |

| city_tier | Text | City tier classification |

| age_group | Text | Investor age-group category |

| gender | Text | Gender value recorded in the source |

| annual_income_lakh | Decimal | Annual income in lakh rupees |

| payment_mode | Text | Transaction payment method |

| kyc_status | Text | KYC status, such as Verified or Pending |

## 10. Portfolio Holdings

**Source:** `09_portfolio_holdings_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| amfi_code | Integer | Scheme identifier |

| stock_symbol | Text | Stock ticker or symbol |

| stock_name | Text | Name of the stock holding |

| sector | Text | Sector of the holding |

| weight_pct | Decimal | Holding weight percentage |

| market_value_cr | Decimal | Market value in crore rupees |

| current_price_inr | Decimal | Current price in Indian rupees |

| portfolio_date | Date | Portfolio reporting date |

## 11. Benchmark Indices

**Source:** `10_benchmark_indices_cleaned.csv`

| Column | Data Type | Business Definition |

|---|---|---|

| date | Date | Index observation date |

| index_name | Text | Name of the benchmark index |

| close_value | Decimal | Recorded closing index value |

## 12. SQLite Database Tables

The SQLite database is `bluestock_mf.db`.

| Table | Purpose |

|---|---|

| dim_fund | Stores mutual fund scheme information |

| dim_date | Stores unique dates and calendar attributes |

| fact_nav | Stores scheme NAV observations |

| fact_transactions | Stores investor transactions |

| fact_performance | Stores scheme performance metrics |

| fact_aum | Stores fund-house AUM observations |

| fact_sip_inflows | Stores monthly SIP metrics |

| fact_category_inflows | Stores category-wise net inflows |

| fact_folio_count | Stores industry folio statistics |

| fact_portfolio_holdings | Stores portfolio holding details |

| fact_benchmarks | Stores benchmark index observations |

## 13. Data Quality Rules

- NAV values must be greater than zero.

- Transaction amounts must be greater than zero.

- Transaction types must use the accepted values SIP, Lumpsum, and Redemption.

- KYC status must use the accepted values Verified or Pending.

- Scheme expense ratios are checked against the project's expected range of 0.1% to 2.5%.

- Duplicate records and invalid dates are checked during cleaning.

- Foreign-key relationships are verified during database loading.

## 14. Tools Used

- Python

- pandas

- SQLAlchemy

- SQLite

- SQL

- Matplotlib

- Seaborn

## 15. Notes

The data types shown in this document are logical data types for interpretation and analysis. SQLite uses flexible storage classes, and pandas may infer different types when reading CSV files.

The definitions describe the fields as recorded in the project datasets. Refer to the original source documentation for formal definitions of financial metrics.

