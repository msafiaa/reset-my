
# RESET MY - Data Sources

## Dataset 01: Population Table Malaysia (Download Date: 25/11)

- Publisher: Department of Statistics Malaysia (DOSM)
- Platform: Data.gov.my
- Data Coverage: 1970-2026
- Proposed Analysis Period: 2021-2025
- Frequency: Annual
- Last Updated: 31 July 2026
- File Format: CSV
- License: CC BY 4.0

### Source URL

https://data.gov.my/data-catalogue/population_malaysia

### Download URL

https://storage.dosm.gov.my/population/population_malaysia.csv

### Raw File

data/raw/population/population_malaysia.csv

### Expected Processed File

data/processed/population.csv

### Purpose

To analyse Malaysia's demographic composition and
provide supporting context for disaster preparedness,
socioeconomic disruption and community recovery planning.

### Limitations

Population statistics represent the general population
and do not directly indicate flood exposure or the
number of disaster-affected individuals.


---

## Dataset 02: Annual Salaries & Wages by Occupation & Sex (Download Date: 25/11)

- Publisher: Department of Statistics Malaysia (DOSM)
- Platform: Data.gov.my / OpenDOSM
- Latest Reference Year: 2025
- Proposed Analysis Period: 2021-2025
- Frequency: Annual
- Last Updated: 21 September 2026
- File Format: CSV
- License: CC BY 4.0
- Geographical Coverage: Malaysia
- Population Coverage: Malaysian citizen employees

### Source URL

https://data.gov.my/data-catalogue/wages_occupation

### Alternative Source URL

https://open.dosm.gov.my/data-catalogue/wages_occupation

### Download URL

https://storage.dosm.gov.my/labour/wages_occupation.csv

### Raw File

data/raw/employment/wages_occupation.csv

### Expected Processed File

data/processed/employment_income.csv

### Purpose

To analyse monthly salaries across occupational
categories and provide income benchmarks for
disaster-related financial disruption scenarios.

The dataset supports Power BI statistical analysis,
the Life Disruption Simulator and the Financial
Recovery Planner in RESET MY.

### Proposed Data Processing

- Filter records from 2021 to 2025.
- Select records representing both sexes.
- Exclude the overall occupational category.
- Extract the year from the date column.
- Standardise occupational category names.
- Rename salary columns for clarity.
- Convert wage recipient counts from thousands
  to persons.
- Validate missing values and duplicate records.

### Limitations

The dataset represents salaries and wages received
by Malaysian citizen employees and may not represent
self-employed individuals, gig workers or business owners.

Monthly salary statistics do not directly measure
income losses caused by floods. Disaster-related
income losses will be estimated through adjustable
scenario assumptions rather than treated as
observed financial losses.


---

## Dataset 03: Household Income by Percentile
## and Household Income Survey Report 2024

- Publisher: Department of Statistics Malaysia (DOSM)
- Platform: OpenDOSM / DOSM Official Portal
- Data Coverage: 1970-2024 (Percentile CSV)
- Latest Reference Year: 2024
- Proposed Analysis Period: 2022 and 2024
- Report Publication Date: 8 October 2025
- Frequency: Periodic Survey
- File Format: CSV and PDF
- CSV License: CC BY 4.0
- Geographical Coverage: Malaysia

### Primary Dataset URL

https://open.dosm.gov.my/data-catalogue/hies_malaysia_percentile

### CSV Download URL

https://storage.dosm.gov.my/hies/hies_malaysia_percentile.csv

### Supporting Publication

Household Income Survey Report 2024
(Malaysia and States)

https://open.dosm.gov.my/publications/household_income_2024

### Official Publication URL

https://www.dosm.gov.my/portal-main/release-content/household-income-survey-report--malaysia--states-2024

### Raw Files

data/raw/household/hies_malaysia_percentile.csv

data/raw/household/household_income_2024.pdf

### Expected Processed File

data/processed/household_income.csv

### Purpose

To analyse household income distribution across
different income groups and assess potential
disaster-related financial burdens.

The dataset provides official household income
benchmarks for the Disaster Loss Burden indicator,
Life Disruption Simulator, Recovery Readiness Score
and Financial Recovery Planner in RESET MY.

### Proposed Data Processing

- Filter relevant survey reference years.
- Extract the year from the date column.
- Inspect missing values and duplicate records.
- Standardise income group labels.
- Transform percentile statistics into a suitable
  analytical format.
- Extract published mean and median household
  income statistics from official DOSM tables.
- Validate extracted values against the original
  publication.
- Export processed data for Power BI and backend
  development.

### Limitations

Household income statistics represent gross
monthly household income rather than individual
employee salaries or disposable income.

The survey is conducted periodically rather than
annually. Missing survey years will not be filled
with fabricated values.

Household income alone does not indicate actual
emergency savings, financial commitments or
disaster recovery capabilities.

Income group benchmarks are aggregate statistics
and should not be interpreted as the actual
financial circumstances of individual households.

Disaster-related financial burdens will be
estimated through scenario-based modelling
rather than treated as observed household
flood losses.


---

## Dataset 04: Household Expenditure Survey Reports (Download Date: 25/11)

- Publisher: Department of Statistics Malaysia (DOSM)
- Platform: DOSM Official Portal / OpenDOSM
- Reference Years: 2022 and 2024
- Proposed Analysis Period: 2022 and 2024
- Frequency: Periodic Survey
- File Format: PDF
- Geographical Coverage: Malaysia
- Measurement Unit: RM per household per month

### Primary Publication (2024)

Household Expenditure Survey Report 2024
(Malaysia and States)

https://open.dosm.gov.my/publications/household_expenditure_2024

### PDF Download URL (2024)

https://storage.dosm.gov.my/hies/household_expenditure_2024.pdf

### Historical Publication (2022)

Household Expenditure Survey Report 2022
(Malaysia and States)

https://www.dosm.gov.my/portal-main/release-content/household-expenditure-survey-report--malaysia--states-

### PDF Download URL (2022)

https://www.dosm.gov.my/uploads/release-content/file_20230807212736.pdf


### Alternative PDF Download URL (2022)

https://rehdainstitute.com/wp-content/uploads/2023/11/2022-1.pdf

- Original Publisher: Department of Statistics Malaysia (DOSM)
- Alternative Hosting: REHDA Institute
- Reference Year: 2022
- Required Table: Table 3.14
- Printed Page: 135

### Source Access Note

An alternative hosted copy of the DOSM publication
was used due to accessibility issues with the
original official download link.

### Required Statistical Tables

Table 3.14:
Mean monthly household consumption expenditure
by decile income groups, Malaysia.

Table 3.15:
Percentage of monthly household consumption
expenditure by decile income groups, Malaysia.

Table 3.14 will serve as the primary data source,
while Table 3.15 will support validation and
expenditure composition analysis.

### Raw Files

data/raw/household/household_expenditure_2022.pdf

data/raw/household/household_expenditure_2024.pdf

### Expected Processed File

data/processed/household_expenditure.csv

### Purpose

To analyse household consumption expenditure
patterns across income groups and identify
financial commitments that may influence
disaster preparedness and recovery capacity.

The dataset supports Power BI statistical analysis,
the Financial Recovery Planner and scenario-based
financial disruption modelling in RESET MY.

### Proposed Data Processing

- Extract relevant statistical tables from the
  official DOSM reports.
- Select main expenditure categories.
- Identify and harmonise expenditure classifications
  across survey years.
- Standardise category names and codes.
- Convert income percentile ranges into D1-D10
  income group labels.
- Transform wide-format tables into long-format
  analytical data.
- Validate numeric values against official tables.
- Check missing values and duplicate records.
- Exclude overlapping totals and subcategories
  to prevent double counting.
- Export the processed dataset in CSV format.

### Proposed Derived Indicators

- Income-Expenditure Gap
- Expenditure-to-Income Ratio
- Essential Expenditure Share
- Expenditure Composition by Income Group

### Limitations

The statistics represent average monthly household
consumption expenditure and do not directly measure
additional expenditure caused by floods.

Household expenditure patterns may differ according
to geographical location, household size and
individual financial circumstances.

Income-expenditure differences do not necessarily
represent actual household savings or disposable
income.

The survey is conducted periodically. Missing
survey years will not be filled with fabricated data.

Changes in expenditure classifications between
survey years must be considered before performing
historical comparisons.

Published values may be subject to rounding.


---

## Dataset 05: Special Report on Impact of Floods in Malaysia

- Publisher: Department of Statistics Malaysia (DOSM)
- Platform: DOSM Official Portal / OpenDOSM
- Reference Years: 2021-2025
- Proposed Analysis Period: 2021-2025
- Frequency: Annual Publication
- File Format: PDF / Statistical Tables
- Geographical Coverage: Malaysia and States
- Latest Publication Date: 15 April 2026
- Standardised Measurement Unit: Malaysian Ringgit (RM)

### Official Publications

#### Flood Impact 2025

https://www.dosm.gov.my/portal-main/release-content/special-report-on-impact-of-floods-in-malaysia2025

#### Flood Impact 2024

https://www.dosm.gov.my/portal-main/release-content/special-report-on-impact-of-floods-in-malaysia-2024

#### Flood Impact 2023

https://www.dosm.gov.my/portal-main/release-content/special-report-on-impact-of-floods-in-malaysia-

#### Flood Impact 2022

https://www.dosm.gov.my/portal-main/release-content/ec56bd6b-8b85-11ed-96a6-1866daa77ef9

#### Flood Impact 2021

https://www.dosm.gov.my/portal-main/release-content/special-report-on-impact-of-floods-in-malaysia-2021

### Alternative Publication Catalogue

https://open.dosm.gov.my/publications?page=1&search=flood

### Supporting Publication

DOSM Media Statement: Special Report on Impact
of Floods in Malaysia 2025.

https://www.dosm.gov.my/uploads/content-downloads/file_20260415121023.pdf

### Raw Files

data/raw/flood/flood_impact_2021.pdf

data/raw/flood/flood_impact_2022.pdf

data/raw/flood/flood_impact_2023.pdf

data/raw/flood/flood_impact_2024.pdf

data/raw/flood/flood_impact_2025.pdf

data/raw/flood/flood_media_statement_2025.pdf

### Expected Processed File

data/processed/flood_losses.csv

### Damage Categories

1. Living Quarters
2. Vehicles
3. Business Premises
4. Manufacturing
5. Agriculture
6. Public Assets and Infrastructure

### Purpose

To analyse historical flood-related economic
losses in Malaysia across years, geographical
areas and damage categories.

The dataset provides the primary historical
evidence for RESET MY and supports Power BI
visualisation, socioeconomic disruption
analysis and disaster recovery planning.

### Proposed Data Processing

- Extract relevant statistical tables from
  official DOSM publications.
- Standardise state and damage category names.
- Standardise monetary values into RM.
- Convert extracted tables into long format.
- Distinguish national and state-level records.
- Distinguish overall losses from category losses.
- Identify missing values and duplicate records.
- Compare historical statistics across different
  publication years.
- Prioritise the latest officially published
  figures when historical values differ.
- Validate category totals against published
  aggregate losses, allowing for rounding.
- Export processed data into CSV format.

### Historical Data Revision

The original 2022 publication reported total
flood losses of RM622.4 million.

Subsequent DOSM publications reported an updated
2022 total of RM1,026.5 million.

The latest published historical figures will
be prioritised for national trend analysis.
Any differences between publication versions
will be documented during data validation.

### Limitations

The reported figures represent estimated
monetary damage and economic losses covered
by the DOSM flood impact assessment.

They do not necessarily capture all indirect
economic consequences, unpaid work, income
disruption or long-term recovery costs.

Geographical and categorical data availability
may vary between publication years.

The 2021 report includes flood events occurring
in late 2021 and early 2022. Its assessment
period must be considered during comparisons.

Historical monetary values are nominal and
have not been adjusted for inflation.

Aggregate flood losses cannot be interpreted
as individual household losses or predictions
of future flood damage.

Published statistics may be subject to rounding
and subsequent revisions.
