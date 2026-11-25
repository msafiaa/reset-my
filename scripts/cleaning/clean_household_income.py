
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# ==================================================
# RESET MY - Household Income Data Cleaning
# Dataset 03
# ==================================================

sys.stdout.reconfigure(encoding="utf-8")

# 1. Define project paths

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = BASE_DIR / "data" / "raw" / "household"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

QUALITY_DIR = BASE_DIR / "docs" / "data_quality"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
QUALITY_DIR.mkdir(parents=True, exist_ok=True)

PERCENTILE_FILE = (
    RAW_DIR / "hies_malaysia_percentile.csv"
)

EXTRACTED_FILE = (
    RAW_DIR / "household_income_extracted.csv"
)

OUTPUT_GROUP = (
    OUTPUT_DIR / "household_income.csv"
)

OUTPUT_PERCENTILE = (
    OUTPUT_DIR / "household_income_percentile.csv"
)

VALIDATION_FILE = (
    QUALITY_DIR / "household_income_validation.csv"
)

YEARS = [2022, 2024]

DECILES = [
    f"D{i}" for i in range(1, 11)
]

BROAD_GROUPS = ["B40", "M40", "T20"]

GROUP_MAPPING = {
    "B1": "D1",
    "B2": "D2",
    "B3": "D3",
    "B4": "D4",
    "M1": "D5",
    "M2": "D6",
    "M3": "D7",
    "M4": "D8",
    "T1": "D9",
    "T2": "D10",
    "D1-D4": "B40",
    "D5-D8": "M40",
    "D9-D10": "T20"
}

print("=" * 60)
print("RESET MY - HOUSEHOLD INCOME DATA CLEANING")
print("=" * 60)

# ==================================================
# PART A - PERCENTILE DATA CLEANING
# ==================================================

# 2. Load raw percentile dataset

df = pd.read_csv(PERCENTILE_FILE)

print("\n1. ORIGINAL PERCENTILE DATASET")
print("Original rows:", len(df))
print("Original columns:", len(df.columns))

required = [
    "date", "percentile", "variable", "income"
]

if not set(required).issubset(df.columns):
    raise ValueError("Missing required CSV columns.")

# 3. Standardise data types

df["date"] = pd.to_datetime(
    df["date"], errors="coerce"
)

df["percentile"] = pd.to_numeric(
    df["percentile"], errors="coerce"
)

df["income"] = pd.to_numeric(
    df["income"], errors="coerce"
)

df["variable"] = (
    df["variable"].astype("string")
    .str.strip()
    .str.lower()
)

# 4. Inspect raw missing values

print("\n2. RAW MISSING VALUES")
print(df[required].isna().sum())

if df[
    ["date", "percentile", "variable"]
].isna().any().any():
    raise ValueError("Invalid percentile identifiers.")

if (
    ~df["percentile"].between(1, 100)
    | (df["percentile"] % 1 != 0)
).any():
    raise ValueError("Invalid percentile values.")

if df.duplicated(
    subset=["date", "percentile", "variable"]
).any():
    raise ValueError("Duplicate percentile keys.")

# 5. Filter analysis years

df["year"] = df["date"].dt.year.astype(int)

selected = df.loc[
    df["year"].isin(YEARS)
].copy()

print("\n3. FILTER ANALYSIS YEARS")
print("Selected years:", YEARS)
print("Remaining rows:", len(selected))

# 6. Select mean and median records

selected = selected.loc[
    selected["variable"].isin(["mean", "median"])
].copy()

print("\n4. FILTER STATISTICAL VARIABLES")
print("Selected variables: mean, median")
print("Remaining rows:", len(selected))
print("Missing income values:", selected["income"].isna().sum())

if selected["income"].isna().any():
    raise ValueError("Missing required income values.")

if not np.isfinite(selected["income"]).all():
    raise ValueError("Non-finite income values.")

if (selected["income"] <= 0).any():
    raise ValueError("Non-positive income values.")

# 7. Validate percentile-year coverage

print("\n5. PERCENTILE COVERAGE")

expected_percentiles = set(range(1, 101))

for year in YEARS:

    for variable in ["mean", "median"]:

        subset = selected.loc[
            (selected["year"] == year)
            & (selected["variable"] == variable)
        ]

        available = set(subset["percentile"])

        print(
            year, variable,
            "Records:", len(subset)
        )

        if (
            available != expected_percentiles
            or len(subset) != 100
        ):
            raise ValueError(
                f"Incomplete coverage: {year}, {variable}"
            )

# 8. Pivot percentile statistics

percentile = selected.pivot(
    index=["year", "percentile"],
    columns="variable",
    values="income"
).reset_index()

percentile.columns.name = None

percentile = percentile.rename(
    columns={
        "mean": "mean_income_rm",
        "median": "median_income_rm"
    }
)

percentile["percentile"] = (
    percentile["percentile"].astype(int)
)

# 9. Assign income deciles

percentile["income_group"] = (
    ((percentile["percentile"] - 1) // 10 + 1)
    .astype(str)
    .radd("D")
)

# 10. Assign broad household income groups

percentile["broad_income_group"] = np.select(
    [
        percentile["percentile"] <= 40,
        percentile["percentile"] <= 80
    ],
    ["B40", "M40"],
    default="T20"
)

percentile["geography"] = "Malaysia"

percentile = percentile[
    [
        "year",
        "percentile",
        "income_group",
        "broad_income_group",
        "mean_income_rm",
        "median_income_rm",
        "geography"
    ]
].sort_values(
    ["year", "percentile"]
).reset_index(drop=True)

if len(percentile) != 200:
    raise ValueError("Unexpected percentile record count.")

if percentile.isna().any().any():
    raise ValueError("Missing processed percentile values.")

if percentile.duplicated(
    subset=["year", "percentile"]
).any():
    raise ValueError("Duplicate processed percentile keys.")

print("\n6. PROCESSED PERCENTILE DATA")
print("Processed rows:", len(percentile))
print(percentile.head(10).to_string(index=False))

# ==================================================
# PART B - OFFICIAL INCOME GROUP DATA
# ==================================================

# 11. Load extracted official statistics

groups = pd.read_csv(EXTRACTED_FILE)

print("\n7. EXTRACTED INCOME GROUP DATA")
print("Extracted records:", len(groups))

required_group_columns = [
    "year",
    "income_group",
    "mean_income_rm",
    "median_income_rm",
    "source_reference"
]

if not set(required_group_columns).issubset(groups.columns):
    raise ValueError("Missing extracted data columns.")

groups["year"] = pd.to_numeric(
    groups["year"], errors="coerce"
)

groups["income_group"] = (
    groups["income_group"].astype("string")
    .str.strip()
    .str.upper()
)

for col in ["mean_income_rm", "median_income_rm"]:

    groups[col] = pd.to_numeric(
        groups[col], errors="coerce"
    )

if groups[required_group_columns].isna().any().any():
    raise ValueError("Missing extracted group values.")

if not groups["year"].isin(YEARS).all():
    raise ValueError("Unexpected survey reference year.")

groups["year"] = groups["year"].astype(int)

# 12. Standardise group labels

groups["income_group"] = (
    groups["income_group"].replace(GROUP_MAPPING)
)

groups["group_type"] = np.where(
    groups["income_group"].isin(BROAD_GROUPS),
    "bmt",
    "decile"
)

groups["geography"] = "Malaysia"

# 13. Validate group completeness

print("\n8. INCOME GROUP COVERAGE")

expected_groups = set(
    DECILES + BROAD_GROUPS
)

for year in YEARS:

    year_data = groups.loc[
        groups["year"] == year
    ]

    available = set(year_data["income_group"])

    missing = expected_groups - available
    unexpected = available - expected_groups

    print("\nYear:", year)
    print("Records:", len(year_data))
    print("Missing groups:", sorted(missing))
    print("Unexpected groups:", sorted(unexpected))

    if missing or unexpected or len(year_data) != 13:
        raise ValueError(
            f"Invalid group coverage in {year}."
        )

    print("Group coverage: PASSED")

# 14. Validate numerical data

for col in ["mean_income_rm", "median_income_rm"]:

    if not np.isfinite(groups[col]).all():
        raise ValueError(f"Non-finite values in {col}.")

    if (groups[col] <= 0).any():
        raise ValueError(f"Invalid income values in {col}.")

    if (groups[col] % 1 != 0).any():
        raise ValueError(
            f"Unexpected fractional official values: {col}"
        )

    groups[col] = groups[col].astype("int64")

if groups.duplicated(
    subset=["year", "income_group"]
).any():
    raise ValueError("Duplicate income group records.")

if len(groups) != 26:
    raise ValueError("Unexpected official group record count.")

# ==================================================
# PART C - CROSS-VALIDATION
# ==================================================

# 15. Calculate approximate group means
# from equally sized percentile groups.
#
# These are supporting estimates only.
# Official published values remain authoritative.

decile_estimates = (
    percentile.groupby(
        ["year", "income_group"],
        as_index=False
    )["mean_income_rm"].mean()
)

broad_estimates = (
    percentile.groupby(
        ["year", "broad_income_group"],
        as_index=False
    )["mean_income_rm"].mean()
    .rename(
        columns={
            "broad_income_group": "income_group"
        }
    )
)

estimated_means = pd.concat(
    [decile_estimates, broad_estimates],
    ignore_index=True
)

estimated_means = estimated_means.rename(
    columns={
        "mean_income_rm": "percentile_estimated_mean_rm"
    }
)

# 16. Compare against official group means

validation = groups[
    [
        "year",
        "income_group",
        "group_type",
        "mean_income_rm",
        "source_reference"
    ]
].merge(
    estimated_means,
    on=["year", "income_group"],
    validate="one_to_one",
    how="left"
)

validation = validation.rename(
    columns={
        "mean_income_rm": "official_mean_income_rm"
    }
)

if validation["percentile_estimated_mean_rm"].isna().any():
    raise ValueError("Missing cross-validation estimates.")

validation["difference_rm"] = (
    validation["percentile_estimated_mean_rm"]
    - validation["official_mean_income_rm"]
)

validation["difference_pct"] = (
    validation["difference_rm"]
    / validation["official_mean_income_rm"]
    * 100
)

# This is a project screening threshold,
# not an official DOSM validation standard.

REVIEW_THRESHOLD_PCT = 1.0


validation["status"] = np.where(
    validation["difference_pct"].abs()
    <= REVIEW_THRESHOLD_PCT,
    "PASS",
    "REVIEW"
)

# Document source discrepancies

validation["review_note"] = ""

# Known source-verified discrepancies for 2022

known_discrepancies = {
    "D10": (25719, 24522.70),
    "T20": (19652, 19054.05)
}

for group, values in known_discrepancies.items():

    official_mean, estimated_mean = values

    mask = (
        (validation["year"] == 2022)
        & (validation["income_group"] == group)
        & (validation["status"] == "REVIEW")
        & (validation["official_mean_income_rm"]
           == official_mean)
        & np.isclose(
            validation["percentile_estimated_mean_rm"],
            estimated_mean,
            atol=0.01,
            rtol=0
        )
    )

    validation.loc[mask, "status"] = (
        "SOURCE_DISCREPANCY"
    )

    validation.loc[mask, "review_note"] = (
        "Published DOSM value verified. "
        "Percentile estimate differs. "
        "Official group mean retained. "
        "Exact cause remains unconfirmed."
    )


validation.to_csv(
    VALIDATION_FILE,
    index=False,
    float_format="%.6f"
)

print("\n9. MEAN INCOME CROSS-VALIDATION")

print(validation.to_string(index=False))

review_count = (
    validation["status"] == "REVIEW"
).sum()

print("\nCross-validation review cases:", review_count)


discrepancy_count = (
    validation["status"] == "SOURCE_DISCREPANCY"
).sum()

print(
    "Documented source discrepancies:",
    discrepancy_count
)

# Do not replace published group means with
# percentile-based estimates.
#
# Differences above the threshold require review.

if review_count > 0:
    raise ValueError(
        "Mean income cross-validation requires review. "
        "Check household_income_validation.csv."
    )

# 17. Check median ordering across deciles

print("\n10. MEDIAN INCOME ORDERING")

for year in YEARS:

    decile_data = (
        groups.loc[
            (groups["year"] == year)
            & (groups["group_type"] == "decile")
        ]
        .set_index("income_group")
        .loc[DECILES]
    )

    if not decile_data[
        "median_income_rm"
    ].is_monotonic_increasing:
        raise ValueError(
            f"Unexpected median ordering in {year}."
        )

    print(year, "Median ordering: PASSED")

# ==================================================
# PART D - FINAL EXPORT
# ==================================================

# 18. Sort income groups

group_order = {
    name: index
    for index, name in enumerate(
        BROAD_GROUPS + DECILES
    )
}

groups["_sort_order"] = (
    groups["income_group"].map(group_order)
)

groups = (
    groups.sort_values(
        ["year", "_sort_order"]
    )
    .drop(columns="_sort_order")
    .reset_index(drop=True)
)

processed = groups[
    [
        "year",
        "income_group",
        "mean_income_rm",
        "median_income_rm",
        "group_type",
        "geography"
    ]
].copy()

if processed.isna().any().any():
    raise ValueError("Missing final group data.")

# 19. Export processed datasets

processed.to_csv(
    OUTPUT_GROUP,
    index=False
)

percentile.to_csv(
    OUTPUT_PERCENTILE,
    index=False
)

# 20. Final dataset preview

print("\n11. FINAL HOUSEHOLD INCOME DATASET")

print(processed.to_string(index=False))

# 21. Cleaning summary

print("\n12. CLEANING SUMMARY")

print("Original percentile records:", len(df))

print("Original missing income values:",
      df["income"].isna().sum())

print("Selected mean and median records:",
      len(selected))

print("Processed percentile records:",
      len(percentile))

print("Official income group records:",
      len(processed))

print("Final group columns:",
      len(processed.columns))

print("Final group missing values:",
      processed.isna().sum().sum())

print("Final percentile missing values:",
      percentile.isna().sum().sum())

print("Final group duplicate keys:",
      processed.duplicated(
          subset=["year", "income_group"]
      ).sum())

print("Income group coverage: 26/26")

print("Cross-validation review cases:",
      review_count)

print("Income unit: RM per household per month")

print("\nMain dataset:", OUTPUT_GROUP)

print("Supporting dataset:", OUTPUT_PERCENTILE)

print("Validation file:", VALIDATION_FILE)

print("\n" + "=" * 60)
print("HOUSEHOLD INCOME DATA CLEANING COMPLETED")

print("STRUCTURAL VALIDATION PASSED")

print(
    "Mean cross-validation passed:",
    (validation["status"] == "PASS").sum()
)

print(
    "Documented source discrepancies:",
    discrepancy_count
)

print(
    "Outstanding unexpected review cases:",
    review_count
)

print(
    "EXPORT COMPLETED WITH DOCUMENTED LIMITATIONS"
)

print("=" * 60)
