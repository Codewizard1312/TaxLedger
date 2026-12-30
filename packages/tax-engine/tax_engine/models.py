"""Pydantic v2 models for deterministic Decimal Indian income tax computation."""
from __future__ import annotations

from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


TaxpayerCategory = Literal["individual", "senior", "super_senior", "huf"]
ResidentialStatus = Literal["resident", "rnor", "nri"]
Regime = Literal["new", "old"]
EmployerType = Literal["private", "govt"]


class SalaryEmployer(BaseModel):
    employer_name: str = "Primary Employer"
    basic: Decimal = Decimal("0")
    da: Decimal = Decimal("0")
    hra_received: Decimal = Decimal("0")
    rent_paid: Decimal = Decimal("0")
    is_metro: bool = True
    bonus: Decimal = Decimal("0")
    commission: Decimal = Decimal("0")
    pension: Decimal = Decimal("0")
    other_allowances: Decimal = Decimal("0")
    exempt_allowances: Decimal = Decimal("0")
    perquisites: Decimal = Decimal("0")
    professional_tax: Decimal = Decimal("0")
    employer_nps: Decimal = Decimal("0")
    tds_deducted: Decimal = Decimal("0")

    @field_validator("*", mode="before")
    @classmethod
    def _reject_negative_amounts(cls, v, info):
        if info.field_name in ("employer_name", "is_metro"):
            return v
        d = Decimal(str(v if v is not None else 0))
        if d < 0:
            raise ValueError(f"{info.field_name} cannot be negative")
        return d


class HousePropertyInput(BaseModel):
    label: str = "Property 1"
    property_type: Literal["self_occupied", "let_out", "deemed_let_out"] = "self_occupied"
    annual_rent: Decimal = Decimal("0")
    municipal_tax: Decimal = Decimal("0")
    home_loan_interest: Decimal = Decimal("0")
    ownership_share_pct: Decimal = Decimal("100")


class BusinessIncomeInput(BaseModel):
    scheme: Literal["regular", "44AD", "44ADA", "44AE"] = "regular"
    gross_turnover_digital: Decimal = Decimal("0")
    gross_turnover_cash: Decimal = Decimal("0")
    declared_profit: Decimal = Decimal("0")
    business_expenses: Decimal = Decimal("0")
    depreciation: Decimal = Decimal("0")
    goods_vehicles_count: int = 0


class CapitalGainTxn(BaseModel):
    asset_type: Literal[
        "listed_equity", "equity_mf", "debt_mf", "unlisted_share",
        "real_estate", "gold", "bonds", "vda"
    ]
    description: str = "Asset"
    acquisition_date: str = "2023-01-01"
    disposal_date: str = "2026-06-01"
    acquisition_cost: Decimal = Decimal("0")
    sale_consideration: Decimal = Decimal("0")
    transfer_expenses: Decimal = Decimal("0")
    stt_paid: bool = True
    apply_indexation_if_eligible: bool = True


class OtherSourcesInput(BaseModel):
    savings_interest: Decimal = Decimal("0")
    fd_interest: Decimal = Decimal("0")
    dividends: Decimal = Decimal("0")
    family_pension: Decimal = Decimal("0")
    gifts_taxable: Decimal = Decimal("0")
    lottery_winnings: Decimal = Decimal("0")
    foreign_income: Decimal = Decimal("0")
    other_taxable: Decimal = Decimal("0")


class DeductionsInput(BaseModel):
    sec_80c: Decimal = Decimal("0")
    sec_80ccc: Decimal = Decimal("0")
    sec_80ccd_1: Decimal = Decimal("0")
    sec_80ccd_1b: Decimal = Decimal("0")
    sec_80ccd_2: Decimal = Decimal("0")
    sec_80d_self: Decimal = Decimal("0")
    sec_80d_parents: Decimal = Decimal("0")
    parents_senior: bool = False
    sec_80dd: Decimal = Decimal("0")
    sec_80dd_severe: bool = False
    sec_80ddb: Decimal = Decimal("0")
    sec_80e: Decimal = Decimal("0")
    sec_80g: Decimal = Decimal("0")
    sec_80gg_rent: Decimal = Decimal("0")
    sec_80tta: Decimal = Decimal("0")
    sec_80ttb: Decimal = Decimal("0")
    sec_80u: Decimal = Decimal("0")
    sec_80u_severe: bool = False
    lta_exemption: Decimal = Decimal("0")


class TaxPaymentsInput(BaseModel):
    tds: Decimal = Decimal("0")
    tcs: Decimal = Decimal("0")
    advance_tax_q1: Decimal = Decimal("0")
    advance_tax_q2: Decimal = Decimal("0")
    advance_tax_q3: Decimal = Decimal("0")
    advance_tax_q4: Decimal = Decimal("0")
    self_assessment_tax: Decimal = Decimal("0")
    return_delay_months: int = 0
    is_belated: bool = False


class LossCarryForwardInput(BaseModel):
    bf_hp_loss: Decimal = Decimal("0")
    bf_stcl: Decimal = Decimal("0")
    bf_ltcl: Decimal = Decimal("0")
    bf_business_loss: Decimal = Decimal("0")


class TaxCalculationInput(BaseModel):
    tax_year_id: str = "TY2026-27"
    regime: Regime = "new"
    age: int = 32
    category: TaxpayerCategory = "individual"
    residential_status: ResidentialStatus = "resident"
    employer_type: EmployerType = "private"
    has_business_income: bool = False
    opted_out_previously: bool = False
    # Simple shorthand inputs (auto-wrapped into structured lists if detailed lists empty)
    gross_salary: Decimal = Decimal("0")
    house_property_income: Decimal = Decimal("0")
    business_income: Decimal = Decimal("0")
    stcg_111a: Decimal = Decimal("0")
    ltcg_112a: Decimal = Decimal("0")
    ltcg_112: Decimal = Decimal("0")
    vda_income: Decimal = Decimal("0")
    other_income: Decimal = Decimal("0")
    # Detailed inputs
    employers: list[SalaryEmployer] = Field(default_factory=list)
    house_properties: list[HousePropertyInput] = Field(default_factory=list)
    businesses: list[BusinessIncomeInput] = Field(default_factory=list)
    capital_gains_txns: list[CapitalGainTxn] = Field(default_factory=list)
    other_sources: Optional[OtherSourcesInput] = None
    deductions: DeductionsInput = Field(default_factory=DeductionsInput)
    losses: LossCarryForwardInput = Field(default_factory=LossCarryForwardInput)
    payments: TaxPaymentsInput = Field(default_factory=TaxPaymentsInput)


class SlabBreakdownItem(BaseModel):
    label: str
    rate_pct: Decimal
    taxable_amount: Decimal
    tax: Decimal


class TraceStep(BaseModel):
    step: int
    stage: str
    description: str
    section_ref: str
    amount: Decimal
    note: str = ""


class TaxCalculationResult(BaseModel):
    tax_year_id: str
    tax_year_label: str
    legislation: str
    legislation_version: str
    source_url: str
    verification_date: str
    regime: Regime
    regime_section: str
    effective_category: TaxpayerCategory
    gross_salary: Decimal
    salary_exemptions: Decimal
    standard_deduction: Decimal
    taxable_salary: Decimal
    house_property_income: Decimal
    business_income: Decimal
    presumptive_audit_required: bool
    capital_gains_stcg_111a: Decimal
    capital_gains_ltcg_112a: Decimal
    capital_gains_ltcg_112: Decimal
    capital_gains_vda: Decimal
    capital_gains_normal: Decimal
    other_income_normal: Decimal
    lottery_income: Decimal
    gross_total_income: Decimal
    loss_setoff_applied: Decimal
    deductions_claimed: Decimal
    deductions_allowed: Decimal
    deduction_breakdown: dict[str, Decimal]
    normal_taxable_income: Decimal
    special_taxable_income: Decimal
    net_taxable_income_raw: Decimal
    net_taxable_income_rounded: Decimal
    slab_breakdown: list[SlabBreakdownItem]
    normal_slab_tax: Decimal
    special_rate_tax: Decimal
    total_tax_before_rebate: Decimal
    rebate_amount: Decimal
    marginal_relief_rebate: Decimal
    tax_after_rebate: Decimal
    surcharge_rate_pct: Decimal
    surcharge_before_relief: Decimal
    surcharge_marginal_relief: Decimal
    surcharge_final: Decimal
    cess_amount: Decimal
    total_tax_liability_raw: Decimal
    total_tax_liability: Decimal
    interest_234a: Decimal
    interest_234b: Decimal
    interest_234c: Decimal
    fee_234f: Decimal
    total_interest_and_fees: Decimal
    total_credits: Decimal
    net_tax_payable: Decimal
    estimated_refund: Decimal
    effective_tax_rate_pct: Decimal
    warnings: list[str]
    regime_switching_eligible: bool
    regime_switching_note: str
    trace: list[TraceStep]


class RegimeComparisonResult(BaseModel):
    tax_year_id: str
    tax_year_label: str
    legislation: str
    old_regime: TaxCalculationResult
    new_regime: TaxCalculationResult
    recommended_regime: Regime
    savings_amount: Decimal
    breakeven_deduction_estimate: Decimal
    switching_eligible: bool
    switching_note: str
    summary: str