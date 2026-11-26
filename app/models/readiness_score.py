"""
RESET MY - Recovery Readiness Score (RRS)
Section 7 Analytical Innovation.
Quantifies household/business financial disaster preparedness by evaluating
the ratio of available emergency resources against anticipated disruption losses.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class ReadinessTier:
    tier_name: str
    code: str
    color_hex: str
    description: str
    advisory_action: str


TIERS = {
    "crisis": ReadinessTier(
        tier_name="Severe Funding Crisis",
        code="CRISIS",
        color_hex="#dc2626",  # Red
        description="Available resources cover less than a quarter of estimated disaster consequences. High risk of immediate insolvency.",
        advisory_action="Urgent external intervention needed: register immediately for NADMA Bantuan Wang Ihsan (BWI), state zakat/welfare emergency cash, and NGO food/shelter aid."
    ),
    "substantial_gap": ReadinessTier(
        tier_name="Substantial Funding Gap",
        code="SUBSTANTIAL_GAP",
        color_hex="#ea580c",  # Orange
        description="Available funds cover 25% to 49% of losses. The household faces severe out-of-pocket borrowing requirements.",
        advisory_action="Apply for disaster relief moratoria on bank loans (AKPK guidance), prioritize essential repairs, and negotiate utility deferments."
    ),
    "moderate_buffer": ReadinessTier(
        tier_name="Moderate Recovery Buffer",
        code="MODERATE_BUFFER",
        color_hex="#ca8a04",  # Yellow / Amber
        description="Available resources cover 50% to 74% of losses. Able to absorb immediate shock but recovery timeline will be protracted.",
        advisory_action="Leverage EPF Account 3 (Flexible Account) if appropriate, cut non-essential discretionary expenses, and request employer advance."
    ),
    "near_resilient": ReadinessTier(
        tier_name="Near-Resilient Buffer",
        code="NEAR_RESILIENT",
        color_hex="#2563eb",  # Blue
        description="Available resources cover 75% to 99% of losses. Manageable funding shortfall that can be bridged with minor short-term adjustments.",
        advisory_action="Bridge remaining gap with temporary operational adjustments; rebuild emergency liquidity immediately following recovery."
    ),
    "resilient": ReadinessTier(
        tier_name="Financially Resilient",
        code="RESILIENT",
        color_hex="#16a34a",  # Green
        description="Available emergency funds and confirmed assistance fully cover the estimated disruption consequences under this scenario.",
        advisory_action="Fully funded financial position. Focus on operational continuity, health/safety precautions, and filing insurance documentation promptly."
    ),
}


class RecoveryReadinessEvaluator:
    """Calculates and analyzes the Recovery Readiness Score (RRS)."""

    def __init__(self, data_service: Optional[Any] = None):
        self.data_service = data_service

    def calculate_rrs(
        self,
        available_funds: float,
        total_loss: float,
        monthly_income: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Calculate the official Recovery Readiness Score (RRS).

        Formula:
            RRS = min(100.0, (F / L) * 100.0)

        Where:
            F = Available emergency funds + confirmed assistance
            L = Total disaster-related financial loss (P + D*I + D*E)
        """
        f_funds = max(0.0, float(available_funds))
        l_loss = max(0.0, float(total_loss))

        # Boundary condition: if loss is 0, score is 100%
        if l_loss == 0.0:
            raw_rrs = 100.0
        else:
            raw_rrs = (f_funds / l_loss) * 100.0

        score = round(min(100.0, max(0.0, raw_rrs)), 1)
        funding_gap = round(max(0.0, l_loss - f_funds), 2)
        surplus = round(max(0.0, f_funds - l_loss), 2)

        # Classification into tiers
        if score < 25.0:
            tier_key = "crisis"
            grade = "E"
        elif score < 50.0:
            tier_key = "substantial_gap"
            grade = "D"
        elif score < 75.0:
            tier_key = "moderate_buffer"
            grade = "C"
        elif score < 100.0:
            tier_key = "near_resilient"
            grade = "B"
        else:
            tier_key = "resilient"
            grade = "A"

        tier = TIERS[tier_key]

        # Financial burden multiples
        burden_metrics = None
        if monthly_income is not None and monthly_income > 0:
            months_of_income = round(l_loss / monthly_income, 2)
            pct_annual_income = round((l_loss / (monthly_income * 12.0)) * 100.0, 1)
            burden_metrics = {
                "monthly_income_rm": round(monthly_income, 2),
                "loss_in_months_of_income": months_of_income,
                "loss_as_pct_of_annual_income": pct_annual_income,
                "burden_assessment": (
                    "Catastrophic financial burden (> 2 months income)"
                    if months_of_income >= 2.0
                    else ("High burden (1-2 months income)" if months_of_income >= 1.0 else "Manageable burden (< 1 month income)")
                ),
            }

        return {
            "recovery_readiness_score": score,
            "readiness_grade": grade,
            "tier": {
                "name": tier.tier_name,
                "code": tier.code,
                "color_hex": tier.color_hex,
                "description": tier.description,
                "advisory_action": tier.advisory_action,
            },
            "financial_summary": {
                "available_funds_rm": f_funds,
                "total_estimated_losses_rm": l_loss,
                "additional_funds_required_rm": funding_gap,
                "surplus_funds_rm": surplus,
                "is_fully_covered": funding_gap == 0,
            },
            "burden_context": burden_metrics,
            "disclaimer": (
                "Proposed financial indicator for Datathon scenario modeling. "
                "It is not a government-certified credit or disaster rating. "
                "A fully funded household may still face physical, environmental, or health hazards."
            ),
        }
