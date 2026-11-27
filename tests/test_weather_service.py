"""
Unit tests for Weather Intelligence Service.
"""

from app.services.weather_service import WeatherIntelligenceService
import pytest


def test_weather_service_states():
    ws = WeatherIntelligenceService()
    states = ws.get_supported_states()
    assert len(states) == 16
    names = [s["name"] for s in states]
    assert "Kelantan" in names
    assert "Selangor" in names
    assert "W.P. Kuala Lumpur" in names


def test_weather_service_warnings(monkeypatch):
    monkeypatch.setattr("app.services.weather_service.requests.get", lambda *args, **kwargs: type(
        "Response", (), {"status_code": 503}
    )())
    ws = WeatherIntelligenceService()
    warnings = ws.get_weather_warnings()
    assert "warnings" in warnings
    assert len(warnings["warnings"]) >= 1
    w1 = warnings["warnings"][0]
    assert "level" in w1
    assert "recommended_simulator_parameters" in w1


def test_empty_live_feed_is_not_replaced_with_scenarios(monkeypatch):
    class Response:
        status_code = 200

        def json(self):
            return []

    monkeypatch.setattr("app.services.weather_service.requests.get", lambda *args, **kwargs: Response())
    assert WeatherIntelligenceService().get_weather_warnings()["warnings"] == []


def test_marine_warning_keeps_bulletin_sections_and_original_content():
    body = (
        "SECTION A: MALAYSIAN WATERS\n"
        "1) THUNDERSTORM WARNING\n"
        "Thunderstorms are expected over the waters of Johor • N. Sembilan until "
        "1:00 PM; Thursday, 12 November 2026.\n\n"
        "This condition may cause strong winds up to 50 kmph and rough seas with wave height up to 3.5 metres.\n"
        "SECTION B: SHIPPING\n"
        "1) STRONG WINDS AND ROUGH SEAS (THIRD CATEGORY)\n"
        "Strong winds over 60 kmph with waves exceeding 4.5 metres are expected over the "
        "water of Reef North until Friday, 13 November 2026.\n"
        "A route may depart from Kelantan."
    )
    item = {
        "warning_issue": {"title_en": "Third Category Warning on Strong Winds and Rough Seas"},
        "heading_en": "Strong Winds and Rough Seas",
        "valid_from": "2026-11-12T08:45:00",
        "text_en": body,
        "instruction_en": "Check local port advisories.",
        "text_bm": "Teks rasmi.\nBaris kedua.",
    }
    warning, = WeatherIntelligenceService()._normalize_live_warnings([item])
    assert warning["level"] == "Third Category"
    assert warning["valid_from"] == item["valid_from"]
    coastal, shipping = warning["sections"]
    assert coastal["areas"] == ["Waters of Johor", "Waters of N. Sembilan"]
    assert shipping["areas"] == ["Waters of Reef North"]
    assert coastal["period"] == "Until 1:00 PM; Thursday, 12 November 2026"
    assert shipping["period"] == "Until Friday, 13 November 2026"
    assert [metric["value"] for metric in coastal["metrics"]] == ["up to 50 kmph", "up to 3.5 metres"]
    assert [metric["value"] for metric in shipping["metrics"]] == ["over 60 kmph", "exceeding 4.5 metres"]
    assert warning["official_warning"]["en"] == [
        item["warning_issue"]["title_en"], item["heading_en"], body, item["instruction_en"],
    ]
    assert warning["official_warning"]["bm"] == [item["text_bm"]]


@pytest.mark.parametrize(("title", "level"), [
    ("Thunderstorm Warning", None),
    ("Continuous Rain Warning (Alert)", "Waspada (Yellow Alert)"),
    ("Continuous Rain Warning (Severe)", "Buruk (Orange Alert)"),
    ("Continuous Rain Warning (Danger)", "Bahaya (Red Alert)"),
])
def test_severity_uses_explicit_category_and_missing_validity_stays_missing(title, level):
    warning, = WeatherIntelligenceService()._normalize_live_warnings([{
        "warning_issue": {"title_en": title},
        "text_en": "Heavy rain is expected in W.P. Kuala Lumpur • Selangor (Gombak, Petaling).",
    }])
    assert warning["level"] == level
    assert warning["valid_until"] is None
    assert warning["affected_areas"] == ["W.P. Kuala Lumpur", "Selangor (Gombak, Petaling)"]
    assert warning["sections"][0]["metrics"] == []


def test_structured_location_has_priority_and_rainfall_units_are_preserved():
    warning, = WeatherIntelligenceService()._normalize_live_warnings([{
        "affected_areas": ["Johor (Kluang)"],
        "text_en": "Rainfall exceeding 150 mm within 24 hours is expected in Johor.",
    }])
    assert warning["affected_areas"] == ["Johor (Kluang)"]
    assert warning["sections"][0]["metrics"] == [
        {"label": "Rainfall", "value": "exceeding 150 mm within 24 hours"},
    ]


def test_weather_service_forecast_state():
    ws = WeatherIntelligenceService()
    res = ws.get_forecast_for_state("Kelantan")
    assert "forecast" in res
    assert "seven_day_forecast" in res["forecast"]
    assert len(res["forecast"]["seven_day_forecast"]) == 7
    assert len(res["preparedness_guidance"]) >= 2
