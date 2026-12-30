"""Analytics, scenario simulation, and official-source-grounded tax knowledge retrieval."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from tax_engine import TaxCalculationInput, compare_regimes
from tax_rules import get_crosswalk, get_official_sources, get_tax_year_rule


def simulate_breakeven_curve(base_inp: TaxCalculationInput, max_deduction: int = 600000, step: int = 50000) -> list[dict[str, Any]]:
    points = []
    for extra in range(0, max_deduction + 1, step):
        ded = base_inp.deductions.model_copy(update={"sec_80e": Decimal(extra)})
        comp = compare_regimes(base_inp.model_copy(update={"deductions": ded}))
        points.append({
            "extra_deduction": extra,
            "old_tax": int(comp.old_regime.total_tax_liability),
            "new_tax": int(comp.new_regime.total_tax_liability),
            "winner": comp.recommended_regime,
            "savings": int(comp.savings_amount),
        })
    return points


def answer_tax_question(query: str, tax_year_id: str = "TY2026-27") -> dict[str, Any]:
    """Local deterministic retrieval-augmented assistant citing verified official sources."""
    q = (query or "").lower()
    rule = get_tax_year_rule(tax_year_id)
    leg = rule["legislation"]
    sources = get_official_sources()
    crosswalk = get_crosswalk()
    citations = [{"title": s["title"], "url": s["url"]} for s in sources[:3]]

    matched_sections = [
        row for row in crosswalk
        if any(tok in row["title"].lower() or tok in row["act_1961"].lower() or tok in row["act_2025"].lower()
               for tok in q.split() if len(tok) >= 3)
    ][:4]

    if any(k in q for k in ("slab", "rate", "new regime", "115bac", "202")):
        slabs = rule["new_regime"]["slabs"]
        slab_lines = [
            f"₹{int(Decimal(s['min'])):,} – " + (f"₹{int(Decimal(s['max'])):,}" if s['max'] else "Above") + f": {int(Decimal(s['rate'])*100)}%"
            for s in slabs
        ]
        answer = (
            f"Under {rule['label']} ({leg}, {rule['new_regime']['section']}), progressive new regime slabs are: "
            + "; ".join(slab_lines)
            + f". Standard deduction is ₹{int(Decimal(rule['new_regime']['standard_deduction'])):,}. "
            + "For exact personalized tax liability, always use the deterministic TaxLedger Calculator."
        )
    elif any(k in q for k in ("rebate", "87a", "156", "12 lakh", "12.75")):
        nr = rule["new_regime"]
        answer = (
            f"For {rule['label']}, resident individuals under the new regime receive a rebate up to ₹{int(Decimal(nr['rebate_max'])):,} "
            f"when normal taxable income does not exceed ₹{int(Decimal(nr['rebate_threshold'])):,} (Sec 87A / Sec 156). "
            "Special-rate income (e.g. STCG 111A/196, LTCG 112A/198, VDA 115BBH/194) is NOT eligible for this rebate. "
            "Marginal relief applies just above the threshold for normal income."
        )
    elif any(k in q for k in ("capital gain", "ltcg", "stcg", "111a", "112a", "equity", "property", "indexation")):
        cg = rule["capital_gains"]
        answer = (
            f"For {rule['label']}, STCG on STT-paid listed equity (111A / 196) is taxed at {Decimal(cg['stcg_111a_rate'])*100}%, "
            f"LTCG (112A / 198) at {Decimal(cg['ltcg_112a_rate'])*100}% above ₹{int(Decimal(cg['ltcg_112a_exemption'])):,} exemption, "
            f"and other LTCG (112 / 197) at {Decimal(cg['ltcg_112_other_rate'])*100}%. "
            "For immovable property acquired before 23 July 2024 by resident individuals/HUFs, the lower of 12.5% without indexation "
            "or 20% with CII indexation may be opted."
        )
    elif any(k in q for k in ("44ad", "44ada", "presumptive", "freelanc", "58")):
        p = rule["presumptive"]
        answer = (
            f"Presumptive schemes (Sec 44AD/44ADA under 1961 Act; unified Sec 58 under 2025 Act): "
            f"Businesses qualify up to ₹{int(Decimal(p['44ad_limit_standard']))//10000000} Cr (₹{int(Decimal(p['44ad_limit_digital']))//10000000} Cr if ≥95% digital) "
            "at 6% digital / 8% cash profit. Specified professionals qualify up to ₹50L (₹75L if ≥95% digital) at 50% deemed profit."
        )
    elif any(k in q for k in ("deadline", "due date", "advance tax", "calendar", "234")):
        dls = ", ".join(f"{d['title']} ({d['date']})" for d in rule["deadlines"][:5])
        answer = f"Key statutory dates for {rule['label']}: {dls}. Always verify CBDT notifications for any extensions."
    else:
        answer = (
            f"TaxLedger's local knowledge assistant is grounded strictly in verified rules for {rule['label']} ({leg}). "
            "Try asking about: new regime slabs, Sec 87A / 156 rebate, capital gains / indexation, presumptive taxation (44AD/44ADA/Sec 58), or filing deadlines. "
            "Note: This assistant never computes authoritative tax — all figures come from the deterministic Decimal engine."
        )

    return {
        "query": query,
        "tax_year_id": tax_year_id,
        "legislation": leg,
        "answer": answer,
        "matched_sections": matched_sections,
        "citations": citations,
        "disclaimer": "Educational reference grounded in official government sources. Not legal or CA advice.",
    }