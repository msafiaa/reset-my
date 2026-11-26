# RESET MY — Decision-Making Criteria & Thresholds

**Module Component:** Decision Support Engine & Policy Triggers  
**Competition:** MDIT 2026 Datathon  
**Target Stakeholders:** Households, SMEs, Humanitarian NGOs (Mercy Malaysia, Red Crescent), Disaster Management Agencies (NADMA, APM, JKM).

---

## 1. Recovery Readiness Score (RRS) Decision Thresholds

The Recovery Readiness Score serves as a triage classification for household solvency under disaster shock:

| Score Range | Classification | Solvency Assessment | Automated System Advisory / Action Trigger |
| :---: | :---: | :--- | :--- |
| **0.0% – 24.9%** | **Severe Crisis** | Insolvency imminent; liquid funds insufficient for essential survival needs (food, medicine, shelter). | Trigger immediate priority routing to NADMA Bantuan Wang Ihsan (BWI), State Zakat emergency cash, and NGO food parcel distribution. |
| **25.0% – 49.9%** | **Substantial Gap** | Unable to cover major repair/loss out of pocket; high vulnerability to predatory lending. | Prompt user to apply for formal 3–6 month banking disaster moratoria (via Bank Negara Malaysia / AKPK guidelines). |
| **50.0% – 74.9%** | **Moderate Buffer** | Liquid savings absorb immediate shock but are entirely wiped out; high vulnerability to subsequent secondary shocks. | Advisory to defer non-essential capital purchases and selectively utilize EPF Account 3 (Flexible) for essential productive asset repair. |
| **75.0% – 99.9%** | **Near Resilient** | Minor manageable shortfall. | Reallocate discretionary monthly cashflows for 1–3 months to close remaining gap without formal borrowing. |
| **100.0%** | **Resilient** | Fully funded against modelled scenario. | Advise prompt insurance claim filing (prevent delay in adjuster inspection) and maintenance of sanitary living conditions. |

---

## 2. Disaster Burden Multiplier (Income Affordability)

To evaluate disaster impact equitably across income deciles, RESET MY calculates the **Disaster Burden Multiplier** ($\beta$):

$$\beta = \frac{L}{\text{Median Monthly Household Income}}$$

| Value of $\beta$ | Burden Level | Socioeconomic Impact on Household |
| :---: | :---: | :--- |
| **$\beta \ge 2.0$** | **Catastrophic** | Disaster loss exceeds 2 months of total gross income. Household cannot recover without direct cash transfers or formal debt restructuring. Typical for Deciles D1–D3 facing losses $\ge$ RM 5,000. |
| **$1.0 \le \beta < 2.0$** | **High** | Loss consumes 1–2 months of gross income. Severely strains disposable budget and forces depletion of all precautionary savings. |
| **$0.5 \le \beta < 1.0$** | **Moderate** | Loss absorbs 2–4 weeks of gross income. Manageable over a 3–6 month structured repayment plan. |
| **$\beta < 0.5$** | **Manageable** | Loss represents less than half a month's income. Absorbed through minor cashflow adjustments without threatening basic needs. |

---

## 3. METMalaysia Weather Warning to Simulation Mapping

When METMalaysia issues weather alerts, RESET MY translates meteorological threat levels into calibrated default disruption parameters:

| Warning Level | Color Code | Meteorological Criteria | Recommended Simulator Parameters | Recommended Action Checklist |
| :--- | :---: | :--- | :--- | :--- |
| **Bahaya (Red Alert)** | `#dc2626` | Continuous heavy rain $> 240\text{mm}$ in 24 hours. | **Disruption Days ($D$):** 10–14 days<br>**Physical Damage ($P$):** RM 5,000 – 15,000 | Pack 72-hour Grab Bag; elevate electronics & vehicles; evacuate to designated PPS. |
| **Buruk (Orange Alert)** | `#ea580c` | Persistent heavy rain $100\text{mm} - 200\text{mm}$. | **Disruption Days ($D$):** 6–9 days<br>**Physical Damage ($P$):** RM 3,000 – 7,000 | Clear perimeter drains; withdraw cash reserves; take pre-disaster timestamped photos. |
| **Waspada (Yellow Alert)** | `#ca8a04` | Monsoon rain expected with intermittent bursts. | **Disruption Days ($D$):** 3–5 days<br>**Physical Damage ($P$):** RM 1,000 – 3,000 | Monitor local drainage; keep mobile devices charged; review RESET MY simulator. |
| **Normal / Advisory** | `#3b82f6` | Fair / normal seasonal rainfall. | **Disruption Days ($D$):** 0–1 days<br>**Physical Damage ($P$):** RM 0 | Baseline household emergency savings maintenance. |

---

## 4. Community Disaster Relief Allocation Decision Rules (Module 6)

When allocating institutional disaster relief budgets ($B$) across an affected community:

### Decision Rule 1: Universal Survival Floor
No household in an affected disaster zone should receive less than the survival baseline ($g_{\text{floor}} = \min(1000, B/N)$). This covers emergency non-perishable rations, infant formula, clean drinking water, and basic hygiene necessities during initial displacement.

### Decision Rule 2: Progressive Equity Weighting
Because lower-income households (B40, D1–D4) lack liquid savings buffers and commercial insurance coverage, residual relief funds beyond the floor must be allocated progressively:
* **80% of residual pool** directed to B40 households.
* **20% of residual pool** directed to M40 households.
* **0% of residual pool** directed to T20 households (who possess private insurance, commercial lines of credit, and substantial savings buffers).

### Decision Rule 3: Anti-Overcompensation Cap
Under no circumstances may the allocated assistance grant $g$ exceed the household's verified disaster loss:
$$g_j \le L_j$$
Any surplus funding must remain in the institutional contingency reserve for secondary rehabilitation or community infrastructure repair.
