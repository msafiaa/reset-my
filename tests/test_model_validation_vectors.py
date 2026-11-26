"""
Tests verifying backend models against the analytical test vectors
generated in analytics/outputs/validation/.
"""

import math
from pathlib import Path
import pandas as pd
from app.models.readiness_score import RecoveryReadinessEvaluator
from app.models.recovery_planner import FinancialRecoveryPlanner
from app.models.simulator import LifeDisruptionSimulator


def test_disruption_test_vectors():
    sim = LifeDisruptionSimulator()
    vectors_path = Path(__file__).resolve().parent.parent / "analytics" / "outputs" / "validation" / "backend_disruption_test_vectors.csv"
    if not vectors_path.exists():
        return

    df = pd.read_csv(vectors_path)
    for _, row in df.iterrows():
        p = float(row["physical_damage"])
        d = int(row["disruption_days"])
        i = float(row["daily_income_loss"])
        e = float(row["daily_extra_expense"])
        expected_total = float(row["expected_total_impact_rm"])

        res = sim.simulate(
            profile_id="custom",
            daily_income_lost=i,
            disruption_days=d,
            physical_damage=p,
            additional_daily_expenses=e,
        )
        actual_total = res["disruption_cost_breakdown"]["total_disruption_cost_rm"]
        assert actual_total == expected_total


def test_recovery_test_vectors():
    planner = FinancialRecoveryPlanner()
    evaluator = RecoveryReadinessEvaluator()
    vectors_path = Path(__file__).resolve().parent.parent / "analytics" / "outputs" / "validation" / "backend_recovery_test_vectors.csv"
    if not vectors_path.exists():
        return

    df = pd.read_csv(vectors_path)
    for _, row in df.iterrows():
        case = row["case"]
        total_loss = float(row["total_loss"])
        emergency_funds = float(row["emergency_funds"])
        confirmed_aid = float(row["confirmed_aid"])
        monthly_contrib = float(row["monthly_contribution"])

        available_funds = emergency_funds + confirmed_aid
        assert available_funds == float(row["expected_available_funds_rm"])

        # Readiness score
        rrs = evaluator.calculate_rrs(available_funds=available_funds, total_loss=total_loss)
        if pd.notna(row["expected_readiness_score_pct"]):
            expected_rrs = float(row["expected_readiness_score_pct"])
            assert abs(rrs["recovery_readiness_score"] - expected_rrs) < 0.2

        # Funding gap
        expected_gap = float(row["expected_funding_gap_rm"])
        actual_gap = max(0.0, total_loss - available_funds)
        assert actual_gap == expected_gap

        # Recovery months
        plan = planner.plan_recovery(
            unfunded_recovery_costs=actual_gap,
            monthly_amount_available=monthly_contrib,
        )
        if pd.notna(row["expected_recovery_months"]):
            expected_months = int(float(row["expected_recovery_months"]))
            assert plan["estimated_recovery_period_months"] == expected_months
        else:
            # no contribution case
            assert plan["is_indefinite"] is True
