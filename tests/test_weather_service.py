"""
Unit tests for Weather Intelligence Service.
"""

from app.services.weather_service import WeatherIntelligenceService


def test_weather_service_states():
    ws = WeatherIntelligenceService()
    states = ws.get_supported_states()
    assert len(states) == 16
    names = [s["name"] for s in states]
    assert "Kelantan" in names
    assert "Selangor" in names
    assert "W.P. Kuala Lumpur" in names


def test_weather_service_warnings():
    ws = WeatherIntelligenceService()
    warnings = ws.get_weather_warnings()
    assert "warnings" in warnings
    assert len(warnings["warnings"]) >= 1
    w1 = warnings["warnings"][0]
    assert "level" in w1
    assert "recommended_simulator_parameters" in w1


def test_weather_service_forecast_state():
    ws = WeatherIntelligenceService()
    res = ws.get_forecast_for_state("Kelantan")
    assert "forecast" in res
    assert "seven_day_forecast" in res["forecast"]
    assert len(res["forecast"]["seven_day_forecast"]) == 7
    assert len(res["preparedness_guidance"]) >= 2
