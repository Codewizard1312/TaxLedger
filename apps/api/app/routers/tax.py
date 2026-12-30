"""Tax computation, comparison, rules registry, ITR eligibility, and assistant APIs."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from analytics import answer_tax_question, simulate_breakeven_curve
from itr_schema import ITREligibilityInput, determine_itr_form
from tax_engine import TaxCalculationInput, calculate_tax, compare_regimes
from tax_rules import get_cii_table, get_crosswalk, get_official_sources, get_tax_year_rule, list_tax_years

router = APIRouter(prefix="/api", tags=["Tax Engine & Rules"])


@router.get("/tax/years")
def api_tax_years():
    return {"tax_years": list_tax_years()}


@router.get("/tax/years/{tax_year_id}")
def api_tax_year_detail(tax_year_id: str):
    try:
        return get_tax_year_rule(tax_year_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/tax/calculate")
def api_calculate(inp: TaxCalculationInput):
    try:
        return calculate_tax(inp).model_dump(mode="json")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/tax/compare")
def api_compare(inp: TaxCalculationInput):
    try:
        return compare_regimes(inp).model_dump(mode="json")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/tax/simulate-breakeven")
def api_simulate_breakeven(inp: TaxCalculationInput):
    try:
        return {"curve": simulate_breakeven_curve(inp)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/tax/rules/crosswalk")
def api_crosswalk():
    return {"crosswalk": get_crosswalk()}


@router.get("/tax/rules/cii")
def api_cii():
    return {"cii": get_cii_table()}


@router.get("/tax/rules/sources")
def api_sources():
    return {"sources": get_official_sources()}


@router.post("/itr/eligibility")
def api_itr_eligibility(inp: ITREligibilityInput):
    try:
        return determine_itr_form(inp).model_dump(mode="json")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


class AssistantQuery(BaseModel):
    query: str
    tax_year_id: str = "TY2026-27"


@router.post("/assistant/query")
def api_assistant(req: AssistantQuery):
    return answer_tax_question(req.query, req.tax_year_id)