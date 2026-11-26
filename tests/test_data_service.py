"""
Test suite for DataService and DOSM datasets.
"""

from app.services.data_service import DataService


def test_data_service_loads_flood_summary():
    ds = DataService()
    summary = ds.get_national_flood_summary()

    assert "kpis" in summary
    assert summary["kpis"]["total_loss_2025_rm"] == 636_900_000
    assert summary["kpis"]["infra_loss_2025_rm"] == 380_200_000
    assert len(summary["annual_totals"]) == 5
    assert len(summary["categories_2025"]) >= 6
    assert len(summary["states_2025"]) >= 10


def test_data_service_salaries_and_deciles():
    ds = DataService()
    salaries = ds.get_salary_by_occupation(2025)
    assert len(salaries) == 9

    deciles = ds.get_income_deciles(2024)
    assert len(deciles) >= 10


def test_data_service_benchmark_for_income():
    ds = DataService()
    b1 = ds.get_benchmark_for_income(2500)
    assert b1["matched_decile"] in ["D1", "D2"]
    assert b1["broad_group"] == "B40"

    b2 = ds.get_benchmark_for_income(7500)
    assert b2["broad_group"] == "M40"

    b3 = ds.get_benchmark_for_income(18000)
    assert b3["broad_group"] == "T20"


def test_data_service_disaster_affordability():
    ds = DataService()
    aff = ds.calculate_disaster_affordability(5000)
    assert "decile_breakdown" in aff
    assert len(aff["decile_breakdown"]) == 10
    # D1 months must be significantly higher than D10 months
    d1 = aff["decile_breakdown"][0]
    d10 = aff["decile_breakdown"][-1]
    assert d1["months_of_income_required"] > d10["months_of_income_required"]
    assert aff["disparity_ratio_d1_to_d10"] > 5.0
