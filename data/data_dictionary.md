
# RESET MY - Processed Data Dictionary

## Dataset 01: Population

### File Information

- File name: population.csv
- File path: data/processed/population.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Reference period: 2021-2025
- Records: 15
- Columns: 3
- Frequency: Annual
- Geography: Malaysia
- Granularity: Year and demographic group

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Population reference year |
| demographic_group | String | Category | Standardised population age group |
| population | Integer | Persons | Estimated population for the selected group and year |

### Allowed Values

year:
- 2021
- 2022
- 2023
- 2024
- 2025

demographic_group:
- Children (0-14)
- Working Age (15-64)
- Elderly (65+)

population:
- Positive integer
- No missing values

### Composite Primary Key

year + demographic_group

### Transformation

Original detailed age groups were aggregated
into three demographic groups after filtering
combined-sex and overall ethnicity records.

Population values were converted from
thousands of persons into persons.

### Aggregation Rules

Population may be summed across demographic
groups within the same reference year.

Population should not be summed across
multiple years to represent the population
at a single point in time.

### Validation

All five annual calculated population totals
passed reconciliation against the official
national population totals.

### Limitations

The dataset does not represent flood-affected
population or actual employment counts.

Population values remain estimates and are
subject to source rounding.


---

## Dataset 02: Employment Income

### File Information

- File name: employment_income.csv
- File path: data/processed/employment_income.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Reference period: 2021-2025
- Records: 45
- Columns: 5
- Frequency: Annual
- Geography: Malaysia
- Population coverage: Malaysian citizen employees
- Granularity: Year and occupation

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Salary reference year |
| occupation | String | Category | Standardised occupational classification |
| median_salary_rm | Integer | RM/month | Median monthly salary |
| mean_salary_rm | Integer | RM/month | Mean monthly salary |
| wage_recipients | Integer | Persons | Estimated number of wage recipients |

### Allowed Values

year:
- 2021
- 2022
- 2023
- 2024
- 2025

occupation:
- Managers
- Professionals
- Technicians and Associate Professionals
- Clerical Support Workers
- Service and Sales Workers
- Skilled Agricultural, Forestry, Livestock and Fishery Workers
- Craft and Related Trades Workers
- Plant and Machine Operators and Assemblers
- Elementary Occupations

Numerical variables:
- Positive integers
- No missing values

### Composite Primary Key

year + occupation

### Transformation

Combined-sex records were selected to prevent
overlapping sex classifications.

Overall occupational records were separated
for validation.

Nine individual occupational categories were
retained and standardised.

Wage recipient counts were converted from
thousands of persons into persons.

Salary values remain in their original
published unit of RM per month.

### Aggregation Rules

Wage recipients may be summed across
non-overlapping occupations within the
same reference year.

Wage recipients should not be summed
across multiple years as a count of
unique individuals.

Median salaries must not be summed
or averaged to estimate national medians.

An approximate combined mean salary may
be calculated using wage recipient counts
as weights, where appropriate.

### Validation

All 45 occupation-year combinations
were successfully validated by the
cleaning script.

All five annual wage recipient
reconciliations passed the specified
rounding tolerance of 500 persons.

### Limitations

Salary benchmarks do not represent actual
disaster-related income losses.

The dataset may not represent self-employed
workers, gig workers or business owners.

Salary values are nominal and have not
been adjusted for inflation.

---

## Dataset 03: Household Income

### File Information

- File name: household_income.csv
- File path: data/processed/household_income.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Survey years: 2022 and 2024
- Records: 26
- Columns: 6
- Geography: Malaysia
- Granularity: Survey year and income group

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Household income survey reference year |
| income_group | String | Category | Standardised household income group |
| mean_income_rm | Integer | RM/month | Mean monthly gross household income |
| median_income_rm | Integer | RM/month | Median monthly gross household income |
| group_type | String | Category | Income group classification type |
| geography | String | Category | Geographical coverage |

### Allowed Values

year:
- 2022
- 2024

income_group:
- B40
- M40
- T20
- D1 to D10

group_type:
- bmt
- decile

geography:
- Malaysia

### Composite Primary Key

year + income_group + geography

### Transformation

Official published group-level mean and
median income values were extracted
from DOSM publications.

Historical income group labels were
standardised into consistent broad
income groups and income deciles.

### Aggregation Rules

Use group_type = bmt for B40, M40 and T20.

Use group_type = decile for D1 to D10.

Broad income groups and income deciles
must not be aggregated together.

Median and mean household income values
must not be summed across income groups.

### Validation

All 26 income group combinations passed
structural and coverage validation.

Mean income cross-validation produced:

- 24 passed records
- 2 documented source discrepancies
- 0 outstanding unexpected review cases

Published group-level statistics were retained.

### Limitations

Only 2022 and 2024 survey observations
are included.

Gross income does not represent disposable
income or household savings.

Income values are nominal.

Two documented mean income discrepancies
exist for D10 and T20 in 2022.

---

## Dataset 03A: Household Income Percentile

### File Information

- File name: household_income_percentile.csv
- File path: data/processed/household_income_percentile.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Survey years: 2022 and 2024
- Records: 200
- Columns: 7
- Geography: Malaysia
- Granularity: Survey year and percentile
- Purpose: Supporting income distribution analysis

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Survey reference year |
| percentile | Integer | Rank | Income percentile group from 1 to 100 |
| income_group | String | Category | Corresponding income decile |
| broad_income_group | String | Category | Corresponding B40, M40 or T20 group |
| mean_income_rm | Numeric | RM/month | Mean monthly gross household income |
| median_income_rm | Numeric | RM/month | Median monthly gross household income |
| geography | String | Category | Geographical coverage |

### Composite Primary Key

year + percentile + geography

### Transformation

Mean and median percentile observations
were filtered and pivoted into wide format.

Income deciles and broad income group
labels were derived from percentile ranks.

Minimum and maximum income statistics
were excluded from the processed dataset.

No missing value imputation was performed.

### Validation

All 100 percentiles were available for
each of the two selected survey years.

The processed dataset contains 200 records
with no missing values or duplicate keys.

### Aggregation Rules

Percentile means may be used for approximate
group mean cross-validation.

Percentile medians must not be averaged
to estimate group-level median income.

Use household_income.csv as the primary
source for published income group statistics.

---

## Dataset 04: Household Expenditure

### File Information

- File name: household_expenditure.csv
- File path: data/processed/household_expenditure.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Survey years: 2022 and 2024
- Records: 260
- Columns: 6
- Geography: Malaysia
- Population coverage: Malaysian citizen households
- Granularity: Survey year, income decile
  and expenditure category

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Expenditure survey reference year |
| expenditure_category | String | Category | Standardised expenditure category |
| income_group | String | Category | Household income decile |
| expenditure_amount_rm | Integer | RM/month | Mean monthly household consumption expenditure for the specified category |
| category_code | String | Code | Two-digit expenditure classification code |
| geography | String | Category | Geographical coverage |

### Allowed Values

year:
- 2022
- 2024

income_group:
- D1 to D10

category_code:
- 01 to 13

geography:
- Malaysia

expenditure_amount_rm:
- Positive integer
- No missing values

### Expenditure Category Codes

| Code | Category |
|---|---|
| 01 | Food and Beverages |
| 02 | Alcoholic Beverages and Tobacco |
| 03 | Clothing and Footwear |
| 04 | Housing, Water, Electricity, Gas and Other Fuels |
| 05 | Furnishings, Household Equipment and Routine Household Maintenance |
| 06 | Health |
| 07 | Transport |
| 08 | Information and Communication |
| 09 | Recreation, Sport and Culture |
| 10 | Education Services |
| 11 | Restaurants and Accommodation Services |
| 12 | Insurance and Financial Services |
| 13 | Personal Care, Social Protection and Miscellaneous Goods and Services |

### Composite Primary Key

year + income_group + category_code + geography

### Transformation

Published expenditure statistics were
transcribed from DOSM Table 3.14 for
2022 and 2024.

Wide-format expenditure values were
converted into long format using Pandas.

National aggregate values, published
total rows and detailed subcategories
were excluded from the main dataset.

### Aggregation Rules

Expenditure categories may be summed
within the same income decile,
survey year and geographical area
to approximate total consumption
expenditure.

Published total expenditure values
should be obtained from the separate
official totals reference dataset.

Income decile means must not be summed
to estimate national expenditure.

Expenditure values across different
survey years must not be summed as a
single monthly expenditure amount.

Category codes must be stored as text
to preserve leading zeros.

### Integration Rules

Join with household_income.csv using:

year + income_group + geography

Filter household_income.csv to:

group_type = decile

Prevent repeated income aggregation
across the 13 expenditure categories.

### Validation

- Structural validation: Passed
- Category coverage: 260/260
- Reconciliation checks: 22/22 passed
- Maximum absolute discrepancy: RM3
- Rounding tolerance: RM7
- Outstanding review cases: 0

### Limitations

The dataset represents Malaysian
citizen households.

Consumption expenditure is not
equivalent to total financial obligations.

Values are nominal and rounded.

The data does not directly measure
flood-related additional expenditure.

---

## Dataset 04A: Official Household Expenditure Totals

### File Information

- File name: household_expenditure_official_totals.csv
- File path: data/reference/household_expenditure_official_totals.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Survey years: 2022 and 2024
- Records: 22
- Columns: 6
- Purpose: Published total expenditure benchmarks

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Survey reference year |
| income_group | String | Category | Income decile or national Total |
| official_total_rm | Integer | RM/month | Published mean monthly consumption expenditure |
| geography | String | Category | Geographical coverage |
| population_coverage | String | Category | Population represented by the source table |
| source_reference | String | Text | Official source table and page reference |

### Allowed Income Groups

- Total
- D1 to D10

### Composite Primary Key

year + income_group + geography

### Usage Rules

Use this dataset when exact published
total expenditure benchmarks are required.

The Total category represents the
national mean for Malaysian citizen
households.

Do not add the national Total to
individual income decile values.

Do not add official expenditure totals
to the 13 category expenditure values.

The official totals reference dataset
is intended for validation and
financial scenario benchmarking.

---

## Dataset 05: Flood Losses

### File Information

- File name: flood_losses.csv
- File path: data/processed/flood_losses.csv
- Publisher: Department of Statistics Malaysia (DOSM)
- Reference period: 2021-2025
- Records: 108
- Columns: 13
- Measurement unit: Malaysian Ringgit (RM)
- Frequency: Annual assessment
- Geographical coverage: Malaysia, states
  and federal territories

### Record Distribution

| Record Type | Records |
|---|---:|
| National historical totals | 5 |
| National damage category losses | 30 |
| State-level losses | 73 |
| Total | 108 |

### Variable Definitions

| Column | Data Type | Unit | Description |
|---|---|---|---|
| year | Integer | Year | Flood assessment reference year |
| state | String | Geography | Malaysia, state or federal territory |
| damage_category | String | Category | Type of flood damage or aggregate classification |
| loss_amount_rm | Integer | RM | Standardised reported monetary loss |
| geography_level | String | Category | National or state-level observation |
| record_type | String | Category | Analytical record classification |
| coverage_scope | String | Category | Damage categories covered by the observation |
| source_reference | String | Text | Original publication and table reference |
| publication_year | Integer | Year | Year in which the source was published |
| original_unit | String | Unit | Original monetary reporting unit |
| loss_amount_original | Numeric | Source unit | Original published loss amount |
| source_version | String | Category | Publication version identifier |
| value_status | String | Category | Reporting precision or threshold status |

### Allowed Values

#### year

- 2021
- 2022
- 2023
- 2024
- 2025

#### state

- Malaysia
- Johor
- Kedah
- Kelantan
- Melaka
- Negeri Sembilan
- Pahang
- Pulau Pinang
- Perak
- Perlis
- Selangor
- Terengganu
- Sabah
- Sarawak
- W.P. Kuala Lumpur
- W.P. Labuan
- W.P. Putrajaya

#### damage_category

Individual damage categories:

- Living Quarters
- Vehicles
- Business Premises
- Manufacturing
- Agriculture
- Public Assets and Infrastructure

Aggregate damage classifications:

- All Damage Categories
- Four Damage Categories

#### geography_level

- national
- state

#### record_type

| Value | Description |
|---|---|
| national_total | National historical flood loss total |
| category_loss | National loss for an individual damage category |
| state_total | Aggregate reported loss for a state or federal territory |

#### coverage_scope

| Value | Description |
|---|---|
| all_six_categories | Covers all six main damage categories |
| four_damage_categories | Covers living quarters, vehicles, business premises and manufacturing |
| single_damage_category | Covers one individual damage category |

#### original_unit

| Unit | RM Multiplier |
|---|---:|
| RM thousand | 1000 |
| RM million | 1000000 |
| RM billion | 1000000000 |

#### source_version

- original_2021
- original_2022
- original_2023
- original_2024
- original_2025
- historical_2025

The historical_2025 identifier refers
to statistics obtained from the 2025
flood impact publication released
in 2026.

#### value_status

| Value | Description |
|---|---|
| reported_rounded | Published loss estimate subject to source reporting precision |
| below_reporting_threshold | Published value below the reporting threshold |

### Composite Primary Key

year + state + damage_category
+ record_type + source_version

### Monetary Transformation

loss_amount_rm =
loss_amount_original x unit multiplier

Conversion into RM does not increase
the precision of the original published
monetary estimates.

Original reporting units and amounts
were retained for source traceability.

### Aggregation Rules

National historical trend analysis:

record_type = national_total

Damage category analysis:

record_type = category_loss

State-level geographical analysis:

record_type = state_total

The three record types represent
overlapping analytical views and must
not be summed together.

Damage category composition must use
the corresponding category total from
the selected publication version.

State-level totals must be interpreted
according to their coverage scope.

### Temporal Comparability

The 2021 state-level records cover
four damage categories only.

The 2022 category and state-level
records retain the original annual
publication values.

The later historical national series
reports a different total for 2022.

State-level comparisons for 2023-2025
have more consistent damage coverage,
subject to the 2024 source limitation.

### Missing and Below-Threshold Values

Seven state-year combinations were
not listed in the selected sources.

These combinations were not assigned
artificial zero values.

Perlis in 2022 has a published value
of RM0.0 million, representing losses
below RM100000.

This observation must not be interpreted
as confirmed absence of flood losses.

### Validation Results

| Quality Indicator | Result |
|---|---|
| Records | 108 |
| Columns | 13 |
| Missing values | 0 |
| Duplicate logical keys | 0 |
| Monetary conversion checks | 108/108 |
| National year coverage | 5/5 |
| Damage category coverage | 30/30 |
| Geographical coverage | 73/80 |
| Passed validation checks | 88 |
| Failed validation checks | 0 |
| Documented limitations | 6 |
| CSV read-back verification | Passed |

### Limitations

- Monetary losses are nominal values.
- Source estimates are subject to rounding.
- The 2021 state statistics have partial
  damage category coverage.
- The 2022 publication discrepancy remains
  unresolved.
- Seven geographical observations are
  not listed in the selected sources.
- One observation is below the reporting
  threshold.
- Full-report visual verification for
  the 2024 state statistics remains pending.
- Aggregate flood losses do not represent
  individual household repair costs.
- Reported losses do not measure future
  flood probabilities or actual recovery
  durations.

### Project Application

The dataset supports:

- Historical flood loss analysis
- Damage category composition analysis
- Geographical disaster impact analysis
- Economic disruption assessment
- Contextual financial recovery planning

Overall Status:
COMPLETED WITH DOCUMENTED LIMITATIONS

