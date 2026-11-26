"""
Unit tests for Recovery Readiness Score (RRS).
"""

from app.models.readiness_score import RecoveryReadinessEvaluator


def test_rrs_formula_and_tiers():
    evaluator = RecoveryReadinessEvaluator()

    # Case 1: Severe Crisis (< 25%)
    res1 = evaluator.calculate_rrs(available_funds=1000, total_loss=10000)
    assert res1["recovery_readiness_score"] == 10.0
    assert res1["readiness_grade"] == "E"
    assert res1["tier"]["code"] == "CRISIS"

    # Case 2: Substantial Gap (25% - 49.9%)
    res2 = evaluator.calculate_rrs(available_funds=4500, total_loss=10000)
    assert res2["recovery_readiness_score"] == 45.0
    assert res2["readiness_grade"] == "D"
    assert res2["tier"]["code"] == "SUBSTANTIAL_GAP"

    # Case 3: Moderate Buffer (50% - 74.9%)
    res3 = evaluator.calculate_rrs(available_funds=6000, total_loss=10000)
    assert res3["recovery_readiness_score"] == 60.0
    assert res3["readiness_grade"] == "C"
    assert res3["tier"]["code"] == "MODERATE_BUFFER"

    # Case 4: Near Resilient (75% - 99.9%)
    res4 = evaluator.calculate_rrs(available_funds=8500, total_loss=10000)
    assert res4["recovery_readiness_score"] == 85.0
    assert res4["readiness_grade"] == "B"
    assert res4["tier"]["code"] == "NEAR_RESILIENT"

    # Case 5: Fully Resilient (100%)
    res5 = evaluator.calculate_rrs(available_funds=15000, total_loss=10000)
    assert res5["recovery_readiness_score"] == 100.0
    assert res5["readiness_grade"] == "A"
    assert res5["tier"]["code"] == "RESILIENT"
    assert res5["financial_summary"]["is_fully_covered"] is True


def test_rrs_boundary_conditions():
    evaluator = RecoveryReadinessEvaluator()

    # Zero loss
    res_zero_loss = evaluator.calculate_rrs(available_funds=5000, total_loss=0)
    assert res_zero_loss["recovery_readiness_score"] == 100.0

    # Zero funds
    res_zero_funds = evaluator.calculate_rrs(available_funds=0, total_loss=5000)
    assert res_zero_funds["recovery_readiness_score"] == 0.0
    assert res_zero_funds["tier"]["code"] == "CRISIS"


def test_rrs_burden_multiples():
    evaluator = RecoveryReadinessEvaluator()
    res = evaluator.calculate_rrs(available_funds=3000, total_loss=6000, monthly_income=3000)
    burden = res["burden_context"]
    assert burden is not None
    assert burden["loss_in_months_of_income"] == 2.0
    assert burden["loss_as_pct_of_annual_income"] == round((6000 / 36000) * 100, 1)
