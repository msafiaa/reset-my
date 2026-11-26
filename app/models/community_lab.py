"""
RESET MY - Community Recovery Lab
Module 6 Implementation.
Simulates macro-level disaster relief distribution, budget constraints,
and equitable fund allocation across affected communities for NGOs, NADMA, and government agencies.
"""

from typing import Any, Dict, List, Optional


class CommunityRecoveryLab:
    """Institutional disaster relief optimizer and allocation comparator."""

    def simulate_community_recovery(
        self,
        affected_households: int = 500,
        available_budget_rm: float = 1_000_000.0,
        avg_physical_damage_rm: float = 5000.0,
        avg_disruption_days: int = 10,
        avg_daily_income_lost_rm: float = 100.0,
        avg_additional_daily_expenses_rm: float = 50.0,
        pct_b40: float = 60.0,
        pct_m40: float = 30.0,
        pct_t20: float = 10.0,
    ) -> Dict[str, Any]:
        """
        Simulate community-wide assistance demand, coverage rate, and evaluate 4 allocation strategies:
        1. Flat / Universal Grant (Equal cash aid to all registered households)
        2. Vulnerability-Weighted Equity (Prioritizes B40 households with higher tier assistance)
        3. Damage-Proportional Allocation (Subsidizes fixed percentage of loss)
        4. RESET Hybrid Optimum (Covers 100% baseline living costs + equity-weighted recovery grant)
        """
        n_hh = max(1, int(affected_households))
        budget = max(0.0, float(available_budget_rm))
        p_dmg = max(0.0, float(avg_physical_damage_rm))
        d_days = max(1, int(avg_disruption_days))
        i_loss = max(0.0, float(avg_daily_income_lost_rm))
        e_exp = max(0.0, float(avg_additional_daily_expenses_rm))

        # Normalize socioeconomic shares
        total_pct = pct_b40 + pct_m40 + pct_t20
        b40_ratio = (pct_b40 / total_pct) if total_pct > 0 else 0.6
        m40_ratio = (pct_m40 / total_pct) if total_pct > 0 else 0.3
        t20_ratio = (pct_t20 / total_pct) if total_pct > 0 else 0.1

        n_b40 = int(round(n_hh * b40_ratio))
        n_m40 = int(round(n_hh * m40_ratio))
        n_t20 = max(0, n_hh - n_b40 - n_m40)

        # Average loss per household
        avg_income_loss = round(d_days * i_loss, 2)
        avg_extra_expenses = round(d_days * e_exp, 2)
        avg_total_loss_per_hh = round(p_dmg + avg_income_loss + avg_extra_expenses, 2)

        # Community total financial loss demand
        total_community_loss = round(n_hh * avg_total_loss_per_hh, 2)
        total_gap = round(max(0.0, total_community_loss - budget), 2)
        macro_coverage_pct = round(min(100.0, (budget / total_community_loss * 100.0)), 1) if total_community_loss > 0 else 100.0

        # ----------------------------------------------------------------------
        # Strategy 1: Flat Universal Grant (NADMA BWI style)
        # ----------------------------------------------------------------------
        flat_grant_per_hh = min(avg_total_loss_per_hh, budget / n_hh) if n_hh > 0 else 0.0
        strat_flat = {
            "strategy_name": "Universal Flat Grant",
            "concept": "Equal cash payment distributed to every verified household regardless of income tier.",
            "allocation_per_household": {
                "b40_grant_rm": round(flat_grant_per_hh, 2),
                "m40_grant_rm": round(flat_grant_per_hh, 2),
                "t20_grant_rm": round(flat_grant_per_hh, 2),
                "average_grant_rm": round(flat_grant_per_hh, 2),
            },
            "total_disbursed_rm": round(flat_grant_per_hh * n_hh, 2),
            "unspent_budget_rm": round(max(0.0, budget - (flat_grant_per_hh * n_hh)), 2),
            "b40_coverage_pct": round((flat_grant_per_hh / avg_total_loss_per_hh) * 100, 1) if avg_total_loss_per_hh > 0 else 100.0,
            "equity_score_out_of_100": 55.0,  # Regressive relative to need
            "implementation_complexity": "Very Low (Fastest deployment)",
        }

        # ----------------------------------------------------------------------
        # Strategy 2: Vulnerability-Weighted Equity Model
        # ----------------------------------------------------------------------
        # Weighting: B40 weight 3.0, M40 weight 1.5, T20 weight 0.5
        total_weight = (n_b40 * 3.0) + (n_m40 * 1.5) + (n_t20 * 0.5)
        if total_weight > 0:
            unit_val = budget / total_weight
            b40_grant = min(avg_total_loss_per_hh, unit_val * 3.0)
            m40_grant = min(avg_total_loss_per_hh, unit_val * 1.5)
            t20_grant = min(avg_total_loss_per_hh, unit_val * 0.5)
        else:
            b40_grant = m40_grant = t20_grant = 0.0

        disbursed_equity = (n_b40 * b40_grant) + (n_m40 * m40_grant) + (n_t20 * t20_grant)
        strat_equity = {
            "strategy_name": "Vulnerability-Weighted Equity Model",
            "concept": "Progressively weights allocation toward B40 and lower-income families who have the least savings buffer.",
            "allocation_per_household": {
                "b40_grant_rm": round(b40_grant, 2),
                "m40_grant_rm": round(m40_grant, 2),
                "t20_grant_rm": round(t20_grant, 2),
                "average_grant_rm": round(disbursed_equity / n_hh, 2) if n_hh > 0 else 0,
            },
            "total_disbursed_rm": round(disbursed_equity, 2),
            "unspent_budget_rm": round(max(0.0, budget - disbursed_equity), 2),
            "b40_coverage_pct": round((b40_grant / avg_total_loss_per_hh) * 100, 1) if avg_total_loss_per_hh > 0 else 100.0,
            "equity_score_out_of_100": 88.0,
            "implementation_complexity": "Moderate (Requires PADU / e-Kasih income verification)",
        }

        # ----------------------------------------------------------------------
        # Strategy 3: Damage-Proportional Reimbursement
        # ----------------------------------------------------------------------
        # Subsidizes proportional share of loss uniformly
        loss_coverage_ratio = min(1.0, budget / total_community_loss) if total_community_loss > 0 else 1.0
        prop_grant = round(avg_total_loss_per_hh * loss_coverage_ratio, 2)
        strat_prop = {
            "strategy_name": "Damage-Proportional Co-Funding",
            "concept": "Reimburses a uniform percentage of verified disaster losses across all applicants.",
            "allocation_per_household": {
                "b40_grant_rm": prop_grant,
                "m40_grant_rm": prop_grant,
                "t20_grant_rm": prop_grant,
                "average_grant_rm": prop_grant,
            },
            "total_disbursed_rm": round(prop_grant * n_hh, 2),
            "unspent_budget_rm": round(max(0.0, budget - (prop_grant * n_hh)), 2),
            "b40_coverage_pct": round((prop_grant / avg_total_loss_per_hh) * 100, 1) if avg_total_loss_per_hh > 0 else 100.0,
            "equity_score_out_of_100": 60.0,
            "implementation_complexity": "High (Requires loss adjusters / damage receipts)",
        }

        # ----------------------------------------------------------------------
        # Strategy 4: RESET Hybrid Optimum (Safety-Net Floor + Equity Grant)
        # ----------------------------------------------------------------------
        # Floor: RM 1,000 for all households for immediate food and basic shelter
        # Remaining pool distributed 80% to B40, 20% to M40, 0% to T20
        floor_grant = min(1000.0, budget / n_hh)
        floor_total = floor_grant * n_hh
        remaining_pool = max(0.0, budget - floor_total)

        b40_extra_pool = remaining_pool * 0.80
        m40_extra_pool = remaining_pool * 0.20

        b40_hybrid = floor_grant + (b40_extra_pool / n_b40 if n_b40 > 0 else 0)
        m40_hybrid = floor_grant + (m40_extra_pool / n_m40 if n_m40 > 0 else 0)
        t20_hybrid = floor_grant

        # Cap at total loss
        b40_hybrid = min(avg_total_loss_per_hh, b40_hybrid)
        m40_hybrid = min(avg_total_loss_per_hh, m40_hybrid)
        t20_hybrid = min(avg_total_loss_per_hh, t20_hybrid)

        disbursed_hybrid = (n_b40 * b40_hybrid) + (n_m40 * m40_hybrid) + (n_t20 * t20_hybrid)

        strat_hybrid = {
            "strategy_name": "RESET Hybrid Optimum (Recommended)",
            "concept": "Guarantees a universal immediate cash floor (RM 1,000) for all, while directing remaining relief funds to vulnerable B40 households.",
            "allocation_per_household": {
                "b40_grant_rm": round(b40_hybrid, 2),
                "m40_grant_rm": round(m40_hybrid, 2),
                "t20_grant_rm": round(t20_hybrid, 2),
                "average_grant_rm": round(disbursed_hybrid / n_hh, 2) if n_hh > 0 else 0,
            },
            "total_disbursed_rm": round(disbursed_hybrid, 2),
            "unspent_budget_rm": round(max(0.0, budget - disbursed_hybrid), 2),
            "b40_coverage_pct": round((b40_hybrid / avg_total_loss_per_hh) * 100, 1) if avg_total_loss_per_hh > 0 else 100.0,
            "equity_score_out_of_100": 94.0,
            "implementation_complexity": "Moderate (Tiered payment schedules)",
        }

        # Policy recommendation insight
        rec_insight = (
            f"Under the available relief budget of RM {budget:,.2f} for {n_hh:,} affected households, "
            f"the RESET Hybrid Optimum achieves {round((b40_hybrid / avg_total_loss_per_hh) * 100, 1)}% loss coverage "
            f"for vulnerable B40 families (RM {round(b40_hybrid, 2):,.2f}/hh) compared to only "
            f"{round((flat_grant_per_hh / avg_total_loss_per_hh) * 100, 1)}% under a flat grant (RM {round(flat_grant_per_hh, 2):,.2f}/hh). "
            "This averts extreme debt spirals without leaving higher tiers without basic sustenance support."
        )

        return {
            "community_overview": {
                "affected_households": n_hh,
                "socioeconomic_breakdown": {
                    "b40_households": n_b40,
                    "m40_households": n_m40,
                    "t20_households": n_t20,
                },
                "disaster_severity": {
                    "avg_physical_damage_rm": p_dmg,
                    "avg_disruption_days": d_days,
                    "avg_income_loss_rm": avg_income_loss,
                    "avg_additional_expenses_rm": avg_extra_expenses,
                    "avg_total_loss_per_household_rm": avg_total_loss_per_hh,
                    "total_community_disaster_loss_rm": total_community_loss,
                },
                "funding_status": {
                    "available_budget_rm": budget,
                    "total_assistance_demand_rm": total_community_loss,
                    "community_funding_gap_rm": total_gap,
                    "overall_budget_coverage_pct": macro_coverage_pct,
                },
            },
            "strategies_comparison": [
                strat_hybrid,
                strat_equity,
                strat_flat,
                strat_prop,
            ],
            "policy_recommendation": {
                "recommended_strategy": "RESET Hybrid Optimum",
                "rationale": rec_insight,
            },
        }
