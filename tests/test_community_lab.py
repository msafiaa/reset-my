"""
Unit tests for Community Recovery Lab.
"""

from app.models.community_lab import CommunityRecoveryLab


def test_community_lab_simulation():
    lab = CommunityRecoveryLab()
    res = lab.simulate_community_recovery(
        affected_households=500,
        available_budget_rm=1_000_000.0,
        avg_physical_damage_rm=5000.0,
        avg_disruption_days=10,
        avg_daily_income_lost_rm=100.0,
        avg_additional_daily_expenses_rm=50.0,
        pct_b40=60.0,
        pct_m40=30.0,
        pct_t20=10.0,
    )

    over = res["community_overview"]
    assert over["affected_households"] == 500
    # Avg loss per hh: 5000 + (10 * 100) + (10 * 50) = 6500
    assert over["disaster_severity"]["avg_total_loss_per_household_rm"] == 6500.0
    # Total demand: 500 * 6500 = 3,250,000
    assert over["disaster_severity"]["total_community_disaster_loss_rm"] == 3_250_000.0

    # Macro coverage: 1,000,000 / 3,250,000 = ~30.8%
    assert over["funding_status"]["overall_budget_coverage_pct"] > 30.0

    # 4 strategies evaluated
    strats = res["strategies_comparison"]
    assert len(strats) == 4

    # Verify RESET Hybrid Optimum provides higher loss coverage for B40 than Flat Universal
    hybrid = next(s for s in strats if "Hybrid" in s["strategy_name"])
    flat = next(s for s in strats if "Universal" in s["strategy_name"])

    assert hybrid["b40_coverage_pct"] > flat["b40_coverage_pct"]
    assert hybrid["equity_score_out_of_100"] > flat["equity_score_out_of_100"]
