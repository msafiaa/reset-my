# RESET MY — System Architecture & Backend Technical Specification

**System:** RESET MY — Malaysia's Disaster Disruption & Recovery Intelligence System  
**Component:** Backend Application, Analytical Models, and RESTful API  
**Architecture:** Full-Stack Data & Intelligence Architecture  
**Tech Stack:** Python 3.14+, Flask 3.1, Pandas 3.0, Requests, Pytest, Vanilla JS / CSS Design System.

---

## 1. High-Level Architectural Overview

RESET MY is engineered with a modular, decoupled micro-architecture that bridges national-level macroeconomic datasets with personalized, micro-level scenario simulations:

```
+-------------------------------------------------------------------------------+
|                             DATA INGESTION TIER                               |
|                                                                               |
|   DOSM Flood Reports    DOSM Income & Wages    METMalaysia Open Weather API   |
|     (2021-2025)             (2021-2025)             (api.data.gov.my)         |
+-------------------------------------------------------------------------------+
                                      |
                                      v
+-------------------------------------------------------------------------------+
|                       DATA SERVICE & PREPROCESSING LAYER                      |
|                                                                               |
|   app/services/data_service.py       app/services/weather_service.py          |
|   * In-Memory DataFrame Caching      * 15-Min TTL Caching                     |
|   * Decile & Percentile Lookup       * Live Schema Normalization              |
|   * Affordability Disparity Matrix   * High-Fidelity Fallback Resiliency      |
+-------------------------------------------------------------------------------+
                                      |
                                      v
+-------------------------------------------------------------------------------+
|                        ANALYTICAL & SIMULATION ENGINES                        |
|                                                                               |
|   app/models/simulator.py            app/models/readiness_score.py            |
|   * L = P + D*I + D*E                * RRS = min(100, F/L * 100)              |
|   * Cascading Domino Explorer        * 5-Tier Vulnerability Grading           |
|                                                                               |
|   app/models/recovery_planner.py     app/models/community_lab.py              |
|   * Multi-Month Trajectory T=ceil(R/M)* Macro Demand & Budget Gap             |
|   * 4-Phase Recovery Roadmap         * 4 Allocation Strategy Algorithms       |
+-------------------------------------------------------------------------------+
                                      |
                                      v
+-------------------------------------------------------------------------------+
|                             RESTful API BLUEPRINT                             |
|                                                                               |
|   app/api/routes.py (Flask Blueprint: /api/*)                                  |
|   * CORS Enabled for cross-origin integration with frontend frameworks        |
|   * Clean JSON contracts with error-handling and input validation             |
+-------------------------------------------------------------------------------+
                    /                                   \
                   /                                     \
                  v                                       v
+-----------------------------------+   +---------------------------------------+
|   FRONTEND WEB INTERFACE          |   |       POWER BI DASHBOARD              |
|   * app/templates/index.html      |   |   * Historical Damage KPI Visuals     |
|   * app/static/js/main.js         |   |   * Decile Affordability Scatter Plots|
|   * app/static/css/style.css      |   |   * DAX Measures: RRS & Loss Ratios   |
+-----------------------------------+   +---------------------------------------+
```

---

## 2. Directory Structure

```
reset-my/
├── app/
│   ├── __init__.py                # Flask Application Factory & CORS configuration
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # RESTful API Endpoints (/api/*)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── simulator.py           # Life Disruption Simulator & Domino Engine
│   │   ├── readiness_score.py     # Recovery Readiness Score (RRS)
│   │   ├── recovery_planner.py    # Financial Recovery Planner & Timeline
│   │   └── community_lab.py       # Community Recovery Lab Optimization
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_service.py        # DOSM Data loader, query & benchmarks
│   │   └── weather_service.py     # METMalaysia Weather API & Caching
│   ├── static/
│   │   ├── css/style.css          # Design system & responsive styles
│   │   └── js/main.js             # Client-side controller & async fetch
│   └── templates/
│       └── index.html             # Multi-tab interactive user interface
├── data/
│   └── processed/                 # Authentic official Malaysian datasets
│       ├── dosm_flood_losses_2021_2025.csv
│       ├── dosm_salaries_occupation_2021_2025.csv
│       ├── dosm_household_expenditure_2022_2024.csv
│       ├── dosm_household_income_deciles_2022_2024.csv
│       ├── dosm_household_income_percentiles_2022_2024.csv
│       └── dosm_demographics_population_2021_2025.csv
├── docs/                          # Comprehensive Datathon documentation
│   ├── ANALYTICAL_METHODOLOGY.md
│   ├── SYSTEM_ARCHITECTURE.md
│   └── DECISION_CRITERIA.md
├── tests/                         # Pytest test suite (25 automated tests)
│   ├── __init__.py
│   ├── test_data_service.py
│   ├── test_simulator.py
│   ├── test_readiness_score.py
│   ├── test_recovery_planner.py
│   ├── test_community_lab.py
│   ├── test_weather_service.py
│   └── test_api_endpoints.py
├── pytest.ini                     # Pytest path configuration
├── requirements.txt               # Dependencies list
├── run.py                         # Application runner script
└── README.md                      # Team onboarding and GitHub overview
```

---

## 3. RESTful API Contract Specification

### 3.1 `POST /api/simulator/calculate`
Executes personal disaster disruption simulation and cascading domino analysis.
* **Payload:**
```json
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
```
* **Response (Excerpt):**
```json
{
  "status": "success",
  "data": {
    "disruption_cost_breakdown": {
      "physical_damage_rm": 4500.0,
      "income_loss_rm": 1400.0,
      "additional_expenses_rm": 600.0,
      "total_disruption_cost_rm": 6500.0
    },
    "recovery_funds_breakdown": {
      "emergency_savings_rm": 3500.0,
      "assumed_assistance_rm": 1000.0,
      "total_available_funds_rm": 4500.0
    },
    "financial_position": {
      "funding_gap_rm": 2000.0,
      "surplus_rm": 0.0,
      "coverage_pct": 69.2,
      "is_fully_covered": false
    },
    "recovery_readiness_assessment": {
      "recovery_readiness_score": 69.2,
      "readiness_grade": "C",
      "tier": {
        "name": "Moderate Recovery Buffer",
        "code": "MODERATE_BUFFER",
        "color_hex": "#ca8a04"
      }
    },
    "domino_effects": {
      "cascading_disruption_index": 54.3,
      "cascade_chain": [...]
    }
  }
}
```

### 3.2 `POST /api/recovery/plan`
Generates repayment / savings replenishment schedule.
* **Payload:**
```json
{
  "unfunded_recovery_costs": 6000.0,
  "additional_financial_assistance": 1000.0,
  "monthly_amount_available": 500.0
}
```
* **Response:**
```json
{
  "status": "success",
  "data": {
    "remaining_funding_requirement_rm": 5000.0,
    "estimated_recovery_period_months": 10,
    "key_milestones": [
      {"month": 0, "pct_recovered": 0.0, "milestone": "Disruption Onset"},
      {"month": 3, "pct_recovered": 30.0, "milestone": "Month 3 Repayment"},
      {"month": 5, "pct_recovered": 50.0, "milestone": "50% Halfway Milestone"},
      {"month": 8, "pct_recovered": 80.0, "milestone": "75% Substantial Stability"},
      {"month": 10, "pct_recovered": 100.0, "milestone": "100% Financial Recovery Achieved"}
    ],
    "stress_scenarios": {
      "conservative_inflation_scenario": {"estimated_recovery_months": 13},
      "accelerated_support_scenario": {"estimated_recovery_months": 8}
    },
    "recovery_checklist": [...]
  }
}
```

### 3.3 `POST /api/community/allocate`
Evaluates disaster assistance distribution under budget constraint.
* **Payload:**
```json
{
  "affected_households": 500,
  "available_budget": 1000000.0,
  "avg_physical_damage": 5000.0,
  "avg_disruption_days": 10,
  "pct_b40": 60.0,
  "pct_m40": 30.0,
  "pct_t20": 10.0
}
```
* **Response:**
Provides comparative analysis across 4 strategies (Flat Grant, Vulnerability-Weighted, Damage-Proportional, RESET Hybrid Optimum).

---

## 4. Resilience & Fault-Tolerance Architecture

1. **Dual-Mode Weather Ingestion:**
   * Primary: Queries official METMalaysia Open API (`https://api.data.gov.my/weather/warning` & `/forecast`).
   * Fallback: If external API times out or throws HTTP 5xx, the service seamlessly falls back to pre-compiled meteorological monsoon data covering all 16 Malaysian states/territories with zero downtime.
2. **In-Memory TTL Caching:**
   * Prevents API rate-limiting by caching weather data for 900 seconds (15 minutes).
3. **CORS Headers (`flask-cors`):**
   * Configured with wildcard origin for `/api/*` to support external client applications (React, Vue, or separate frontend builds) without browser security errors.
