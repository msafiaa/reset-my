
import pandas as pd
from pathlib import Path
import sys

# ==================================================
# RESET MY - Population Data Cleaning
# Dataset 01
# ==================================================

sys.stdout.reconfigure(encoding="utf-8")

# 1. Define project paths

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR / "data" / "raw" / "population"
    / "population_malaysia.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "population.csv"
)

VALIDATION_FILE = (
    BASE_DIR / "docs" / "data_quality"
    / "population_validation.csv"
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
VALIDATION_FILE.parent.mkdir(parents=True, exist_ok=True)

YEARS = list(range(2021, 2026))

print("=" * 60)
print("RESET MY - POPULATION DATA CLEANING")
print("=" * 60)

# 2. Load original dataset

df = pd.read_csv(INPUT_FILE)

print("\n1. ORIGINAL DATASET")
print("Original rows:", len(df))
print("Original columns:", len(df.columns))

# 3. Validate required columns

required_columns = [
    "date", "sex", "age",
    "ethnicity", "population"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

# 4. Standardise data types

df["date"] = pd.to_datetime(
    df["date"], errors="coerce"
)

df["population"] = pd.to_numeric(
    df["population"], errors="coerce"
)

for col in ["sex", "age", "ethnicity"]:
    df[col] = (
        df[col].astype("string")
        .str.strip()
        .str.lower()
    )

# 5. Check invalid values

print("\n2. INITIAL QUALITY CHECK")

print("Missing values:")
print(df[required_columns].isna().sum())

key_columns = [
    "date", "sex", "age", "ethnicity"
]

duplicate_keys = df.duplicated(
    subset=key_columns
).sum()

print("Duplicate keys:", duplicate_keys)

if df[required_columns].isna().any().any():
    raise ValueError("Missing or invalid values detected.")

if duplicate_keys > 0:
    raise ValueError("Duplicate logical keys detected.")

if (df["population"] < 0).any():
    raise ValueError("Negative population detected.")

# 6. Extract reference year

df["year"] = df["date"].dt.year.astype(int)

# 7. Filter analysis period

df_period = df.loc[
    df["year"].isin(YEARS)
].copy()

print("\n3. FILTER ANALYSIS PERIOD")
print("Selected years:", YEARS)
print("Remaining rows:", len(df_period))

# 8. Filter combined sex records

df_sex = df_period.loc[
    df_period["sex"] == "both"
].copy()

print("\n4. FILTER SEX")
print("Selected category: both")
print("Remaining rows:", len(df_sex))

# 9. Filter overall ethnicity

df_selected = df_sex.loc[
    df_sex["ethnicity"] == "overall"
].copy()

print("\n5. FILTER ETHNICITY")
print("Selected category: overall")
print("Remaining rows:", len(df_selected))

# 10. Separate national aggregate totals

national_totals = df_selected.loc[
    df_selected["age"] == "overall",
    ["year", "population"]
].copy()

national_totals = national_totals.rename(
    columns={
        "population": "official_total_thousand"
    }
)

if (
    len(national_totals) != len(YEARS)
    or national_totals["year"].duplicated().any()
    or set(national_totals["year"]) != set(YEARS)
):
    raise ValueError(
        "Missing or duplicated national totals."
    )

# 11. Exclude aggregate age records

df_age = df_selected.loc[
    df_selected["age"] != "overall"
].copy()

# 12. Validate age classifications

print("\n6. AGE CLASSIFICATIONS BY YEAR")

validated_frames = []

base_age_groups = [
    f"{age}-{age + 4}"
    for age in range(0, 70, 5)
]

# Accept only complete, non-overlapping schemes.

valid_age_schemes = [
    base_age_groups + ["70+"],

    base_age_groups + [
        "70-74", "75-79", "80+"
    ],

    base_age_groups + [
        "70-74", "75-79", "80-84", "85+"
    ]
]

for year in YEARS:

    year_data = df_age.loc[
        df_age["year"] == year
    ].copy()

    available_ages = set(year_data["age"])

    print(f"\nYear: {year}")
    print("Available age groups:", sorted(available_ages))

    if year_data["age"].duplicated().any():
        raise ValueError(
            f"Duplicate age groups in {year}."
        )

    matched_schemes = [
        scheme for scheme in valid_age_schemes
        if available_ages == set(scheme)
    ]

    if len(matched_schemes) != 1:
        raise ValueError(
            f"Unexpected or overlapping age groups "
            f"in {year}: {sorted(available_ages)}"
        )

    print("Age coverage: PASSED")

    validated_frames.append(year_data)

df_age = pd.concat(
    validated_frames,
    ignore_index=True
)

# 13. Define demographic groups

def classify_age(age_group):

    lower_age = int(
        age_group.replace("+", "").split("-")[0]
    )

    if lower_age <= 14:
        return "Children (0-14)"

    elif lower_age <= 64:
        return "Working Age (15-64)"

    else:
        return "Elderly (65+)"


df_age["demographic_group"] = (
    df_age["age"].apply(classify_age)
)

print("\n7. DEMOGRAPHIC CLASSIFICATION")

print(
    df_age[
        ["age", "demographic_group"]
    ].drop_duplicates().to_string(index=False)
)

# 14. Aggregate population

processed = (
    df_age.groupby(
        ["year", "demographic_group"],
        as_index=False
    )["population"].sum()
)

print("\n8. AGGREGATED DATASET")
print("Aggregated rows:", len(processed))

# 15. Convert thousands to persons

processed["population"] = (
    processed["population"] * 1000
).round().astype("int64")

# 16. Sort final dataset

group_order = {
    "Children (0-14)": 1,
    "Working Age (15-64)": 2,
    "Elderly (65+)": 3
}

processed["_sort_order"] = (
    processed["demographic_group"]
    .map(group_order)
)

processed = (
    processed.sort_values(
        ["year", "_sort_order"]
    )
    .drop(columns="_sort_order")
    .reset_index(drop=True)
)

# 17. Validate final record count

print("\n9. FINAL STRUCTURAL VALIDATION")

expected_rows = len(YEARS) * 3

print("Expected rows:", expected_rows)
print("Actual rows:", len(processed))

if len(processed) != expected_rows:
    raise ValueError("Unexpected final record count.")

if processed.isna().any().any():
    raise ValueError("Missing values in processed data.")

if processed.duplicated(
    subset=["year", "demographic_group"]
).any():
    raise ValueError("Duplicate processed records.")

if (processed["population"] <= 0).any():
    raise ValueError("Invalid processed population.")

# 18. Reconcile with official national totals

validation = (
    processed.groupby(
        "year", as_index=False
    )["population"].sum()
)

validation = validation.rename(
    columns={
        "population": "calculated_total"
    }
)

national_totals["official_total"] = (
    national_totals["official_total_thousand"]
    * 1000
).round().astype("int64")

validation = validation.merge(
    national_totals[
        ["year", "official_total"]
    ],
    on="year",
    validate="one_to_one"
)

validation["difference"] = (
    validation["calculated_total"]
    - validation["official_total"]
)

validation["difference_pct"] = (
    validation["difference"]
    / validation["official_total"] * 100
)

# Calculate rounding tolerance.
# Source data is expressed to 0.1 thousand.
# Maximum rounding difference per value: 50 persons.

age_counts = df_age.groupby("year").size()

validation["age_group_count"] = (
    validation["year"].map(age_counts)
)

validation["rounding_tolerance"] = (
    validation["age_group_count"] + 1
) * 50

validation["status"] = (
    validation["difference"].abs()
    <= validation["rounding_tolerance"]
).map({
    True: "PASS",
    False: "FAIL"
})

print("\n10. POPULATION RECONCILIATION")

print(validation.to_string(index=False))

# Save validation evidence before checking status

validation.to_csv(
    VALIDATION_FILE,
    index=False
)

if (validation["status"] == "FAIL").any():
    raise ValueError(
        "Population reconciliation failed. "
        "Review population_validation.csv."
    )

# 19. Export final cleaned dataset

processed = processed[
    ["year", "demographic_group", "population"]
]

processed.to_csv(
    OUTPUT_FILE,
    index=False
)

# 20. Final cleaning summary

print("\n11. FINAL PROCESSED DATASET")
print(processed.to_string(index=False))

print("\n12. CLEANING SUMMARY")

print("Original rows:", len(df))
print("Rows after year filtering:", len(df_period))
print("Rows after sex filtering:", len(df_sex))
print("Rows after ethnicity filtering:", len(df_selected))
print("Detailed age records:", len(df_age))
print("Final processed rows:", len(processed))

print("Final missing values:",
      processed.isna().sum().sum())

print("Final duplicate records:",
      processed.duplicated().sum())

print("Measurement unit: Persons")

print("\nProcessed file:", OUTPUT_FILE)
print("Validation file:", VALIDATION_FILE)

print("\n" + "=" * 60)
print("POPULATION DATA CLEANING COMPLETED")
print("ALL VALIDATION CHECKS PASSED")
print("=" * 60)
