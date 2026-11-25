
# RESET MY - Flood Losses Dataset Usage Guide

## 1. Dataset Overview

File:
data/processed/flood_losses.csv

Reference period: 2021-2025
Records: 108
Columns: 13
Currency: Malaysian Ringgit (RM)

Source:
Department of Statistics Malaysia (DOSM)

## 2. Record Types

| Record Type | Records | Application |
|---|---:|---|
| national_total | 5 | Historical national trends |
| category_loss | 30 | Damage category analysis |
| state_total | 73 | Geographical analysis |

These record types must be analysed
separately to avoid double counting.

## 3. Power BI Data Types

Whole Number:
- year
- publication_year
- loss_amount_rm

Decimal Number:
- loss_amount_original

Text:
- state
- damage_category
- geography_level
- record_type
- coverage_scope
- source_reference
- original_unit
- source_version
- value_status

## 4. Recommended Visualisations

### National Historical Trend

Filter:
record_type = national_total

X-axis:
year

Y-axis:
National Flood Losses

### Damage Category Breakdown

Filter:
record_type = category_loss

Category:
damage_category

Value:
Damage Category Losses

Use a single reference year.

### Geographical Analysis

Filter:
record_type = state_total

Location:
state

Value:
State Flood Losses

Include the following in tooltips:
- year
- coverage_scope
- source_version
- value_status

Set country context to Malaysia.

## 5. Critical Data Limitations

### 2021

State-level values cover only four
damage categories.

National category values have limited
reporting precision.

### 2022

National historical total:
RM1026.5 million

Original category and state total:
RM622.4 million

Do not present the original breakdown
as a complete decomposition of the
later historical total.

### Perlis 2022

A reported value of RM0.0 million
means losses below RM100000.

Display as below RM100000 rather than
confirmed zero loss.

### Unlisted Observations

Unlisted state-year combinations
represent unavailable observations,
not confirmed zero losses.

### 2024

State-level values passed numerical
reconciliation.

Original full-report visual verification
remains pending.

## 6. Backend Usage

Flood loss values represent national
or state-level aggregate reported losses.

They may be used for:

- Historical economic context
- Damage category comparison
- Geographical impact analysis
- Reference information

They must not be used directly as:

- Individual repair cost estimates
- Individual household income losses
- Flood occurrence probabilities
- Actual household recovery durations

Personal recovery calculations should
use user-provided financial inputs
and explicitly defined scenario assumptions.

## 7. Validation Status

Final validation checks passed: 88
Failed checks: 0
Documented limitations: 6

Overall dataset status:

COMPLETED WITH DOCUMENTED LIMITATIONS
