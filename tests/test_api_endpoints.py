"""
Integration tests for Flask API endpoints.
"""

import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "online"
    assert data["system"] == "RESET MY"


def test_web_routes(client):
    res_index = client.get("/")
    assert res_index.status_code == 200
    assert b"Disaster Disruption & Recovery Intelligence" in res_index.data

    res_about = client.get("/about")
    assert res_about.status_code == 200
    assert b"About RESET MY" in res_about.data


def test_simulator_calculate_endpoint(client):
    payload = {
        "profile_id": "working_household",
        "daily_income_lost": 120.0,
        "disruption_days": 10,
        "physical_damage": 4000.0,
        "additional_daily_expenses": 60.0,
        "emergency_savings": 3500.0,
        "assumed_financial_assistance": 1000.0,
    }
    res = client.post("/api/simulator/calculate", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "success"
    sim_data = data["data"]
    assert sim_data["disruption_cost_breakdown"]["total_disruption_cost_rm"] == 5800.0
    assert sim_data["financial_position"]["funding_gap_rm"] == 1300.0
    assert "recovery_readiness_assessment" in sim_data


def test_readiness_score_endpoint(client):
    payload = {
        "available_funds": 4500.0,
        "total_loss": 5800.0,
        "monthly_income": 3000.0,
    }
    res = client.post("/api/readiness/score", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "success"
    score_data = data["data"]
    assert score_data["recovery_readiness_score"] == 77.6
    assert score_data["readiness_grade"] == "B"


def test_recovery_plan_endpoint(client):
    payload = {
        "unfunded_recovery_costs": 6000.0,
        "additional_financial_assistance": 1000.0,
        "monthly_amount_available": 500.0,
    }
    res = client.post("/api/recovery/plan", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "success"
    plan_data = data["data"]
    assert plan_data["estimated_recovery_period_months"] == 10


def test_community_allocate_endpoint(client):
    payload = {
        "affected_households": 200,
        "available_budget": 500000.0,
        "avg_physical_damage": 4000.0,
        "avg_disruption_days": 8,
    }
    res = client.post("/api/community/allocate", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "success"
    assert "strategies_comparison" in data["data"]


def test_weather_endpoints(client):
    res_states = client.get("/api/weather/states")
    assert res_states.status_code == 200

    res_warnings = client.get("/api/weather/warnings")
    assert res_warnings.status_code == 200

    res_forecast = client.get("/api/weather/forecast?state=Kelantan")
    assert res_forecast.status_code == 200


def test_analytics_endpoints(client):
    res_ov = client.get("/api/analytics/overview")
    assert res_ov.status_code == 200
    assert res_ov.get_json()["data"]["kpis"]["total_loss_2025_rm"] == 636_900_000

    res_aff = client.get("/api/analytics/disaster-affordability?loss_rm=5000")
    assert res_aff.status_code == 200
    assert len(res_aff.get_json()["data"]["decile_breakdown"]) == 10
