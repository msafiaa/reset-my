"""
RESET MY - RESTful API Blueprint
Exposes all analytical, simulation, scoring, planning, and weather endpoints.
Fully documented with JSON payloads and CORS-ready for client application integration.
"""

from flask import Blueprint, jsonify, request
from app.models.community_lab import CommunityRecoveryLab
from app.models.readiness_score import RecoveryReadinessEvaluator
from app.models.recovery_planner import FinancialRecoveryPlanner
from app.models.simulator import LifeDisruptionSimulator
from app.services.data_service import data_service
from app.services.weather_service import WeatherIntelligenceService

api_bp = Blueprint("api", __name__, url_prefix="/api")

# Instantiate models and services
simulator = LifeDisruptionSimulator(data_service=data_service)
readiness_evaluator = RecoveryReadinessEvaluator(data_service=data_service)
recovery_planner = FinancialRecoveryPlanner()
community_lab = CommunityRecoveryLab()
weather_service = WeatherIntelligenceService()


# ------------------------------------------------------------------------------
# System Health & Metadata
# ------------------------------------------------------------------------------
@api_bp.route("/health", methods=["GET"])
def health():
    """Healthcheck endpoint."""
    return jsonify({
        "status": "online",
        "system": "RESET MY",
        "tagline": "The rain stops. The consequences don't.",
        "version": "1.0.0",
        "competition": "Malaysia Data Innovation Talent Datathon 2026 (MDIT 2026)",
    })


# ------------------------------------------------------------------------------
# Module 3 & 4: Life Disruption Simulator & Domino Effect
# ------------------------------------------------------------------------------
@api_bp.route("/simulator/profiles", methods=["GET"])
def get_profiles():
    """Get all calibrated preset profiles for the simulator."""
    return jsonify({
        "status": "success",
        "profiles": simulator.get_preset_profiles(),
    })


@api_bp.route("/simulator/calculate", methods=["POST"])
def calculate_simulation():
    """
    Simulate personal disaster disruption consequences.
    JSON Body:
    {
        "profile_id": "working_household",
        "daily_income_lost": 140.0,
        "disruption_days": 10,
        "physical_damage": 4500.0,
        "additional_daily_expenses": 60.0,
        "emergency_savings": 3500.0,
        "assumed_financial_assistance": 1000.0,
        "other_recovery_funds": 0.0,
        "monthly_fixed_commitments": 2800.0
    }
    """
    data = request.get_json(silent=True) or {}

    profile_id = data.get("profile_id", "custom")
    daily_income = float(data.get("daily_income_lost", 120.0))
    days = int(data.get("disruption_days", 10))
    phys_dmg = float(data.get("physical_damage", 4000.0))
    extra_exp = float(data.get("additional_daily_expenses", 60.0))
    savings = float(data.get("emergency_savings", 3500.0))
    assistance = float(data.get("assumed_financial_assistance", 1000.0))
    other_funds = float(data.get("other_recovery_funds", 0.0))
    monthly_commitments = data.get("monthly_fixed_commitments")
    if monthly_commitments is not None:
        monthly_commitments = float(monthly_commitments)

    result = simulator.simulate(
        profile_id=profile_id,
        daily_income_lost=daily_income,
        disruption_days=days,
        physical_damage=phys_dmg,
        additional_daily_expenses=extra_exp,
        emergency_savings=savings,
        assumed_financial_assistance=assistance,
        other_recovery_funds=other_funds,
        monthly_fixed_commitments=monthly_commitments,
    )

    # Attach RRS score directly for convenience
    total_loss = result["disruption_cost_breakdown"]["total_disruption_cost_rm"]
    avail_funds = result["recovery_funds_breakdown"]["total_available_funds_rm"]
    est_monthly_inc = daily_income * 24 if daily_income > 0 else 3000.0

    rrs_data = readiness_evaluator.calculate_rrs(
        available_funds=avail_funds,
        total_loss=total_loss,
        monthly_income=est_monthly_inc,
    )
    result["recovery_readiness_assessment"] = rrs_data

    return jsonify({"status": "success", "data": result})


# ------------------------------------------------------------------------------
# Section 7: Recovery Readiness Score (RRS)
# ------------------------------------------------------------------------------
@api_bp.route("/readiness/score", methods=["POST"])
def calculate_rrs_endpoint():
    """
    Calculate Recovery Readiness Score standalone.
    JSON Body:
    {
        "available_funds": 4500.0,
        "total_loss": 5800.0,
        "monthly_income": 3500.0
    }
    """
    data = request.get_json(silent=True) or {}
    available_funds = float(data.get("available_funds", 0.0))
    total_loss = float(data.get("total_loss", 0.0))
    monthly_income = data.get("monthly_income")
    if monthly_income is not None:
        monthly_income = float(monthly_income)

    result = readiness_evaluator.calculate_rrs(
        available_funds=available_funds,
        total_loss=total_loss,
        monthly_income=monthly_income,
    )
    return jsonify({"status": "success", "data": result})


# ------------------------------------------------------------------------------
# Module 5: RESET Recovery Planner
# ------------------------------------------------------------------------------
@api_bp.route("/recovery/plan", methods=["POST"])
def plan_recovery_endpoint():
    """
    Calculate financial recovery timeline and milestones.
    JSON Body:
    {
        "unfunded_recovery_costs": 6000.0,
        "additional_financial_assistance": 1000.0,
        "monthly_amount_available": 500.0
    }
    """
    data = request.get_json(silent=True) or {}
    unfunded = float(data.get("unfunded_recovery_costs", 5000.0))
    add_assist = float(data.get("additional_financial_assistance", 0.0))
    monthly_avail = float(data.get("monthly_amount_available", 500.0))

    result = recovery_planner.plan_recovery(
        unfunded_recovery_costs=unfunded,
        additional_financial_assistance=add_assist,
        monthly_amount_available=monthly_avail,
    )
    return jsonify({"status": "success", "data": result})


# ------------------------------------------------------------------------------
# Module 6: Community Recovery Lab
# ------------------------------------------------------------------------------
@api_bp.route("/community/allocate", methods=["POST"])
def allocate_community_relief():
    """
    Simulate disaster relief allocation for an entire community.
    JSON Body:
    {
        "affected_households": 500,
        "available_budget": 1000000.0,
        "avg_physical_damage": 5000.0,
        "avg_disruption_days": 10,
        "avg_daily_income_lost": 100.0,
        "avg_additional_daily_expenses": 50.0,
        "pct_b40": 60.0,
        "pct_m40": 30.0,
        "pct_t20": 10.0
    }
    """
    data = request.get_json(silent=True) or {}
    n_hh = int(data.get("affected_households", 500))
    budget = float(data.get("available_budget", 1_000_000.0))
    phys_dmg = float(data.get("avg_physical_damage", 5000.0))
    days = int(data.get("avg_disruption_days", 10))
    daily_inc = float(data.get("avg_daily_income_lost", 100.0))
    daily_exp = float(data.get("avg_additional_daily_expenses", 50.0))
    pct_b = float(data.get("pct_b40", 60.0))
    pct_m = float(data.get("pct_m40", 30.0))
    pct_t = float(data.get("pct_t20", 10.0))

    result = community_lab.simulate_community_recovery(
        affected_households=n_hh,
        available_budget_rm=budget,
        avg_physical_damage_rm=phys_dmg,
        avg_disruption_days=days,
        avg_daily_income_lost_rm=daily_inc,
        avg_additional_daily_expenses_rm=daily_exp,
        pct_b40=pct_b,
        pct_m40=pct_m,
        pct_t20=pct_t,
    )
    return jsonify({"status": "success", "data": result})


# ------------------------------------------------------------------------------
# Module 2: METMalaysia Weather Intelligence
# ------------------------------------------------------------------------------
@api_bp.route("/weather/states", methods=["GET"])
def get_weather_states():
    """Return all supported Malaysian states and territories."""
    return jsonify({
        "status": "success",
        "states": weather_service.get_supported_states(),
    })


@api_bp.route("/weather/warnings", methods=["GET"])
def get_weather_warnings():
    """Return active METMalaysia weather warnings and alert levels."""
    warnings = weather_service.get_weather_warnings()
    return jsonify({"status": "success", "data": warnings})


@api_bp.route("/weather/forecast", methods=["GET"])
def get_weather_forecast():
    """
    Return 7-day forecast and preparedness guidance for a state.
    Query param: state (e.g. ?state=Kelantan)
    """
    state_param = request.args.get("state", "Kelantan")
    forecast_data = weather_service.get_forecast_for_state(state_param)
    return jsonify({"status": "success", "data": forecast_data})


# ------------------------------------------------------------------------------
# Module 1 & Analytical Datasets
# ------------------------------------------------------------------------------
@api_bp.route("/analytics/overview", methods=["GET"])
def get_flood_overview():
    """Return historical DOSM flood damage statistics, KPIs, and breakdowns."""
    summary = data_service.get_national_flood_summary()
    return jsonify({"status": "success", "data": summary})


@api_bp.route("/analytics/disaster-affordability", methods=["GET"])
def get_disaster_affordability():
    """
    Calculate disaster affordability ratio across all 10 deciles.
    Query param: loss_rm (default: 5000.0)
    """
    loss_param = float(request.args.get("loss_rm", 5000.0))
    affordability = data_service.calculate_disaster_affordability(loss_param)
    return jsonify({"status": "success", "data": affordability})


@api_bp.route("/analytics/occupations", methods=["GET"])
def get_occupation_wages():
    """Return wages across MASCO occupations."""
    year = int(request.args.get("year", 2025))
    salaries = data_service.get_salary_by_occupation(year)
    return jsonify({"status": "success", "year": year, "data": salaries})


@api_bp.route("/analytics/income-benchmarks", methods=["GET"])
def get_income_benchmarks():
    """Return income deciles and broad categories."""
    year = int(request.args.get("year", 2024))
    deciles = data_service.get_income_deciles(year)
    return jsonify({"status": "success", "year": year, "data": deciles})
