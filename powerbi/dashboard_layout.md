# RESET MY — report build guide
Use a 16:9 page, dark canvas #102A35, visual backgrounds #21414F, light labels #F4F7F8. Set manually where theme does not apply. Use titles in English. Tables are intentionally independent (different grains); do not enable automatic relationships. Filters are local to visuals sharing a table. No shared year slicer across unrelated tables.

## BEFORE
- Four cards: FloodTrends[Cumulative Flood Loss RM], [Latest Flood Loss RM], [National YoY 2025]; DamageComparison[Infrastructure Change 2025].
- Column chart: FloodTrends[year] (categorical) vs [Cumulative Flood Loss RM].
- Bar chart: StateLosses[state] vs [State Loss RM]; sort descending; title Reported state losses, 2025.
- Bar chart: DamageComposition[damage_category] vs [Category Loss RM]; visual filter year=2025.
- Clustered bars: DamageComparison[damage_category], loss_2024_rm_million and loss_2025_rm_million (sum; one row per category).
- Note: national and category historical series have different source versions; do not combine totals or treat missing as zero.

## CURRENT
- Four cards: HouseholdBenchmark[D1 Income 2024], [D1 Expenditure 2024], [D1 Gap 2024], [D1 Burden 2024].
- Clustered columns: HouseholdBenchmark[income_group] vs [Mean Household Income] and [Mean Household Expenditure]; visual filter year=2024.
- Bar chart: same decile axis vs [Income Expenditure Gap]; year=2024.
- Bar chart: same decile axis vs [Consumption Burden]; year=2024.
- Clustered columns: HouseholdComparison[income_group] vs income_expenditure_gap_rm_2022 and income_expenditure_gap_rm_2024 (sum, one row per decile); manually sort D1-D10 if necessary.
- Bar: OccupationalSalary[occupation] vs [Median Occupational Salary].
- Expenditure chart: Expenditure[expenditure_category] vs [Category Expenditure RM]; visual filters year=2024, income_group=D1.
- Note: gross income minus consumption is not savings; no causal or individual risk classification.

## FUTURE
- Three single-select list/dropdown slicers: LossInput[amount_rm], FundsInput[amount_rm], MonthlyInput[amount_rm]. Select 6000, 3000, 500 respectively. Funds includes confirmed aid; no double counting. Multiple selections fall back to defaults, so keep single select.
- Cards: LossInput[Selected Loss RM], [Simulated Coverage], [Simulated Funding Gap], [Funding Closure Months], [Funding Closure Status].
- Bar chart: DisasterBurden[income_group] vs [Interactive Financial Burden]. Do not add scenario_loss_rm slicer to this chart; input table drives the measure.
- Fixed scenario chart: DisruptionScenarios[scenario] with summed physical_damage_rm, income_loss_rm, additional_expenses_rm; one row per scenario. Label as fixed illustrative scenarios, independent of sliders.
- Community chart: CommunitySummary[strategy] vs fully_funded_households (sum, one row per strategy); label fixed RM10,000 synthetic budget.
- Notes: slider outputs are hypothetical. Funding closure is not physical recovery. Blank coverage at zero loss, blank months when gap positive and contribution zero.

## Acceptance checks
Expected default: loss RM6,000, coverage 50%, gap RM3,000, closure 6 months. D1 financial burden about 261.1%, D10 about 28.0%. BEFORE cumulative RM9,464,700,000; 2025 RM636,900,000. CURRENT D1 2024 gap RM41. ValidationResults Passed Tests=95. Verify all against the local refreshed tables.
