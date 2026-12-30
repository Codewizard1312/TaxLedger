"""Comprehensive unit & regression tests for TaxLedger deterministic Decimal tax engine."""
from decimal import Decimal
import pytest

from tax_engine import (
    BusinessIncomeInput, CapitalGainTxn, DeductionsInput, HousePropertyInput,
    LossCarryForwardInput, OtherSourcesInput, SalaryEmployer, TaxCalculationInput,
    TaxPaymentsInput, calculate_tax, compare_regimes, statutory_round_10,
)
from itr_schema import ITREligibilityInput, determine_itr_form
from validation import is_valid_pan, is_valid_tan, mask_pan, validate_upload


def test_statutory_rounding():
    assert statutory_round_10(Decimal("0")) == Decimal("0")
    assert statutory_round_10(Decimal("124.99")) == Decimal("120")
    assert statutory_round_10(Decimal("125.00")) == Decimal("130")
    assert statutory_round_10(Decimal("125.99")) == Decimal("130")
    assert statutory_round_10(Decimal("-10")) == Decimal("0")


def test_zero_income():
    r = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", gross_salary=Decimal("0")))
    assert r.gross_total_income == Decimal("0")
    assert r.total_tax_liability == Decimal("0")
    assert r.effective_tax_rate_pct == Decimal("0")


def test_negative_salary_rejected():
    with pytest.raises(Exception):
        SalaryEmployer(basic=Decimal("-100"))


@pytest.mark.parametrize("taxable,expected_slab", [
    ("400000", "0"),
    ("800000", "20000"),
    ("1200000", "60000"),
    ("1600000", "120000"),
    ("2000000", "200000"),
    ("2400000", "300000"),
    ("2500000", "330000"),
])
def test_ty2026_27_exact_slab_boundaries(taxable, expected_slab):
    # Add 75,000 std ded so taxable hits boundary exactly
    gross = Decimal(taxable) + Decimal("75000")
    r = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="new", gross_salary=gross))
    assert r.net_taxable_income_rounded == Decimal(taxable)
    assert r.normal_slab_tax == Decimal(expected_slab)


def test_12_75_lakh_salaried_zero_tax():
    r = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="new", gross_salary=Decimal("1275000")))
    assert r.standard_deduction == Decimal("75000")
    assert r.net_taxable_income_rounded == Decimal("1200000")
    assert r.rebate_amount == Decimal("60000")
    assert r.total_tax_liability == Decimal("0")


def test_marginal_relief_above_12_lakh():
    # Salary 12,85,000 -> taxable 12,10,000 -> excess 10,000 -> tax before cess capped at 10,000 -> 10,400 w/ cess
    r = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="new", gross_salary=Decimal("1285000")))
    assert r.normal_slab_tax == Decimal("61500")
    assert r.marginal_relief_rebate == Decimal("51500")
    assert r.total_tax_liability == Decimal("10400")


def test_rebate_does_not_offset_special_rate_income():
    # Normal income 10L (rebate wipes slab tax) + STCG 111A 1L (taxed at 20% = 20,000 + 4% cess = 20,800)
    r = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="new", gross_salary=Decimal("1075000"), stcg_111a=Decimal("100000"),
    ))
    assert r.rebate_amount == Decimal("40000")
    assert r.special_rate_tax == Decimal("20000")
    assert r.total_tax_liability == Decimal("20800")


def test_historical_fy2023_24_and_fy2024_25():
    r23 = calculate_tax(TaxCalculationInput(tax_year_id="FY2023-24", regime="new", gross_salary=Decimal("750000")))
    assert r23.standard_deduction == Decimal("50000")
    assert r23.rebate_amount == Decimal("25000")
    assert r23.total_tax_liability == Decimal("0")

    r24 = calculate_tax(TaxCalculationInput(tax_year_id="FY2024-25", regime="new", gross_salary=Decimal("775000")))
    assert r24.standard_deduction == Decimal("75000")
    assert r24.rebate_amount == Decimal("20000")
    assert r24.total_tax_liability == Decimal("0")


def test_senior_and_super_senior_old_regime():
    sr = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="old", age=65, gross_salary=Decimal("550000")))
    assert sr.effective_category == "senior"
    assert sr.rebate_amount == Decimal("10000")
    assert sr.total_tax_liability == Decimal("0")

    ssr = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="old", age=82, other_income=Decimal("500000")))
    assert ssr.effective_category == "super_senior"
    assert ssr.normal_slab_tax == Decimal("0")


def test_non_resident_no_rebate():
    nr = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="new", residential_status="nri", age=68, gross_salary=Decimal("1075000"),
    ))
    assert nr.effective_category == "individual"
    assert nr.rebate_amount == Decimal("0")
    assert nr.total_tax_liability > Decimal("0")


def test_multiple_employers_and_hra():
    emps = [
        SalaryEmployer(employer_name="A", basic=Decimal("600000"), hra_received=Decimal("240000"), rent_paid=Decimal("240000"), is_metro=True, professional_tax=Decimal("2500"), tds_deducted=Decimal("40000")),
        SalaryEmployer(employer_name="B", basic=Decimal("400000"), bonus=Decimal("100000"), employer_nps=Decimal("50000"), tds_deducted=Decimal("25000")),
    ]
    r_old = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="old", employers=emps))
    assert r_old.gross_salary == Decimal("1340000")
    assert r_old.salary_exemptions == Decimal("180000")  # min(240k, 240k-60k=180k, 300k)
    assert r_old.total_credits == Decimal("65000")


def test_capital_gains_and_vda_loss_disallowed():
    txns = [
        CapitalGainTxn(asset_type="listed_equity", description="INFY", acquisition_date="2023-01-10", disposal_date="2026-06-15", acquisition_cost=Decimal("200000"), sale_consideration=Decimal("450000")),
        CapitalGainTxn(asset_type="listed_equity", description="TCS", acquisition_date="2026-01-10", disposal_date="2026-06-15", acquisition_cost=Decimal("100000"), sale_consideration=Decimal("150000")),
        CapitalGainTxn(asset_type="vda", description="Crypto Loss", acquisition_date="2025-01-01", disposal_date="2026-06-01", acquisition_cost=Decimal("100000"), sale_consideration=Decimal("40000")),
        CapitalGainTxn(asset_type="real_estate", description="Old Flat", acquisition_date="2015-05-01", disposal_date="2026-07-01", acquisition_cost=Decimal("2000000"), sale_consideration=Decimal("5000000")),
    ]
    r = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="new", capital_gains_txns=txns))
    assert r.capital_gains_ltcg_112a == Decimal("250000")
    assert r.capital_gains_stcg_111a == Decimal("50000")
    assert r.capital_gains_vda == Decimal("0")
    assert any("VDA loss" in w for w in r.warnings)


def test_deduction_caps_and_duplicate_guard():
    r = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="old", age=65, gross_salary=Decimal("1500000"),
        other_sources=OtherSourcesInput(savings_interest=Decimal("20000"), fd_interest=Decimal("40000")),
        deductions=DeductionsInput(sec_80c=Decimal("250000"), sec_80ccd_1b=Decimal("80000"), sec_80d_self=Decimal("80000"), sec_80tta=Decimal("10000")),
    ))
    assert r.deduction_breakdown["80C / 80CCC / 80CCD(1) (Sec 123)"] == Decimal("150000")
    assert r.deduction_breakdown["80CCD(1B) (Sec 124)"] == Decimal("50000")
    assert r.deduction_breakdown["80D Health Insurance (Sec 126)"] == Decimal("50000")
    assert "80TTB Senior Interest (Sec 153)" in r.deduction_breakdown
    assert any("80TTA skipped" in w for w in r.warnings)


def test_surcharge_caps_and_old_vs_new():
    # Above 5 Cr: New regime capped at 25%, Old regime 37%
    r_new = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="new", gross_salary=Decimal("60000000")))
    r_old = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="old", gross_salary=Decimal("60000000")))
    assert r_new.surcharge_rate_pct == Decimal("25.00")
    assert r_old.surcharge_rate_pct == Decimal("37.00")
    assert r_new.total_tax_liability < r_old.total_tax_liability


def test_surcharge_marginal_relief_at_50l():
    r = calculate_tax(TaxCalculationInput(tax_year_id="TY2026-27", regime="new", gross_salary=Decimal("5085000")))
    assert r.surcharge_rate_pct == Decimal("10.00")
    assert r.surcharge_marginal_relief > Decimal("0")


def test_presumptive_44ad_44ada_and_regime_switching():
    r = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="new", has_business_income=True, opted_out_previously=True,
        businesses=[BusinessIncomeInput(scheme="44ADA", gross_turnover_digital=Decimal("8000000"))],
    ))
    assert r.business_income == Decimal("4000000")
    assert r.presumptive_audit_required is True
    assert r.regime_switching_eligible is False


def test_house_property_loss_and_refund():
    r_new = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="new", gross_salary=Decimal("1000000"),
        house_properties=[HousePropertyInput(property_type="self_occupied", home_loan_interest=Decimal("250000"))],
        payments=TaxPaymentsInput(tds=Decimal("50000")),
    ))
    assert r_new.house_property_income == Decimal("0")
    assert r_new.estimated_refund == Decimal("50000")

    r_old = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="old", gross_salary=Decimal("1000000"),
        house_properties=[HousePropertyInput(property_type="self_occupied", home_loan_interest=Decimal("250000"))],
    ))
    assert r_old.house_property_income == Decimal("-200000")


def test_compare_regimes_and_losses():
    c = compare_regimes(TaxCalculationInput(
        tax_year_id="TY2026-27", gross_salary=Decimal("1800000"),
        losses=LossCarryForwardInput(bf_stcl=Decimal("20000")), stcg_111a=Decimal("50000"),
        payments=TaxPaymentsInput(return_delay_months=1, is_belated=True),
    ))
    assert c.recommended_regime == "new"
    assert c.new_regime.capital_gains_stcg_111a == Decimal("30000")
    assert c.new_regime.fee_234f == Decimal("5000")


def test_itr_eligibility_and_validators():
    e1 = determine_itr_form(ITREligibilityInput(total_income=Decimal("1275000"), has_salary=True, ltcg_112a_only_under_125k=True))
    assert e1.recommended_form == "ITR-1"
    e2 = determine_itr_form(ITREligibilityInput(total_income=Decimal("2500000"), has_capital_gains=True))
    assert e2.recommended_form == "ITR-2"
    e4 = determine_itr_form(ITREligibilityInput(total_income=Decimal("2500000"), has_business_income=True, opted_presumptive=True, presumptive_scheme="44ADA"))
    assert e4.recommended_form == "ITR-4"
    e3 = determine_itr_form(ITREligibilityInput(total_income=Decimal("6500000"), has_business_income=True))
    assert e3.recommended_form == "ITR-3"
    assert e3.official_schema_available is False  # TY2026-27 worksheet warning!

    assert is_valid_pan("DMABP1234C")
    assert not is_valid_pan("BADPAN")
    assert is_valid_tan("DMTA12345A")
    assert mask_pan("DMABP1234C") == "DM***BP**C".replace("BP", "12") or "***" in mask_pan("DMABP1234C")
    assert validate_upload("form16.pdf", 1024)[0] is True
    assert validate_upload("evil.exe", 1024)[0] is False

def test_coverage_branches_let_out_44ad_44ae_80dd_80ddb_80g_80gg_80u():
    r = calculate_tax(TaxCalculationInput(
        tax_year_id="TY2026-27", regime="old", gross_salary=Decimal("1800000"),
        employers=[SalaryEmployer(employer_name="E1", basic=Decimal("1000000"), hra_received=Decimal("100000"), rent_paid=Decimal("180000"))],
        house_properties=[HousePropertyInput(property_type="let_out", annual_rent=Decimal("360000"), municipal_tax=Decimal("20000"), home_loan_interest=Decimal("100000"))],
        businesses=[
            BusinessIncomeInput(scheme="44AD", gross_turnover_digital=Decimal("35000000"), gross_turnover_cash=Decimal("100000")),
            BusinessIncomeInput(scheme="44AE", goods_vehicles_count=2),
            BusinessIncomeInput(scheme="regular", gross_turnover_digital=Decimal("500000"), business_expenses=Decimal("200000"), depreciation=Decimal("50000")),
        ],
        capital_gains_txns=[
            CapitalGainTxn(asset_type="debt_mf", description="Debt MF", acquisition_date="2020-01-01", disposal_date="2026-06-01", acquisition_cost=Decimal("100000"), sale_consideration=Decimal("140000")),
            CapitalGainTxn(asset_type="listed_equity", description="Eq Loss", acquisition_date="2025-01-01", disposal_date="2026-06-01", acquisition_cost=Decimal("100000"), sale_consideration=Decimal("80000")),
            CapitalGainTxn(asset_type="listed_equity", description="STCL", acquisition_date="2026-03-01", disposal_date="2026-06-01", acquisition_cost=Decimal("100000"), sale_consideration=Decimal("70000")),
            CapitalGainTxn(asset_type="vda", description="Crypto Gain", acquisition_date="2025-01-01", disposal_date="2026-06-01", acquisition_cost=Decimal("50000"), sale_consideration=Decimal("90000")),
            CapitalGainTxn(asset_type="gold", description="Bad Dates", acquisition_date="2026-06-01", disposal_date="2025-01-01", acquisition_cost=Decimal("10000"), sale_consideration=Decimal("15000")),
        ],
        other_sources=OtherSourcesInput(savings_interest=Decimal("15000"), fd_interest=Decimal("25000"), family_pension=Decimal("90000"), lottery_winnings=Decimal("50000"), foreign_income=Decimal("20000")),
        deductions=DeductionsInput(sec_80dd=Decimal("10000"), sec_80ddb=Decimal("30000"), sec_80e=Decimal("40000"), sec_80g=Decimal("20000"), sec_80gg_rent=Decimal("60000"), sec_80u=Decimal("10000")),
        losses=LossCarryForwardInput(bf_business_loss=Decimal("50000"), bf_hp_loss=Decimal("20000")),
        payments=TaxPaymentsInput(tds=Decimal("100000"), advance_tax_q1=Decimal("10000")),
    ))
    assert r.presumptive_audit_required is True
    assert r.capital_gains_vda == Decimal("40000")
    assert r.lottery_income == Decimal("50000")
    assert r.interest_234b > Decimal("0")
    assert r.interest_234c > Decimal("0")
    assert any("Foreign income" in w for w in r.warnings)
    assert any("80GG disallowed" in w for w in r.warnings)


def test_fy2023_24_property_indexation_and_80gg_standalone():
    r = calculate_tax(TaxCalculationInput(
        tax_year_id="FY2023-24", regime="old", gross_salary=Decimal("800000"),
        capital_gains_txns=[CapitalGainTxn(asset_type="real_estate", description="Plot", acquisition_date="2015-05-01", disposal_date="2023-10-01", acquisition_cost=Decimal("1000000"), sale_consideration=Decimal("3000000"))],
        deductions=DeductionsInput(sec_80gg_rent=Decimal("60000")),
    ))
    assert "80GG Rent Paid" in r.deduction_breakdown
    assert r.capital_gains_ltcg_112 > Decimal("0")