"""
RESET MY - Financial Recovery Planner
Module 5 Implementation.
Generates personalized multi-month financial recovery schedules,
milestone trajectories, stress-tested alternative pathways, and official assistance checklists.
"""

import math
from typing import Any, Dict, List, Optional


class FinancialRecoveryPlanner:
    """Calculates replenishment / repayment timelines and milestone trajectories."""

    @staticmethod
    def plan_recovery(
        unfunded_recovery_costs: float,
        additional_financial_assistance: float = 0.0,
        monthly_amount_available: float = 500.0,
        include_inflation_stress: bool = True,
    ) -> Dict[str, Any]:
        """
        Generate financial recovery projection.

        Formula:
            Remaining Requirement R = max(0, Unfunded Costs - Additional Assistance)
            Recovery Period (Months) T = ceil(R / Monthly Amount Available)
        """
        unfunded = max(0.0, float(unfunded_recovery_costs))
        add_assist = max(0.0, float(additional_financial_assistance))
        m_avail = max(0.0, float(monthly_amount_available))

        remaining_requirement = round(max(0.0, unfunded - add_assist), 2)

        if remaining_requirement == 0.0:
            recovery_months = 0
            timeline = [
                {"month": 0, "cumulative_repaid_rm": 0.0, "pct_recovered": 100.0, "remaining_gap_rm": 0.0, "milestone": "Full Recovery Reached"}
            ]
        elif m_avail <= 0.0:
            recovery_months = -1  # Indefinite
            timeline = []
        else:
            recovery_months = int(math.ceil(remaining_requirement / m_avail))

            # Build month-by-month trajectory
            timeline = []
            cumulative = 0.0
            for m in range(0, recovery_months + 1):
                if m == 0:
                    pct = 0.0
                    rem = remaining_requirement
                    milestone_text = "Disruption Onset (0% Recovered)"
                else:
                    cumulative = min(remaining_requirement, cumulative + m_avail)
                    pct = round((cumulative / remaining_requirement) * 100.0, 1)
                    rem = round(max(0.0, remaining_requirement - cumulative), 2)

                    if pct >= 100.0:
                        milestone_text = "100% Financial Recovery Achieved"
                    elif pct >= 75.0:
                        milestone_text = "75% Substantial Stability Reestablished"
                    elif pct >= 50.0:
                        milestone_text = "50% Halfway Milestone Reached"
                    elif pct >= 25.0:
                        milestone_text = "25% Emergency Shock Absorbed"
                    else:
                        milestone_text = f"Month {m} Repayment"

                timeline.append({
                    "month": m,
                    "cumulative_repaid_rm": round(cumulative, 2),
                    "pct_recovered": pct,
                    "remaining_gap_rm": rem,
                    "milestone": milestone_text,
                })

        # Key Milestones subset for display (0%, 25%, 50%, 75%, 100%)
        key_milestones = []
        target_pcts = [0, 25, 50, 75, 100]
        if timeline and recovery_months > 0:
            for tp in target_pcts:
                # Find closest month matching or exceeding tp
                match = next((t for t in timeline if t["pct_recovered"] >= tp), None)
                if match and match not in key_milestones:
                    key_milestones.append(match)
        elif recovery_months == 0:
            key_milestones = timeline

        # Stress testing scenarios
        stress_scenarios = {}
        if m_avail > 0 and remaining_requirement > 0:
            # Conservative scenario: 20% reduced disposable income (post-disaster price spikes)
            cons_m = m_avail * 0.8
            cons_months = int(math.ceil(remaining_requirement / cons_m))
            # Accelerated scenario: +RM 200/mo (side gig / family cash remittance)
            acc_m = m_avail + 200.0
            acc_months = int(math.ceil(remaining_requirement / acc_m))

            stress_scenarios = {
                "conservative_inflation_scenario": {
                    "monthly_contribution_rm": round(cons_m, 2),
                    "estimated_recovery_months": cons_months,
                    "delta_months": cons_months - recovery_months,
                    "note": "Under 20% cost-of-living inflation / price gouging during flood aftermath.",
                },
                "accelerated_support_scenario": {
                    "monthly_contribution_rm": round(acc_m, 2),
                    "estimated_recovery_months": acc_months,
                    "delta_months": acc_months - recovery_months,
                    "note": "With RM 200/month supplemental side income or relative contribution.",
                },
            }

        # Official Malaysian Recovery Action Checklist
        checklist = [
            {
                "phase": "Phase 1: Immediate Relief (Days 1 - 7)",
                "actions": [
                    {
                        "task": "Lodge Official Police Report (Laporan Polis)",
                        "detail": "Document flood occurrence, address, and itemized damaged belongings. Required for official aid and insurance.",
                        "critical": True,
                    },
                    {
                        "task": "Register for NADMA Bantuan Wang Ihsan (BWI)",
                        "detail": "Submit police report to District Disaster Management Office (PKOB) for RM 1,000 cash grant per head of household.",
                        "critical": True,
                    },
                    {
                        "task": "Time-Stamped Photographic & Video Evidence",
                        "detail": "Capture watermarks, damaged appliances, electrical boards, and structural cracks before clearing debris.",
                        "critical": True,
                    },
                ],
            },
            {
                "phase": "Phase 2: Stabilisation & Claims (Weeks 2 - 4)",
                "actions": [
                    {
                        "task": "Insurance Policy Special Perils Claim",
                        "detail": "Notify motor or home insurer. Ensure engine/electrical was not started while submerged to prevent claim dispute.",
                        "critical": False,
                    },
                    {
                        "task": "State Zakat & Welfare Department (JKM) Assistance",
                        "detail": "Eligible B40 households can apply for Bantuan Tabung Bencana Negara and State Zakat emergency relief.",
                        "critical": False,
                    },
                    {
                        "task": "Utility Relief / Tariff Rebates",
                        "detail": "Check for TNB reconnection fee waivers and Air Selangor/state water authority flood concessions.",
                        "critical": False,
                    },
                ],
            },
            {
                "phase": "Phase 3: Financial Restructuring (Months 2 - 3)",
                "actions": [
                    {
                        "task": "AKPK Disaster Moratorium Consultation",
                        "detail": "Request 3-6 month disaster moratorium or restructured repayment on hire purchase / home loans.",
                        "critical": False,
                    },
                    {
                        "task": "Productive Asset Recommissioning",
                        "detail": "Prioritize tools of trade (gig motorcycle, laptop, work machinery) to restore daily earning potential.",
                        "critical": True,
                    },
                ],
            },
            {
                "phase": "Phase 4: Resilience Rebuilding (Months 4+)",
                "actions": [
                    {
                        "task": "Replenish 3-6 Months Liquid Emergency Fund",
                        "detail": "Direct 15-20% of monthly disposable income into high-liquidity capital preservation accounts.",
                        "critical": False,
                    },
                    {
                        "task": "Review Special Perils Add-on Coverage",
                        "detail": "Update comprehensive motor and fire policies to include flood perils for future monsoon seasons.",
                        "critical": False,
                    },
                ],
            },
        ]

        return {
            "unfunded_recovery_costs_rm": unfunded,
            "additional_assistance_rm": add_assist,
            "remaining_funding_requirement_rm": remaining_requirement,
            "monthly_amount_available_rm": m_avail,
            "estimated_recovery_period_months": recovery_months,
            "is_indefinite": recovery_months == -1,
            "recovery_timeline": timeline,
            "key_milestones": key_milestones,
            "stress_scenarios": stress_scenarios,
            "recovery_checklist": checklist,
            "disclaimer": (
                "This model estimates financial repayment or replenishment duration under constant monthly contributions. "
                "It does not predict physical rebuilding speed, supply-chain delays, or emotional trauma recovery."
            ),
        }
