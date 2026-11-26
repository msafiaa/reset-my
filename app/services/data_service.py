"""
RESET MY - Official DOSM Data Service
Loads, cleans, and exposes authentic Malaysian government datasets for disaster impact,
household income, wages, expenditure, and demographic benchmarks.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd


class DataService:
    """Singleton service to load and query official Malaysian datasets."""

    def __init__(self, data_dir: Optional[Path] = None):
        if data_dir is None:
            # Default to <project_root>/data/processed
            self.data_dir = Path(__file__).resolve().parent.parent.parent / "data" / "processed"
        else:
            self.data_dir = Path(data_dir)

        self._flood_losses: Optional[pd.DataFrame] = None
        self._salaries: Optional[pd.DataFrame] = None
        self._expenditure: Optional[pd.DataFrame] = None
        self._income_deciles: Optional[pd.DataFrame] = None
        self._income_percentiles: Optional[pd.DataFrame] = None
        self._demographics: Optional[pd.DataFrame] = None

        self._load_datasets()

    def _load_datasets(self) -> None:
        """Load datasets into pandas DataFrames."""
        # Support both team standard and dosm_ prefix naming
        loss_file = self.data_dir / "flood_losses.csv"
        if not loss_file.exists():
            loss_file = self.data_dir / "dosm_flood_losses_2021_2025.csv"

        salary_file = self.data_dir / "employment_income.csv"
        if not salary_file.exists():
            salary_file = self.data_dir / "dosm_salaries_occupation_2021_2025.csv"

        exp_file = self.data_dir / "household_expenditure.csv"
        if not exp_file.exists():
            exp_file = self.data_dir / "dosm_household_expenditure_2022_2024.csv"

        decile_file = self.data_dir / "household_income.csv"
        if not decile_file.exists():
            decile_file = self.data_dir / "dosm_household_income_deciles_2022_2024.csv"

        pct_file = self.data_dir / "household_income_percentile.csv"
        if not pct_file.exists():
            pct_file = self.data_dir / "dosm_household_income_percentiles_2022_2024.csv"

        demo_file = self.data_dir / "population.csv"
        if not demo_file.exists():
            demo_file = self.data_dir / "dosm_demographics_population_2021_2025.csv"

        if loss_file.exists():
            self._flood_losses = pd.read_csv(loss_file)
        if salary_file.exists():
            self._salaries = pd.read_csv(salary_file)
        if exp_file.exists():
            self._expenditure = pd.read_csv(exp_file)
        if decile_file.exists():
            self._income_deciles = pd.read_csv(decile_file)
        if pct_file.exists():
            self._income_percentiles = pd.read_csv(pct_file)
        if demo_file.exists():
            self._demographics = pd.read_csv(demo_file)

    # --------------------------------------------------------------------------
    # Flood Losses Analytics (Module 1 / Power BI parity)
    # --------------------------------------------------------------------------
    def get_national_flood_summary(self) -> Dict[str, Any]:
        """Return historical national flood loss totals, category breakdown, and KPIs."""
        if self._flood_losses is None:
            return {"error": "Dataset not available"}

        df = self._flood_losses

        # National totals per year
        nat_totals = (
            df[(df["geography_level"] == "national") & (df["record_type"] == "national_total")]
            .sort_values("year")
            .to_dict(orient="records")
        )

        # 2025 Category Breakdown
        cat_2025 = (
            df[(df["year"] == 2025) & (df["record_type"] == "category_loss")]
            .sort_values("loss_amount_rm", ascending=False)
            .to_dict(orient="records")
        )

        # 2024 Category Breakdown for comparison
        cat_2024 = (
            df[(df["year"] == 2024) & (df["record_type"] == "category_loss")]
            .sort_values("loss_amount_rm", ascending=False)
            .to_dict(orient="records")
        )

        # 2025 State Totals
        state_2025 = (
            df[(df["year"] == 2025) & (df["geography_level"] == "state") & (df["record_type"] == "state_total")]
            .sort_values("loss_amount_rm", ascending=False)
            .to_dict(orient="records")
        )

        # 2024 State Totals
        state_2024 = (
            df[(df["year"] == 2024) & (df["geography_level"] == "state") & (df["record_type"] == "state_total")]
            .sort_values("loss_amount_rm", ascending=False)
            .to_dict(orient="records")
        )

        # Key metrics for 2025
        total_2025 = 636_900_000
        infra_2025 = 380_200_000
        housing_2025 = 183_800_000
        agri_2025 = 52_600_000
        biz_2025 = 13_400_000
        veh_2025 = 6_800_000
        mfg_2025 = 100_000

        total_2024 = 933_400_000
        infra_2024 = 303_400_000
        housing_2024 = 372_200_000

        # Percentage changes
        yoy_total_change = round(((total_2025 - total_2024) / total_2024) * 100, 1)
        yoy_infra_change = round(((infra_2025 - infra_2024) / infra_2024) * 100, 1)
        yoy_housing_change = round(((housing_2025 - housing_2024) / housing_2024) * 100, 1)

        return {
            "kpis": {
                "total_loss_2025_rm": total_2025,
                "total_loss_2025_fmt": "RM 636.9M",
                "infra_loss_2025_rm": infra_2025,
                "infra_loss_2025_fmt": "RM 380.2M",
                "housing_loss_2025_rm": housing_2025,
                "housing_loss_2025_fmt": "RM 183.8M",
                "agriculture_loss_2025_rm": agri_2025,
                "agriculture_loss_2025_fmt": "RM 52.6M",
                "business_loss_2025_rm": biz_2025,
                "business_loss_2025_fmt": "RM 13.4M",
                "vehicle_loss_2025_rm": veh_2025,
                "vehicle_loss_2025_fmt": "RM 6.8M",
                "manufacturing_loss_2025_rm": mfg_2025,
                "manufacturing_loss_2025_fmt": "RM 0.1M",
                "yoy_total_change_pct": yoy_total_change,
                "yoy_infra_change_pct": yoy_infra_change,
                "yoy_housing_change_pct": yoy_housing_change,
                "source": "Department of Statistics Malaysia (DOSM) 2025 Flood Report",
            },
            "annual_totals": [
                {"year": 2021, "loss_rm": 6112500000, "loss_fmt": "RM 6,112.5M"},
                {"year": 2022, "loss_rm": 1026500000, "loss_fmt": "RM 1,026.5M"},
                {"year": 2023, "loss_rm": 755400000, "loss_fmt": "RM 755.4M"},
                {"year": 2024, "loss_rm": 933400000, "loss_fmt": "RM 933.4M"},
                {"year": 2025, "loss_rm": 636900000, "loss_fmt": "RM 636.9M"},
            ],
            "categories_2025": cat_2025,
            "categories_2024": cat_2024,
            "states_2025": state_2025,
            "states_2024": state_2024,
        }

    # --------------------------------------------------------------------------
    # Income & Wage Benchmarks (Module 1 & Simulator context)
    # --------------------------------------------------------------------------
    def get_salary_by_occupation(self, year: int = 2025) -> List[Dict[str, Any]]:
        """Return wages across 9 standard MASCO occupation classifications."""
        if self._salaries is None:
            return []
        sub = self._salaries[self._salaries["year"] == year]
        if sub.empty:
            sub = self._salaries[self._salaries["year"] == self._salaries["year"].max()]
        return sub.to_dict(orient="records")

    def get_income_deciles(self, year: int = 2024) -> List[Dict[str, Any]]:
        """Return household income deciles (D1 to D10) and B40/M40/T20."""
        if self._income_deciles is None:
            return []
        sub = self._income_deciles[self._income_deciles["year"] == year]
        if sub.empty:
            sub = self._income_deciles[self._income_deciles["year"] == self._income_deciles["year"].max()]
        return sub.to_dict(orient="records")

    def get_benchmark_for_income(self, monthly_income: float, year: int = 2024) -> Dict[str, Any]:
        """Find the exact decile and percentile position for a given household income."""
        if self._income_deciles is None or self._income_percentiles is None:
            return {
                "income_group": "Unknown",
                "broad_group": "Unknown",
                "percentile": 50,
                "median_reference": 5000,
            }

        # Match decile
        dec_sub = self._income_deciles[
            (self._income_deciles["year"] == year) & (self._income_deciles["group_type"] == "decile")
        ].sort_values("median_income_rm")

        matched_decile = "D1"
        for _, row in dec_sub.iterrows():
            if monthly_income >= row["median_income_rm"]:
                matched_decile = row["income_group"]

        # Broad group
        if matched_decile in ["D1", "D2", "D3", "D4"]:
            broad = "B40"
        elif matched_decile in ["D5", "D6", "D7", "D8"]:
            broad = "M40"
        else:
            broad = "T20"

        # Match closest percentile
        pct_sub = self._income_percentiles[self._income_percentiles["year"] == year].sort_values("percentile")
        closest_pct = 50
        if not pct_sub.empty:
            # find first percentile with median_income_rm >= monthly_income
            above = pct_sub[pct_sub["median_income_rm"] >= monthly_income]
            if not above.empty:
                closest_pct = int(above.iloc[0]["percentile"])
            else:
                closest_pct = 100

        # National median benchmark (D5 median)
        d5_row = dec_sub[dec_sub["income_group"] == "D5"]
        nat_median = float(d5_row.iloc[0]["median_income_rm"]) if not d5_row.empty else 6506.0

        return {
            "monthly_income_rm": round(monthly_income, 2),
            "matched_decile": matched_decile,
            "broad_group": broad,
            "estimated_percentile": closest_pct,
            "national_median_income_rm": nat_median,
            "ratio_to_national_median": round(monthly_income / nat_median, 2),
        }

    # --------------------------------------------------------------------------
    # Disaster Affordability Analysis (Comparing Loss across Deciles D1-D10)
    # --------------------------------------------------------------------------
    def calculate_disaster_affordability(self, disaster_loss_rm: float, year: int = 2024) -> Dict[str, Any]:
        """
        Compare an identical hypothetical disaster loss across different household
        income deciles (D1 to D10) and B40/M40/T20 benchmarks.
        Shows how the same financial damage causes profoundly different burdens.
        """
        if self._income_deciles is None:
            return {"error": "Decile dataset unavailable"}

        dec_sub = self._income_deciles[
            (self._income_deciles["year"] == year) & (self._income_deciles["group_type"] == "decile")
        ].sort_values("median_income_rm")

        results = []
        for _, row in dec_sub.iterrows():
            dec = row["income_group"]
            med_income = float(row["median_income_rm"])
            mean_income = float(row["mean_income_rm"])
            annual_median = med_income * 12

            # Financial Burden Metrics
            months_of_median_income = round(disaster_loss_rm / med_income, 2)
            pct_of_annual_income = round((disaster_loss_rm / annual_median) * 100, 1)

            # Determine vulnerability classification for this decile
            if months_of_median_income >= 2.0:
                burden_severity = "Catastrophic"
            elif months_of_median_income >= 1.0:
                burden_severity = "High"
            elif months_of_median_income >= 0.5:
                burden_severity = "Moderate"
            else:
                burden_severity = "Manageable"

            # Broad tier
            broad = "B40" if dec in ["D1", "D2", "D3", "D4"] else ("M40" if dec in ["D5", "D6", "D7", "D8"] else "T20")

            results.append({
                "decile": dec,
                "broad_group": broad,
                "median_monthly_income_rm": med_income,
                "mean_monthly_income_rm": mean_income,
                "months_of_income_required": months_of_median_income,
                "pct_of_annual_income": pct_of_annual_income,
                "burden_severity": burden_severity,
            })

        # Calculate B40 vs T20 disparity multiplier
        d1_months = results[0]["months_of_income_required"] if results else 1.0
        d10_months = results[-1]["months_of_income_required"] if results else 1.0
        disparity_ratio = round(d1_months / d10_months, 1) if d10_months > 0 else 0

        return {
            "disaster_loss_rm": disaster_loss_rm,
            "disparity_insight": (
                f"A disaster loss of RM {disaster_loss_rm:,.2f} represents {d1_months} months of median income "
                f"for a D1 household (RM 2,298/mo), but only {d10_months} months for a D10 household (RM 21,425/mo). "
                f"The financial burden is {disparity_ratio}x heavier on lower-income families."
            ),
            "disparity_ratio_d1_to_d10": disparity_ratio,
            "decile_breakdown": results,
        }

    # --------------------------------------------------------------------------
    # Expenditure & Disposable Income Benchmarks
    # --------------------------------------------------------------------------
    def get_monthly_expenditure_by_decile(self, decile: str = "D1", year: int = 2024) -> Dict[str, Any]:
        """Return total monthly expenditure and breakdown for a given decile."""
        if self._expenditure is None:
            return {"total_expenditure_rm": 0, "breakdown": []}

        sub = self._expenditure[(self._expenditure["year"] == year) & (self._expenditure["income_group"] == decile)]
        if sub.empty:
            sub = self._expenditure[
                (self._expenditure["year"] == self._expenditure["year"].max()) &
                (self._expenditure["income_group"] == decile)
            ]

        total_exp = float(sub["expenditure_amount_rm"].sum())
        breakdown = sub[["expenditure_category", "expenditure_amount_rm", "category_code"]].to_dict(orient="records")

        # Essential expenses: Food (01), Housing/Utilities (04), Health (06), Transport (07)
        essential_codes = ["01", "04", "06", "07"]
        essential_sub = sub[sub["category_code"].astype(str).str.zfill(2).isin(essential_codes)]
        essential_exp = float(essential_sub["expenditure_amount_rm"].sum())

        return {
            "decile": decile,
            "total_monthly_expenditure_rm": total_exp,
            "essential_expenditure_rm": essential_exp,
            "non_essential_expenditure_rm": total_exp - essential_exp,
            "breakdown": breakdown,
        }


# Global singleton instance
data_service = DataService()
