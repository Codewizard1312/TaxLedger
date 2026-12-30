"""ITR form eligibility engine (ITR-1, 2, 3, 4; extensible ITR-5/6/7)."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field

from tax_rules import get_tax_year_rule


class ITREligibilityInput(BaseModel):
    tax_year_id: str = "TY2026-27"
    category: str = "individual"  # individual, huf, firm, company, trust
    residential_status: str = "resident"
    total_income: Decimal = Decimal("0")
    has_salary: bool = True
    house_property_count: int = 1
    has_business_income: bool = False
    opted_presumptive: bool = False
    presumptive_scheme: str = "none"  # none, 44AD, 44ADA, 44AE
    has_capital_gains: bool = False
    ltcg_112a_only_under_125k: bool = False
    has_foreign_assets: bool = False
    is_director: bool = False
    holds_unlisted_equity: bool = False
    agricultural_income: Decimal = Decimal("0")


class ITREligibilityResult(BaseModel):
    tax_year_id: str
    recommended_form: str
    eligible_forms: list[str]
    disqualified_forms: dict[str, str]
    reasons: list[str]
    official_schema_available: bool
    export_label: str
    portal_url: str = "https://www.incometax.gov.in/"
    extensible_forms: list[dict[str, str]] = Field(default_factory=list)


def determine_itr_form(inp: ITREligibilityInput) -> ITREligibilityResult:
    rule = get_tax_year_rule(inp.tax_year_id)
    reasons: list[str] = []
    disq: dict[str, str] = {}
    eligible: list[str] = []

    if inp.category in ("firm", "company", "trust"):
        mapping = {"firm": "ITR-5", "company": "ITR-6", "trust": "ITR-7"}
        rec = mapping[inp.category]
        return ITREligibilityResult(
            tax_year_id=inp.tax_year_id, recommended_form=f"{rec} (Module Planned)",
            eligible_forms=[], disqualified_forms={"ITR-1..4": f"Entity category '{inp.category}' uses {rec}."},
            reasons=[f"Category '{inp.category}' requires {rec}, currently flagged as extensible roadmap module."],
            official_schema_available=False, export_label="INTERNAL WORKSHEET — NOT FILING-READY",
        )

    is_res = inp.residential_status == "resident"
    income_le_50l = inp.total_income <= Decimal("5000000")
    agri_le_5k = inp.agricultural_income <= Decimal("5000")

    # ITR-1 (Sahaj)
    itr1_blocks = []
    if inp.category != "individual": itr1_blocks.append("Only resident individuals")
    if not is_res: itr1_blocks.append("Non-resident / RNOR ineligible")
    if not income_le_50l: itr1_blocks.append("Total income exceeds ₹50 lakh")
    if inp.house_property_count > 1: itr1_blocks.append("More than one house property")
    if inp.has_business_income: itr1_blocks.append("Business / professional income present")
    if inp.has_capital_gains and not inp.ltcg_112a_only_under_125k:
        itr1_blocks.append("Capital gains exceed eligible LTCG 112A ₹1.25L threshold")
    if inp.has_foreign_assets: itr1_blocks.append("Foreign assets / income present")
    if inp.is_director: itr1_blocks.append("Director in a company")
    if inp.holds_unlisted_equity: itr1_blocks.append("Unlisted equity shares held")
    if not agri_le_5k: itr1_blocks.append("Agricultural income exceeds ₹5,000")
    if itr1_blocks:
        disq["ITR-1"] = "; ".join(itr1_blocks)
    else:
        eligible.append("ITR-1")

    # ITR-4 (Sugam)
    itr4_blocks = []
    if not is_res: itr4_blocks.append("Non-resident / RNOR ineligible")
    if not income_le_50l: itr4_blocks.append("Total income exceeds ₹50 lakh")
    if not inp.opted_presumptive or inp.presumptive_scheme not in ("44AD", "44ADA", "44AE"):
        itr4_blocks.append("Presumptive taxation (44AD/44ADA/44AE / Sec 58) not opted")
    if inp.house_property_count > 1: itr4_blocks.append("More than one house property")
    if inp.has_capital_gains and not inp.ltcg_112a_only_under_125k:
        itr4_blocks.append("Disqualifying capital gains present")
    if inp.has_foreign_assets or inp.is_director or inp.holds_unlisted_equity:
        itr4_blocks.append("Foreign assets, directorship, or unlisted equity present")
    if itr4_blocks:
        disq["ITR-4"] = "; ".join(itr4_blocks)
    else:
        eligible.append("ITR-4")

    # ITR-2
    if inp.has_business_income:
        disq["ITR-2"] = "Cannot be used if taxpayer has business or professional income."
    else:
        eligible.append("ITR-2")

    # ITR-3
    eligible.append("ITR-3")

    if "ITR-1" in eligible:
        rec = "ITR-1"
        reasons.append("Resident individual with income ≤ ₹50 lakh, ≤ 1 house property, no business income or disqualifying assets.")
    elif "ITR-4" in eligible:
        rec = "ITR-4"
        reasons.append(f"Eligible presumptive taxpayer ({inp.presumptive_scheme}) with income ≤ ₹50 lakh.")
    elif "ITR-2" in eligible:
        rec = "ITR-2"
        reasons.append("No business/professional income, but ineligible for ITR-1 (capital gains, >1 property, >₹50L, foreign assets, or directorship).")
    else:
        rec = "ITR-3"
        reasons.append("Business or professional income outside simplified ITR-4 Sugam criteria.")

    schema_ok = bool(rule.get("itr_schema_available", False))
    if not schema_ok:
        reasons.append(rule.get("itr_schema_note", "Official TY 2026–27 JSON schema not yet published."))

    return ITREligibilityResult(
        tax_year_id=inp.tax_year_id, recommended_form=rec, eligible_forms=eligible,
        disqualified_forms=disq, reasons=reasons, official_schema_available=schema_ok,
        export_label=(
            "INTERNAL PREPARATION WORKSHEET (DEMO — NOT GOVERNMENT FILING JSON)"
            if not schema_ok
            else "PREPARATION WORKSHEET (VERIFY AGAINST OFFICIAL PORTAL UTILITY)"
        ),
        extensible_forms=[
            {"form": "ITR-5", "entity": "Firms, LLPs, AOPs, BOIs", "status": "Planned / Disabled"},
            {"form": "ITR-6", "entity": "Companies", "status": "Planned / Disabled"},
            {"form": "ITR-7", "entity": "Trusts & Charitable Institutions", "status": "Planned / Disabled"},
        ],
    )