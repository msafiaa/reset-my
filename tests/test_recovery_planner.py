"""
Unit tests for Financial Recovery Planner.
"""

from app.models.recovery_planner import FinancialRecoveryPlanner


def test_recovery_planner_standard_timeline():
    # Example from competition specification:
    # Unfunded = RM 6,000, Add Assistance = RM 1,000 => Remaining = RM 5,000
    # Monthly contribution = RM 500 => Estimated Period = 10 months
    planner = FinancialRecoveryPlanner()
    res = planner.plan_recovery(
        unfunded_recovery_costs=6000.0,
        additional_financial_assistance=1000.0,
        monthly_amount_available=500.0,
    )

    assert res["remaining_funding_requirement_rm"] == 5000.0
    assert res["estimated_recovery_period_months"] == 10
    assert len(res["recovery_timeline"]) == 11  # Month 0 through Month 10

    # Verify milestones
    m0 = res["recovery_timeline"][0]
    assert m0["month"] == 0
    assert m0["pct_recovered"] == 0.0

    m10 = res["recovery_timeline"][-1]
    assert m10["month"] == 10
    assert m10["pct_recovered"] == 100.0
    assert m10["remaining_gap_rm"] == 0.0


def test_recovery_planner_zero_remaining():
    planner = FinancialRecoveryPlanner()
    res = planner.plan_recovery(
        unfunded_recovery_costs=2000.0,
        additional_financial_assistance=2500.0,
        monthly_amount_available=500.0,
    )
    assert res["remaining_funding_requirement_rm"] == 0.0
    assert res["estimated_recovery_period_months"] == 0


def test_recovery_planner_stress_scenarios_and_checklist():
    planner = FinancialRecoveryPlanner()
    res = planner.plan_recovery(
        unfunded_recovery_costs=8000.0,
        additional_financial_assistance=1000.0,
        monthly_amount_available=700.0,
    )
    assert "conservative_inflation_scenario" in res["stress_scenarios"]
    assert "accelerated_support_scenario" in res["stress_scenarios"]
    assert len(res["recovery_checklist"]) == 4  # 4 phases
