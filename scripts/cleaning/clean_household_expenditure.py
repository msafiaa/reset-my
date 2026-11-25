
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# ==================================================
# RESET MY - Household Expenditure Data Cleaning
# Dataset 04
# ==================================================

sys.stdout.reconfigure(encoding="utf-8")

# 1. Define project paths

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR / "data" / "raw" / "household"
    / "household_expenditure_extracted.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "household_expenditure.csv"
)

VALIDATION_FILE = (
    BASE_DIR / "docs" / "data_quality"
    / "household_expenditure_validation.csv"
)

TOTALS_FILE = (
    BASE_DIR / "data" / "reference"
    / "household_expenditure_official_totals.csv"
)

for path in [
    OUTPUT_FILE,
    VALIDATION_FILE,
    TOTALS_FILE
]:
    path.parent.mkdir(
        parents=True, exist_ok=True
    )

YEARS = [2022, 2024]

DECILES = [
    f"D{i}" for i in range(1, 11)
]

VALUE_COLUMNS = ["Total"] + DECILES

# 2. Define expenditure category mapping

CATEGORY_MAPPING = {
    "01": "Food and Beverages",

    "02": "Alcoholic Beverages and Tobacco",

    "03": "Clothing and Footwear",

    "04": "Housing, Water, Electricity, Gas and Other Fuels",

    "05": "Furnishings, Household Equipment and Routine Household Maintenance",

    "06": "Health",

    "07": "Transport",

    "08": "Information and Communication",

    "09": "Recreation, Sport and Culture",

    "10": "Education Services",

    "11": "Restaurants and Accommodation Services",

    "12": "Insurance and Financial Services",

    "13": "Personal Care, Social Protection and Miscellaneous Goods and Services"
}

SOURCE_MAPPING = {
    2022: "DOSM 2022 Table 3.14, printed p.135, PDF p.149",
    2024: "DOSM 2024 Table 3.14, printed p.127, PDF p.143"
}

print("=" * 60)
print("RESET MY - HOUSEHOLD EXPENDITURE DATA CLEANING")
print("=" * 60)

# 3. Load extracted dataset

# Read category codes as strings
# to preserve leading zeros.

df = pd.read_csv(
    INPUT_FILE,
    dtype={"category_code": "string"}
)

print("\n1. EXTRACTED DATASET")
print("Original rows:", len(df))
print("Original columns:", len(df.columns))

# 4. Validate required columns

required_columns = [
    "year",
    "category_code"
] + VALUE_COLUMNS

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

# 5. Standardise data types

df["year"] = pd.to_numeric(
    df["year"], errors="coerce"
)

df["category_code"] = (
    df["category_code"]
    .str.strip()
    .str.upper()
    .str.zfill(2)
)

for col in VALUE_COLUMNS:

    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

# 6. Initial quality checks

print("\n2. INITIAL QUALITY CHECK")
print("Missing values:")
print(df[required_columns].isna().sum())

if df[required_columns].isna().any().any():
    raise ValueError(
        "Missing or invalid extracted values."
    )

if not df["year"].isin(YEARS).all():
    raise ValueError(
        "Unexpected survey reference year."
    )

df["year"] = df["year"].astype(int)

duplicate_keys = df.duplicated(
    subset=["year", "category_code"]
).sum()

print("Duplicate logical keys:", duplicate_keys)

if duplicate_keys > 0:
    raise ValueError(
        "Duplicate expenditure category records."
    )

for col in VALUE_COLUMNS:

    if not np.isfinite(df[col]).all():
        raise ValueError(
            f"Non-finite values in {col}."
        )

    if (df[col] <= 0).any():
        raise ValueError(
            f"Unexpected non-positive values in {col}."
        )

    if (df[col] % 1 != 0).any():
        raise ValueError(
            f"Unexpected fractional values in {col}."
        )

    df[col] = df[col].astype("int64")

# 7. Validate extracted category coverage

print("\n3. EXTRACTED CATEGORY COVERAGE")

expected_codes = (
    set(CATEGORY_MAPPING.keys()) | {"TOTAL"}
)

for year in YEARS:

    year_data = df.loc[
        df["year"] == year
    ]

    actual_codes = set(
        year_data["category_code"]
    )

    missing = expected_codes - actual_codes
    unexpected = actual_codes - expected_codes

    print("\nYear:", year)
    print("Records:", len(year_data))
    print("Missing categories:", sorted(missing))
    print("Unexpected categories:", sorted(unexpected))

    if (
        missing
        or unexpected
        or len(year_data) != 14
    ):
        raise ValueError(
            f"Invalid category coverage in {year}."
        )

    print("Category coverage: PASSED")

# 8. Separate official total rows

official_totals = df.loc[
    df["category_code"] == "TOTAL"
].copy()

categories = df.loc[
    df["category_code"] != "TOTAL"
].copy()

print("\n4. SEPARATE AGGREGATE RECORDS")
print("Official total rows:", len(official_totals))
print("Main category rows:", len(categories))

if len(official_totals) != 2:
    raise ValueError(
        "Unexpected official total count."
    )

if len(categories) != 26:
    raise ValueError(
        "Unexpected main category count."
    )

# 9. Standardise category names

categories["expenditure_category"] = (
    categories["category_code"]
    .map(CATEGORY_MAPPING)
)

if categories[
    "expenditure_category"
].isna().any():
    raise ValueError(
        "Unmapped expenditure category."
    )

# 10. Convert wide format to long format

processed = categories.melt(
    id_vars=[
        "year",
        "category_code",
        "expenditure_category"
    ],
    value_vars=DECILES,
    var_name="income_group",
    value_name="expenditure_amount_rm"
)

processed["geography"] = "Malaysia"

print("\n5. WIDE-TO-LONG TRANSFORMATION")
print("Category rows before melt:", len(categories))
print("Rows after melt:", len(processed))

# 11. Validate final record count

expected_rows = (
    len(YEARS)
    * len(DECILES)
    * len(CATEGORY_MAPPING)
)

print("\n6. FINAL STRUCTURAL VALIDATION")
print("Expected rows:", expected_rows)
print("Actual rows:", len(processed))

if len(processed) != expected_rows:
    raise ValueError(
        "Unexpected processed record count."
    )

if processed.isna().any().any():
    raise ValueError(
        "Missing processed expenditure values."
    )

key_columns = [
    "year",
    "income_group",
    "category_code",
    "geography"
]

if processed.duplicated(
    subset=key_columns
).any():
    raise ValueError(
        "Duplicate processed logical keys."
    )

if (
    processed["expenditure_amount_rm"] <= 0
).any():
    raise ValueError(
        "Invalid processed expenditure values."
    )

print("Structural validation: PASSED")

# 12. Validate category coverage
# for every income decile and survey year.

print("\n7. DECILE CATEGORY COVERAGE")

for year in YEARS:

    for group in DECILES:

        subset = processed.loc[
            (processed["year"] == year)
            & (processed["income_group"] == group)
        ]

        available_codes = set(
            subset["category_code"]
        )

        if (
            len(subset) != 13
            or available_codes
            != set(CATEGORY_MAPPING.keys())
        ):
            raise ValueError(
                f"Incomplete coverage: {year}, {group}"
            )

        print(
            year,
            group,
            "13/13 categories - PASS"
        )

# ==================================================
# PART B - EXPENDITURE RECONCILIATION
# ==================================================

# 13. Calculate sums across the 13 categories,
# including national category means.

calculated_totals = (
    categories.groupby(
        "year", as_index=False
    )[VALUE_COLUMNS].sum()
)

calculated_long = calculated_totals.melt(
    id_vars=["year"],
    value_vars=VALUE_COLUMNS,
    var_name="income_group",
    value_name="calculated_total_rm"
)

official_long = official_totals.melt(
    id_vars=["year"],
    value_vars=VALUE_COLUMNS,
    var_name="income_group",
    value_name="official_total_rm"
)

# 14. Compare calculated and published totals

validation = calculated_long.merge(
    official_long,
    on=["year", "income_group"],
    validate="one_to_one",
    how="outer",
    indicator=True
)

if (
    len(validation) != 22
    or (validation["_merge"] != "both").any()
):
    raise ValueError(
        "Incomplete total reconciliation."
    )

validation = validation.drop(
    columns="_merge"
)

validation["difference_rm"] = (
    validation["calculated_total_rm"]
    - validation["official_total_rm"]
)

validation["difference_pct"] = (
    validation["difference_rm"]
    / validation["official_total_rm"]
    * 100
)

# 15. Calculate rounding tolerance
#
# Assuming each published amount is
# rounded to the nearest RM1:
#
# 13 category values + 1 official total
# Maximum rounding error per value = RM0.50
#
# Total rounding tolerance = RM7

ROUNDING_TOLERANCE_RM = (
    len(CATEGORY_MAPPING) + 1
) * 0.5

validation["rounding_tolerance_rm"] = (
    ROUNDING_TOLERANCE_RM
)

validation["status"] = np.where(
    validation["difference_rm"].abs()
    <= ROUNDING_TOLERANCE_RM,
    "PASS",
    "REVIEW"
)

validation["source_reference"] = (
    validation["year"].map(SOURCE_MAPPING)
)

group_order = {
    name: index
    for index, name in enumerate(
        VALUE_COLUMNS
    )
}

validation["_sort_order"] = (
    validation["income_group"]
    .map(group_order)
)

validation = (
    validation.sort_values(
        ["year", "_sort_order"]
    )
    .drop(columns="_sort_order")
    .reset_index(drop=True)
)

print("\n8. EXPENDITURE RECONCILIATION")
print(validation.to_string(index=False))

# 16. Save validation evidence

validation.to_csv(
    VALIDATION_FILE,
    index=False,
    float_format="%.6f"
)

review_count = (
    validation["status"] == "REVIEW"
).sum()

print("\nReconciliation checks:", len(validation))

print(
    "Passed:",
    (validation["status"] == "PASS").sum()
)

print("Review cases:", review_count)

if review_count > 0:
    raise ValueError(
        "Expenditure reconciliation requires review. "
        "Check household_expenditure_validation.csv."
    )

# ==================================================
# PART C - FINAL EXPORT
# ==================================================

# 17. Sort and select final columns

processed["_decile_order"] = (
    processed["income_group"]
    .str.replace("D", "", regex=False)
    .astype(int)
)

processed = (
    processed.sort_values(
        [
            "year",
            "_decile_order",
            "category_code"
        ]
    )
    .reset_index(drop=True)
)

processed = processed[
    [
        "year",
        "expenditure_category",
        "income_group",
        "expenditure_amount_rm",
        "category_code",
        "geography"
    ]
].copy()

# 18. Export main processed dataset

processed.to_csv(
    OUTPUT_FILE,
    index=False
)

# 19. Export official totals separately
# for reference and future analysis.

reference_totals = official_long.copy()

reference_totals["geography"] = "Malaysia"

reference_totals["population_coverage"] = (
    "Malaysian citizen households"
)

reference_totals["source_reference"] = (
    reference_totals["year"]
    .map(SOURCE_MAPPING)
)

reference_totals.to_csv(
    TOTALS_FILE,
    index=False
)

# 20. Display processed data preview

print("\n9. FINAL DATASET PREVIEW")
print(processed.head(26).to_string(index=False))

# 21. Display official monthly expenditure

print("\n10. OFFICIAL MONTHLY EXPENDITURE TOTALS")

print(
    official_long.pivot(
        index="income_group",
        columns="year",
        values="official_total_rm"
    )
    .reindex(VALUE_COLUMNS)
    .to_string()
)

# 22. Display national category means

national_summary = categories.pivot(
    index="expenditure_category",
    columns="year",
    values="Total"
)

print("\n11. NATIONAL CATEGORY MEANS")
print(national_summary.to_string())

# 23. Final cleaning summary

print("\n12. CLEANING SUMMARY")

print("Extracted rows:", len(df))
print("Extracted columns:", len(required_columns))

print("Main category rows:", len(categories))

print("Final processed rows:", len(processed))
print("Final processed columns:", len(processed.columns))

print("Final missing values:",
      processed.isna().sum().sum())

print("Final duplicate logical keys:",
      processed.duplicated(
          subset=key_columns
      ).sum())

print("Survey years:", YEARS)

print("Expenditure categories:",
      processed["category_code"].nunique())

print("Income deciles:",
      processed["income_group"].nunique())

print("Reconciliation passed:",
      (validation["status"] == "PASS").sum())

print("Maximum absolute difference (RM):",
      validation["difference_rm"].abs().max())

print("Outstanding review cases:", review_count)

print("Measurement unit: RM per household per month")

print(
    "Population coverage: Malaysian citizen households"
)

print("\nProcessed file:", OUTPUT_FILE)

print("Validation file:", VALIDATION_FILE)

print("Official totals reference:", TOTALS_FILE)

print("\n" + "=" * 60)

print("HOUSEHOLD EXPENDITURE DATA CLEANING COMPLETED")

print("ALL SCRIPT-BASED VALIDATION CHECKS PASSED")

print("=" * 60)
