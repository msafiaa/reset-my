
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# ==================================================
# RESET MY - Employment Income Data Cleaning
# Dataset 02
# ==================================================

sys.stdout.reconfigure(encoding="utf-8")

# 1. Define project paths

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR / "data" / "raw" / "employment"
    / "wages_occupation.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "employment_income.csv"
)

VALIDATION_FILE = (
    BASE_DIR / "docs" / "data_quality"
    / "employment_validation.csv"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
VALIDATION_FILE.parent.mkdir(parents=True, exist_ok=True)

YEARS = list(range(2021, 2026))

# 2. Define official occupation mapping

OCCUPATION_MAPPING = {
    "managers":
        "Managers",

    "professionals":
        "Professionals",

    "technicians":
        "Technicians and Associate Professionals",

    "clerical":
        "Clerical Support Workers",

    "service_sales":
        "Service and Sales Workers",

    "agriculture":
        "Skilled Agricultural, Forestry, Livestock and Fishery Workers",

    "craft":
        "Craft and Related Trades Workers",

    "operators":
        "Plant and Machine Operators and Assemblers",

    "elementary":
        "Elementary Occupations"
}

print("=" * 60)
print("RESET MY - EMPLOYMENT INCOME DATA CLEANING")
print("=" * 60)

# 3. Load raw dataset

df = pd.read_csv(INPUT_FILE)

print("\n1. ORIGINAL DATASET")
print("Original rows:", len(df))
print("Original columns:", len(df.columns))

# 4. Validate required columns

required_columns = [
    "date",
    "sex",
    "occupation",
    "recipients",
    "wages_median",
    "wages_mean"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

# 5. Standardise data types

df["date"] = pd.to_datetime(
    df["date"], errors="coerce"
)

for col in ["sex", "occupation"]:
    df[col] = (
        df[col].astype("string")
        .str.strip()
        .str.lower()
    )

numeric_columns = [
    "recipients",
    "wages_median",
    "wages_mean"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

# 6. Initial data quality checks

print("\n2. INITIAL QUALITY CHECK")

print("Missing values:")
print(df[required_columns].isna().sum())

key_columns = [
    "date", "sex", "occupation"
]

duplicate_keys = df.duplicated(
    subset=key_columns
).sum()

print("Duplicate logical keys:", duplicate_keys)

if df[required_columns].isna().any().any():
    raise ValueError(
        "Missing or invalid values detected."
    )

if duplicate_keys > 0:
    raise ValueError(
        "Duplicate logical keys detected."
    )

for col in numeric_columns:

    if not np.isfinite(df[col]).all():
        raise ValueError(
            f"Non-finite numerical values in {col}."
        )

    if (df[col] <= 0).any():
        raise ValueError(
            f"Non-positive values detected in {col}."
        )

# 7. Extract reference year

df["year"] = df["date"].dt.year.astype(int)

# 8. Filter analysis period

df_period = df.loc[
    df["year"].isin(YEARS)
].copy()

print("\n3. FILTER ANALYSIS PERIOD")
print("Selected years:", YEARS)
print("Remaining rows:", len(df_period))

# 9. Filter both sexes

df_sex = df_period.loc[
    df_period["sex"] == "both"
].copy()

print("\n4. FILTER SEX")
print("Selected category: both")
print("Remaining rows:", len(df_sex))

# 10. Separate national overall records

national_totals = df_sex.loc[
    df_sex["occupation"] == "overall",
    ["year", "recipients"]
].copy()

national_totals = national_totals.rename(
    columns={
        "recipients": "official_recipients_thousand"
    }
)

if (
    len(national_totals) != len(YEARS)
    or national_totals["year"].duplicated().any()
    or set(national_totals["year"]) != set(YEARS)
):
    raise ValueError(
        "Missing or duplicated overall records."
    )

# 11. Exclude overall occupation

df_occupation = df_sex.loc[
    df_sex["occupation"] != "overall"
].copy()

print("\n5. FILTER OCCUPATION")
print("Excluded category: overall")
print("Remaining rows:", len(df_occupation))

# 12. Validate occupation coverage

print("\n6. OCCUPATION COVERAGE CHECK")

expected_occupations = set(
    OCCUPATION_MAPPING.keys()
)

for year in YEARS:

    year_data = df_occupation.loc[
        df_occupation["year"] == year
    ]

    actual_occupations = set(
        year_data["occupation"]
    )

    missing = (
        expected_occupations - actual_occupations
    )

    unexpected = (
        actual_occupations - expected_occupations
    )

    print(f"\nYear: {year}")
    print("Occupation records:", len(year_data))
    print("Missing occupations:", sorted(missing))
    print("Unexpected occupations:", sorted(unexpected))

    if missing or unexpected:
        raise ValueError(
            f"Invalid occupation coverage in {year}."
        )

    if year_data["occupation"].duplicated().any():
        raise ValueError(
            f"Duplicate occupation records in {year}."
        )

    print("Occupation coverage: PASSED")

# 13. Standardise occupation names

df_occupation["occupation"] = (
    df_occupation["occupation"]
    .map(OCCUPATION_MAPPING)
)

# 14. Rename columns

processed = df_occupation.rename(
    columns={
        "wages_median": "median_salary_rm",
        "wages_mean": "mean_salary_rm",
        "recipients": "wage_recipients"
    }
).copy()

# 15. Convert wage recipients to persons

processed["wage_recipients"] = (
    processed["wage_recipients"] * 1000
).round().astype("int64")

# 16. Validate salary precision and data types

for col in [
    "median_salary_rm",
    "mean_salary_rm"
]:

    if (processed[col] % 1 != 0).any():
        raise ValueError(
            f"Unexpected non-integer salaries in {col}."
        )

    processed[col] = processed[col].astype("int64")

# 17. Select final columns

processed = processed[
    [
        "year",
        "occupation",
        "median_salary_rm",
        "mean_salary_rm",
        "wage_recipients"
    ]
]

# 18. Sort processed dataset

occupation_order = {
    name: index
    for index, name in enumerate(
        OCCUPATION_MAPPING.values(), start=1
    )
}

processed["_sort_order"] = (
    processed["occupation"]
    .map(occupation_order)
)

processed = (
    processed.sort_values(
        ["year", "_sort_order"]
    )
    .drop(columns="_sort_order")
    .reset_index(drop=True)
)

# 19. Final structural validation

print("\n7. FINAL STRUCTURAL VALIDATION")

expected_rows = (
    len(YEARS) * len(OCCUPATION_MAPPING)
)

print("Expected rows:", expected_rows)
print("Actual rows:", len(processed))

if len(processed) != expected_rows:
    raise ValueError(
        "Unexpected processed record count."
    )

if processed.isna().any().any():
    raise ValueError(
        "Missing values in processed data."
    )

if processed.duplicated(
    subset=["year", "occupation"]
).any():
    raise ValueError(
        "Duplicate processed logical keys."
    )

for col in [
    "median_salary_rm",
    "mean_salary_rm",
    "wage_recipients"
]:

    if (processed[col] <= 0).any():
        raise ValueError(
            f"Invalid processed values in {col}."
        )

print("Structural validation: PASSED")

# 20. Validate annual wage recipient totals

print("\n8. WAGE RECIPIENT RECONCILIATION")

validation = (
    processed.groupby("year", as_index=False)
    ["wage_recipients"].sum()
    .rename(
        columns={
            "wage_recipients": "calculated_recipients"
        }
    )
)

national_totals["official_recipients"] = (
    national_totals["official_recipients_thousand"]
    * 1000
).round().astype("int64")

validation = validation.merge(
    national_totals[
        ["year", "official_recipients"]
    ],
    on="year",
    validate="one_to_one"
)

validation["difference"] = (
    validation["calculated_recipients"]
    - validation["official_recipients"]
)

validation["difference_pct"] = (
    validation["difference"]
    / validation["official_recipients"] * 100
)

# Published recipient counts are rounded
# to 0.1 thousand persons.
#
# Maximum assumed rounding deviation:
# 50 persons per published value.

occupation_counts = (
    processed.groupby("year").size()
)

validation["occupation_count"] = (
    validation["year"].map(occupation_counts)
)

validation["rounding_tolerance"] = (
    validation["occupation_count"] + 1
) * 50

validation["status"] = (
    validation["difference"].abs()
    <= validation["rounding_tolerance"]
).map({
    True: "PASS",
    False: "REVIEW"
})

print(validation.to_string(index=False))

# 21. Save validation evidence

validation.to_csv(
    VALIDATION_FILE,
    index=False
)

if (validation["status"] == "REVIEW").any():
    raise ValueError(
        "Recipient reconciliation requires review. "
        "Check employment_validation.csv."
    )

# 22. Display occupation coverage matrix

print("\n9. FINAL OCCUPATION COVERAGE")

coverage_table = pd.crosstab(
    processed["occupation"],
    processed["year"]
)

print(coverage_table.to_string())

# 23. Display latest salary statistics

print("\n10. SALARY STATISTICS FOR 2025")

latest = processed.loc[
    processed["year"] == 2025
].sort_values(
    "median_salary_rm",
    ascending=False
)

print(
    latest[
        [
            "occupation",
            "median_salary_rm",
            "mean_salary_rm",
            "wage_recipients"
        ]
    ].to_string(index=False)
)

# 24. Export final dataset

processed.to_csv(
    OUTPUT_FILE,
    index=False
)

# 25. Display processed dataset

print("\n11. FINAL PROCESSED DATASET")
print(processed.to_string(index=False))

# 26. Final cleaning summary

print("\n12. CLEANING SUMMARY")

print("Original rows:", len(df))
print("Rows after year filtering:", len(df_period))
print("Rows after sex filtering:", len(df_sex))
print("Rows after occupation filtering:",
      len(df_occupation))

print("Final processed rows:", len(processed))
print("Final processed columns:", len(processed.columns))

print("Final missing values:",
      processed.isna().sum().sum())

print("Final duplicate logical keys:",
      processed.duplicated(
          subset=["year", "occupation"]
      ).sum())

print("Reference years:",
      sorted(processed["year"].unique()))

print("Occupation categories:",
      processed["occupation"].nunique())

print("Salary unit: RM per month")
print("Wage recipient unit: Persons")

print("\nProcessed file:", OUTPUT_FILE)
print("Validation file:", VALIDATION_FILE)

print("\n" + "=" * 60)
print("EMPLOYMENT INCOME DATA CLEANING COMPLETED")
print("ALL VALIDATION CHECKS PASSED")
print("=" * 60)
