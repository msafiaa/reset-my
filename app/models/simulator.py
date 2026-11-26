"""
RESET MY - Life Disruption Simulator & Domino Effect Model
Module 3 & Module 4 Implementation.
Estimates direct and indirect financial consequences of disaster disruption
and models cascading socioeconomic impacts across distinct persona archetypes.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ProfileArchetype:
    profile_id: str
    name: str
    description: str
    default_daily_income_lost: float
    default_disruption_days: int
    default_physical_damage: float
    default_additional_daily_expenses: float
    default_emergency_savings: float
    default_assumed_assistance: float
    monthly_fixed_commitments: float
    vulnerability_notes: str


# Calibrated Malaysian archetypes based on DOSM 2024/2025 wage and flood data
PRESET_PROFILES: Dict[str, ProfileArchetype] = {
    "working_household": ProfileArchetype(
        profile_id="working_household",
        name="Working Parent Household",
        description="Dual or single earner with dependent children, rent/mortgage, and vehicle commitments.",
        default_daily_income_lost=140.0,
        default_disruption_days=10,
        default_physical_damage=4500.0,
        default_additional_daily_expenses=60.0,
        default_emergency_savings=3500.0,
        default_assumed_assistance=1000.0,  # NADMA Bantuan Wang Ihsan (BWI) baseline
        monthly_fixed_commitments=2800.0,
        vulnerability_notes="High fixed expenditure; disruption affects childcare and school supplies."
    ),
    "gig_worker": ProfileArchetype(
        profile_id="gig_worker",
        name="Gig Economy Worker (Delivery / E-Hailing)",
        description="Daily wage earner relying on personal motorcycle/car with zero paid sick leave or safety net.",
        default_daily_income_lost=120.0,
        default_disruption_days=12,
        default_physical_damage=2500.0,  # Motorcycle engine water ingress, smartphone damage
        default_additional_daily_expenses=45.0,
        default_emergency_savings=1200.0,
        default_assumed_assistance=1000.0,
        monthly_fixed_commitments=1600.0,
        vulnerability_notes="Damaged productive vehicle results in immediate 100% income halt."
    ),
    "small_business": ProfileArchetype(
        profile_id="small_business",
        name="Small Business Owner (MSME)",
        description="Operates ground-floor retail or food stall; faces inventory spoilage, closed days, and continuous rent/payroll.",
        default_daily_income_lost=350.0,
        default_disruption_days=14,
        default_physical_damage=12000.0,  # Stock, refrigeration, shop fittings
        default_additional_daily_expenses=120.0,  # Cleaning, generator fuel, temporary storage
        default_emergency_savings=6000.0,
        default_assumed_assistance=2000.0,
        monthly_fixed_commitments=6500.0,
        vulnerability_notes="Cashflow interruption threatens business continuity and staff retention."
    ),
    "student": ProfileArchetype(
        profile_id="student",
        name="University Student",
        description="Living in off-campus rental with minimal savings; relies on laptop and part-time gig work.",
        default_daily_income_lost=35.0,
        default_disruption_days=8,
        default_physical_damage=2800.0,  # Laptop, phone, textbooks, clothes
        default_additional_daily_expenses=35.0,  # Hostel temporary stay, bought meals
        default_emergency_savings=600.0,
        default_assumed_assistance=500.0,  # University emergency student aid
        monthly_fixed_commitments=850.0,
        vulnerability_notes="Digital device loss halts semester coursework and part-time study income."
    ),
}


class LifeDisruptionSimulator:
    """Core simulation engine calculating personal disruption losses and cascading consequences."""

    def __init__(self, data_service: Optional[Any] = None):
        self.data_service = data_service

    @staticmethod
    def get_preset_profiles() -> List[Dict[str, Any]]:
        """Return all preset archetypes with default scenario parameters."""
        return [
            {
                "profile_id": p.profile_id,
                "name": p.name,
                "description": p.description,
                "defaults": {
                    "daily_net_income_lost": p.default_daily_income_lost,
                    "disruption_days": p.default_disruption_days,
                    "physical_damage": p.default_physical_damage,
                    "additional_daily_expenses": p.default_additional_daily_expenses,
                    "emergency_savings": p.default_emergency_savings,
                    "assumed_financial_assistance": p.default_assumed_assistance,
                    "monthly_fixed_commitments": p.monthly_fixed_commitments,
                },
                "vulnerability_notes": p.vulnerability_notes,
            }
            for p in PRESET_PROFILES.values()
        ]

    def simulate(
        self,
        profile_id: str = "custom",
        daily_income_lost: float = 120.0,
        disruption_days: int = 10,
        physical_damage: float = 4000.0,
        additional_daily_expenses: float = 60.0,
        emergency_savings: float = 3500.0,
        assumed_financial_assistance: float = 1000.0,
        other_recovery_funds: float = 0.0,
        monthly_fixed_commitments: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Execute disaster disruption simulation.

        Mathematical Formulation:
        - Income Loss: L_income = D * I
        - Additional Expenses: L_expenses = D * E
        - Total Disaster Financial Loss: L = P + (D * I) + (D * E)
        - Total Available Recovery Funds: F = S + A + F_other
        - Funding Gap: G = max(0, L - F)
        - Net Fund Position: Surplus = max(0, F - L)
        """
        # Sanitization
        d_days = max(0, int(disruption_days))
        i_daily = max(0.0, float(daily_income_lost))
        p_phys = max(0.0, float(physical_damage))
        e_daily = max(0.0, float(additional_daily_expenses))
        s_sav = max(0.0, float(emergency_savings))
        a_assist = max(0.0, float(assumed_financial_assistance))
        f_other = max(0.0, float(other_recovery_funds))

        # Core calculations
        income_loss = round(d_days * i_daily, 2)
        additional_expenses = round(d_days * e_daily, 2)
        total_loss = round(p_phys + income_loss + additional_expenses, 2)
        total_available_funds = round(s_sav + a_assist + f_other, 2)

        funding_gap = round(max(0.0, total_loss - total_available_funds), 2)
        surplus = round(max(0.0, total_available_funds - total_loss), 2)
        coverage_ratio = round((total_available_funds / total_loss * 100), 1) if total_loss > 0 else 100.0

        # Domino effect modeling
        domino = self._evaluate_domino_effects(
            profile_id=profile_id,
            total_loss=total_loss,
            funding_gap=funding_gap,
            disruption_days=d_days,
            physical_damage=p_phys,
            income_loss=income_loss,
            available_funds=total_available_funds,
            monthly_commitments=monthly_fixed_commitments,
        )

        # Benchmark context if data_service is available
        benchmark = None
        if self.data_service is not None:
            # Estimate monthly income (assuming 24 working days/month)
            est_monthly_income = i_daily * 24 if i_daily > 0 else 2500.0
            benchmark = self.data_service.get_benchmark_for_income(est_monthly_income)

        return {
            "scenario_inputs": {
                "profile_id": profile_id,
                "daily_income_lost_rm": i_daily,
                "disruption_days": d_days,
                "physical_damage_rm": p_phys,
                "additional_daily_expenses_rm": e_daily,
                "emergency_savings_rm": s_sav,
                "assumed_financial_assistance_rm": a_assist,
                "other_recovery_funds_rm": f_other,
            },
            "disruption_cost_breakdown": {
                "physical_damage_rm": p_phys,
                "physical_damage_pct": round((p_phys / total_loss * 100), 1) if total_loss > 0 else 0,
                "income_loss_rm": income_loss,
                "income_loss_pct": round((income_loss / total_loss * 100), 1) if total_loss > 0 else 0,
                "additional_expenses_rm": additional_expenses,
                "additional_expenses_pct": round((additional_expenses / total_loss * 100), 1) if total_loss > 0 else 0,
                "total_disruption_cost_rm": total_loss,
            },
            "recovery_funds_breakdown": {
                "emergency_savings_rm": s_sav,
                "emergency_savings_pct": round((s_sav / total_available_funds * 100), 1) if total_available_funds > 0 else 0,
                "assumed_assistance_rm": a_assist,
                "assumed_assistance_pct": round((a_assist / total_available_funds * 100), 1) if total_available_funds > 0 else 0,
                "other_funds_rm": f_other,
                "other_funds_pct": round((f_other / total_available_funds * 100), 1) if total_available_funds > 0 else 0,
                "total_available_funds_rm": total_available_funds,
            },
            "financial_position": {
                "funding_gap_rm": funding_gap,
                "surplus_rm": surplus,
                "coverage_pct": min(100.0, coverage_ratio),
                "is_fully_covered": funding_gap == 0,
                "summary_message": (
                    "Your available resources fully cover the estimated disaster consequences under this scenario."
                    if funding_gap == 0
                    else f"Your available resources fall short by RM {funding_gap:,.2f}. External relief or structured repayment will be needed."
                ),
            },
            "domino_effects": domino,
            "socioeconomic_benchmark": benchmark,
        }

    def _evaluate_domino_effects(
        self,
        profile_id: str,
        total_loss: float,
        funding_gap: float,
        disruption_days: int,
        physical_damage: float,
        income_loss: float,
        available_funds: float,
        monthly_commitments: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Module 4: The Domino Effect Explorer.
        Models cascading socioeconomic disruptions across 4 progressive tiers:
        Tier 1: Direct Damage (Immediate asset harm)
        Tier 2: Operational / Livelihood Disruption (Income & daily life halt)
        Tier 3: Cashflow Contagion (Default on fixed debts/commitments)
        Tier 4: Long-term Socioeconomic Scarring (Asset distress sale, debt spiral, educational pause)
        """
        # Determine fixed commitments baseline
        if monthly_commitments is None:
            preset = PRESET_PROFILES.get(profile_id)
            fixed_commitments = preset.monthly_fixed_commitments if preset else 2200.0
        else:
            fixed_commitments = max(0.0, monthly_commitments)

        # Daily fixed burn
        daily_fixed_burn = fixed_commitments / 30.0
        committed_loss_during_disruption = round(daily_fixed_burn * disruption_days, 2)

        # Risk scoring (0 - 100 scale)
        # 1. Debt Spiral Risk: driven by funding gap relative to savings and commitments
        gap_to_commitments_ratio = (funding_gap / (fixed_commitments + 1.0))
        debt_risk_score = min(100.0, round(gap_to_commitments_ratio * 40.0 + (50.0 if funding_gap > 0 else 10.0), 1))

        # 2. Productive Asset Impairment Risk
        asset_risk_score = min(100.0, round((physical_damage / (total_loss + 1.0)) * 80.0 + (disruption_days * 1.5), 1))

        # 3. Essential Living Risk (food, healthcare, utilities)
        living_risk_score = min(100.0, round((income_loss / (available_funds + 1.0)) * 60.0 + (30.0 if funding_gap > 2000 else 10.0), 1))

        # Domino cascade chain items
        cascading_events: List[Dict[str, Any]] = [
            {
                "tier": 1,
                "stage": "Direct Physical Hazard",
                "trigger": f"Water ingress causes RM {physical_damage:,.2f} physical loss.",
                "consequence": "Essential living quarters, equipment, or vehicle rendered inoperable.",
                "severity": "High" if physical_damage >= 3000 else "Moderate",
            },
            {
                "tier": 2,
                "stage": "Livelihood Stoppage",
                "trigger": f"{disruption_days} days unable to work or operate.",
                "consequence": f"Forfeited RM {income_loss:,.2f} in earned income while recurring daily survival expenses rose.",
                "severity": "Critical" if disruption_days >= 10 else "Moderate",
            },
            {
                "tier": 3,
                "stage": "Cashflow Contagion",
                "trigger": f"RM {committed_loss_during_disruption:,.2f} in fixed overhead (rent/loan) still accrued with zero cash generation.",
                "consequence": "Depletion of emergency savings leads to missed bill payments or utility penalty notices.",
                "severity": "Critical" if funding_gap > 0 else "Low",
            },
            {
                "tier": 4,
                "stage": "Long-Term Socioeconomic Scarring",
                "trigger": f"Unfunded recovery gap of RM {funding_gap:,.2f}.",
                "consequence": (
                    "Reliance on high-interest informal credit, delayed children's schooling fees, or deferral of essential vehicle repair."
                    if funding_gap > 0
                    else "Minimal structural scarring; savings absorbed the shock without debt accumulation."
                ),
                "severity": "Catastrophic" if funding_gap >= 4000 else ("High" if funding_gap > 0 else "Minimal"),
            },
        ]

        return {
            "cascading_disruption_index": round((debt_risk_score + asset_risk_score + living_risk_score) / 3.0, 1),
            "debt_spiral_risk_score": debt_risk_score,
            "productive_asset_risk_score": asset_risk_score,
            "essential_living_risk_score": living_risk_score,
            "committed_fixed_expenses_during_disruption_rm": committed_loss_during_disruption,
            "cascade_chain": cascading_events,
            "cascading_insight": (
                "Disaster losses are rarely confined to damaged physical goods. "
                f"For every RM 1,000 in direct physical damage, this household incurs approximately "
                f"RM {round(((income_loss + committed_loss_during_disruption) / (physical_damage + 1.0)) * 1000, 2):,.2f} "
                "in compounding disruption overhead and unrecoverable fixed costs."
            ),
        }
