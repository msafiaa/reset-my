"""
Unit tests for Life Disruption Simulator and Domino Effect Engine.
"""

from app.models.simulator import LifeDisruptionSimulator


def test_simulator_presets():
    sim = LifeDisruptionSimulator()
    presets = sim.get_preset_profiles()
    assert len(presets) == 4
    ids = [p["profile_id"] for p in presets]
    assert "working_household" in ids
    assert "gig_worker" in ids
    assert "small_business" in ids
    assert "student" in ids


def test_simulator_basic_calculation():
    sim = LifeDisruptionSimulator()
    # Scenario: Daily income = RM 120, Disruption = 10 days, Physical damage = RM 4000,
    # Additional expenses = RM 60/day, Savings = RM 3500, Assistance = RM 1000
    res = sim.simulate(
        profile_id="custom",
        daily_income_lost=120.0,
        disruption_days=10,
        physical_damage=4000.0,
        additional_daily_expenses=60.0,
        emergency_savings=3500.0,
        assumed_financial_assistance=1000.0,
    )

    cost = res["disruption_cost_breakdown"]
    # Income loss: 10 * 120 = 1200
    assert cost["income_loss_rm"] == 1200.0
    # Additional expenses: 10 * 60 = 600
    assert cost["additional_expenses_rm"] == 600.0
    # Total disruption cost: 4000 + 1200 + 600 = 5800
    assert cost["total_disruption_cost_rm"] == 5800.0

    funds = res["recovery_funds_breakdown"]
    # Available funds: 3500 + 1000 = 4500
    assert funds["total_available_funds_rm"] == 4500.0

    pos = res["financial_position"]
    # Funding gap: 5800 - 4500 = 1300
    assert pos["funding_gap_rm"] == 1300.0
    assert pos["is_fully_covered"] is False


def test_simulator_domino_effects():
    sim = LifeDisruptionSimulator()
    res = sim.simulate(
        profile_id="gig_worker",
        daily_income_lost=150.0,
        disruption_days=14,
        physical_damage=3000.0,
        additional_daily_expenses=50.0,
        emergency_savings=1000.0,
        assumed_financial_assistance=1000.0,
    )
    domino = res["domino_effects"]
    assert "cascading_disruption_index" in domino
    assert len(domino["cascade_chain"]) == 4
    assert domino["debt_spiral_risk_score"] > 0
    assert domino["productive_asset_risk_score"] > 0


def test_simulator_fully_covered_scenario():
    sim = LifeDisruptionSimulator()
    res = sim.simulate(
        profile_id="custom",
        daily_income_lost=50.0,
        disruption_days=3,
        physical_damage=500.0,
        additional_daily_expenses=20.0,
        emergency_savings=5000.0,
        assumed_financial_assistance=1000.0,
    )
    pos = res["financial_position"]
    assert pos["funding_gap_rm"] == 0.0
    assert pos["is_fully_covered"] is True
    assert pos["surplus_rm"] > 0.0
