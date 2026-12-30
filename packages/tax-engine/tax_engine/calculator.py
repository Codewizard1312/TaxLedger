"""Deterministic Decimal Indian Income Tax Computation Engine (Act 1961 & Act 2025)."""
from __future__ import annotations

from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from typing import Any

from tax_rules import get_section_ref, get_tax_year_rule
from .capital_gains import compute_capital_gains_txns
from .models import (
    RegimeComparisonResult,
    SlabBreakdownItem,
    TaxCalculationInput,
    TaxCalculationResult,
    TaxpayerCategory,
    TraceStep,
)

ZERO = Decimal("0")
TEN = Decimal("10")
FIVE = Decimal("5")
HUNDRED = Decimal("100")


def round_rupee(val: Decimal) -> Decimal:
    return val.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def statutory_round_10(val: Decimal) -> Decimal:
    """Statutory rounding per Sec 288A/288B (1961 Act) & Sec 516 (2025 Act)."""
    if val <= ZERO:
        return ZERO
    whole = val.quantize(Decimal("1"), rounding=ROUND_DOWN)
    rem = whole % TEN
    return whole + (TEN - rem) if rem >= FIVE else whole - rem


def _compute_slabs(income: Decimal, slabs: list[dict[str, Any]]) -> tuple[Decimal, list[SlabBreakdownItem]]:
    remaining = max(ZERO, income)
    total = ZERO
    items: list[SlabBreakdownItem] = []
    for s in slabs:
        lo = Decimal(s["min"])
        hi = Decimal(s["max"]) if s["max"] is not None else None
        rate = Decimal(s["rate"])
        if remaining <= lo:
            band_income = ZERO
        elif hi is None:
            band_income = remaining - lo
        else:
            band_income = min(remaining, hi) - lo
        band_tax = (band_income * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        total += band_tax
        label = f"₹{int(lo):,} – ₹{int(hi):,}" if hi is not None else f"Above ₹{int(lo):,}"
        items.append(SlabBreakdownItem(
            label=label, rate_pct=(rate * HUNDRED).quantize(Decimal("0.01")),
            taxable_amount=round_rupee(band_income), tax=round_rupee(band_tax),
        ))
    return round_rupee(total), items


def _surcharge_rate(total_income: Decimal, surcharge_slabs: list[dict[str, Any]]) -> Decimal:
    rate = ZERO
    for s in surcharge_slabs:
        lo = Decimal(s["min"])
        hi = Decimal(s["max"]) if s["max"] is not None else None
        if total_income > lo and (hi is None or total_income <= hi):
            rate = Decimal(s["rate"])
    return rate


def _compute_raw_surcharge(
    normal_tax: Decimal, special_capped_tax: Decimal, special_uncapped_tax: Decimal,
    total_income: Decimal, surcharge_slabs: list[dict[str, Any]], special_cap: Decimal,
) -> tuple[Decimal, Decimal]:
    rate = _surcharge_rate(total_income, surcharge_slabs)
    if rate == ZERO:
        return ZERO, ZERO
    capped_rate = min(rate, special_cap)
    return rate, round_rupee((normal_tax + special_uncapped_tax) * rate + special_capped_tax * capped_rate)


def _apply_surcharge_with_marginal_relief(
    normal_tax: Decimal, special_capped_tax: Decimal, special_uncapped_tax: Decimal,
    total_income: Decimal, slabs: list[dict[str, Any]], surcharge_slabs: list[dict[str, Any]], special_cap: Decimal,
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    rate, raw_sur = _compute_raw_surcharge(
        normal_tax, special_capped_tax, special_uncapped_tax, total_income, surcharge_slabs, special_cap
    )
    if rate == ZERO:
        return ZERO, ZERO, ZERO, ZERO
    crossed = ZERO
    for s in surcharge_slabs:
        lo = Decimal(s["min"])
        if total_income > lo:
            crossed = lo
    if crossed <= ZERO:
        return rate, raw_sur, ZERO, raw_sur
    excess = total_income - crossed
    t_thr, _ = _compute_slabs(crossed, slabs)
    _, sur_thr = _compute_raw_surcharge(t_thr, ZERO, ZERO, crossed, surcharge_slabs, special_cap)
    base_tax = normal_tax + special_capped_tax + special_uncapped_tax
    max_allowed = t_thr + sur_thr + excess
    actual_total = base_tax + raw_sur
    relief = ZERO
    if actual_total > max_allowed and (base_tax - t_thr) <= excess:
        relief = min(raw_sur, round_rupee(actual_total - max_allowed))
    return rate, raw_sur, relief, max(ZERO, raw_sur - relief)


def _effective_category(inp: TaxCalculationInput) -> TaxpayerCategory:
    if inp.category == "huf":
        return "huf"
    if inp.residential_status != "resident":
        return "individual"
    if inp.age >= 80 or inp.category == "super_senior":
        return "super_senior"
    if inp.age >= 60 or inp.category == "senior":
        return "senior"
    return "individual"


def _compute_hra_exemption(emp) -> Decimal:
    if emp.hra_received <= ZERO or emp.rent_paid <= ZERO:
        return ZERO
    base = emp.basic + emp.da
    c1 = emp.hra_received
    c2 = max(ZERO, emp.rent_paid - Decimal("0.10") * base)
    c3 = (Decimal("0.50") if emp.is_metro else Decimal("0.40")) * base
    return round_rupee(max(ZERO, min(c1, c2, c3)))


def _check_regime_switching(inp: TaxCalculationInput, rule: dict[str, Any]) -> tuple[bool, str]:
    sec_ref = get_section_ref("new_regime", rule["legislation"])
    if inp.has_business_income and inp.opted_out_previously:
        return False, f"Business/professional taxpayers who opted out of {sec_ref} previously and returned cannot switch again."
    if inp.has_business_income:
        return True, f"Eligible to opt out of {sec_ref} via prescribed declaration (Form 10-IEA eq.); re-entry limits future switches."
    return True, f"Non-business taxpayers may freely choose New ({sec_ref}) or Old regime each year."

def calculate_tax(inp: TaxCalculationInput) -> TaxCalculationResult:
    rule = get_tax_year_rule(inp.tax_year_id)
    leg = rule["legislation"]
    regime_cfg = rule["new_regime"] if inp.regime == "new" else rule["old_regime"]
    caps = rule["deduction_caps"]
    cg_rules = rule["capital_gains"]
    pres = rule["presumptive"]
    is_resident = inp.residential_status == "resident"
    eff_cat = _effective_category(inp)

    warnings: list[str] = []
    trace: list[TraceStep] = []
    step_no = 1

    def add_trace(stage: str, desc: str, sec_key: str, amt: Decimal, note: str = ""):
        nonlocal step_no
        sec = get_section_ref(sec_key, leg) if sec_key not in ("", "Total") else sec_key
        trace.append(TraceStep(step=step_no, stage=stage, description=desc, section_ref=sec, amount=round_rupee(amt), note=note))
        step_no += 1

    # 1. Salary
    gross_salary = ZERO
    salary_exemptions = ZERO
    prof_tax_total = ZERO
    emp_nps_salary = ZERO
    tds_employers = ZERO
    if inp.employers:
        for emp in inp.employers:
            g = emp.basic + emp.da + emp.hra_received + emp.bonus + emp.commission + emp.pension + emp.other_allowances + emp.perquisites
            gross_salary += g
            hra_ex = _compute_hra_exemption(emp) if inp.regime == "old" else ZERO
            ex = hra_ex + (emp.exempt_allowances if inp.regime == "old" else ZERO)
            salary_exemptions += min(g, ex)
            prof_tax_total += min(Decimal("2500"), emp.professional_tax) if inp.regime == "old" else ZERO
            emp_nps_salary += emp.employer_nps
            tds_employers += emp.tds_deducted
    else:
        gross_salary = max(ZERO, inp.gross_salary)

    if inp.regime == "old":
        salary_exemptions += min(max(ZERO, gross_salary - salary_exemptions), inp.deductions.lta_exemption)

    std_ded = min(max(ZERO, gross_salary - salary_exemptions), Decimal(regime_cfg["standard_deduction"]))
    taxable_salary = max(ZERO, gross_salary - salary_exemptions - std_ded - prof_tax_total)
    add_trace("Salary", f"Gross salary ({len(inp.employers) or 1} employer)", "salary_std_deduction", gross_salary)
    if salary_exemptions > ZERO:
        add_trace("Salary", "Exempt allowances (HRA/LTA)", "salary_std_deduction", -salary_exemptions, "Old regime only")
    if std_ded > ZERO:
        add_trace("Salary", f"Standard deduction ({inp.regime} regime)", "salary_std_deduction", -std_ded)
    if prof_tax_total > ZERO:
        add_trace("Salary", "Professional tax", "salary_std_deduction", -prof_tax_total, "Old regime only")

    # 2. House Property
    hp_total = ZERO
    if inp.house_properties:
        so_cap = Decimal(caps["hp_self_occupied_interest"])
        for hp in inp.house_properties:
            share = min(HUNDRED, max(ZERO, hp.ownership_share_pct)) / HUNDRED
            if hp.property_type == "self_occupied":
                if inp.regime == "old":
                    hp_total -= min(hp.home_loan_interest * share, so_cap)
                else:
                    warnings.append(f"Self-occupied loan interest on '{hp.label}' is disallowed under the new regime.")
            else:
                nav = max(ZERO, (hp.annual_rent - hp.municipal_tax) * share)
                hp_total += nav - round_rupee(nav * Decimal("0.30")) - (hp.home_loan_interest * share)
    else:
        hp_total = inp.house_property_income

    if inp.regime == "new" and hp_total < ZERO:
        warnings.append(f"House property loss ₹{round_rupee(abs(hp_total)):,} cannot be set off under new regime.")
        hp_total = ZERO
    elif inp.regime == "old" and hp_total < -Decimal(caps["hp_loss_setoff_cap"]):
        excess_hp = abs(hp_total) - Decimal(caps["hp_loss_setoff_cap"])
        hp_total = -Decimal(caps["hp_loss_setoff_cap"])
        warnings.append(f"HP loss set-off capped at ₹2,00,000; ₹{round_rupee(excess_hp):,} carried forward.")
    add_trace("House Property", "Net house property income / (loss)", "hp_interest", hp_total)

    # 3. Business / Profession
    biz_total = ZERO
    audit_required = False
    if inp.businesses:
        for b in inp.businesses:
            to = b.gross_turnover_digital + b.gross_turnover_cash
            dig_ratio = (b.gross_turnover_digital / to) if to > ZERO else Decimal("1")
            if b.scheme == "44AD":
                lim = Decimal(pres["44ad_limit_digital"]) if dig_ratio >= Decimal(pres["digital_receipt_min_ratio"]) else Decimal(pres["44ad_limit_standard"])
                if to > lim:
                    audit_required = True
                    warnings.append(f"Turnover ₹{round_rupee(to):,} exceeds 44AD/Sec 58 limit ₹{round_rupee(lim):,}; tax audit may apply.")
                min_p = b.gross_turnover_digital * Decimal(pres["44ad_rate_digital"]) + b.gross_turnover_cash * Decimal(pres["44ad_rate_cash"])
                biz_total += max(b.declared_profit, round_rupee(min_p))
            elif b.scheme == "44ADA":
                lim = Decimal(pres["44ada_limit_digital"]) if dig_ratio >= Decimal(pres["digital_receipt_min_ratio"]) else Decimal(pres["44ada_limit_standard"])
                if to > lim:
                    audit_required = True
                    warnings.append(f"Receipts ₹{round_rupee(to):,} exceed 44ADA/Sec 58 limit ₹{round_rupee(lim):,}; tax audit may apply.")
                biz_total += max(b.declared_profit, round_rupee(to * Decimal(pres["44ada_rate"])))
            elif b.scheme == "44AE":
                biz_total += max(b.declared_profit, Decimal(b.goods_vehicles_count) * Decimal("90000"))
            else:
                if to > Decimal("10000000") and dig_ratio < Decimal(pres["digital_receipt_min_ratio"]):
                    audit_required = True
                biz_total += b.declared_profit if b.declared_profit > ZERO else max(ZERO, to - b.business_expenses - b.depreciation)
    else:
        biz_total = max(ZERO, inp.business_income)
    if biz_total > ZERO:
        add_trace("Business/Profession", "Taxable business / professional income", "presumptive_44ad_ada", biz_total)

    # 4. Capital Gains
    stcg_111a = max(ZERO, inp.stcg_111a)
    ltcg_112a = max(ZERO, inp.ltcg_112a)
    ltcg_112 = max(ZERO, inp.ltcg_112)
    vda_gain = max(ZERO, inp.vda_income)
    stcg_normal = ZERO
    stcl_pool = max(ZERO, inp.losses.bf_stcl)
    ltcl_pool = max(ZERO, inp.losses.bf_ltcl)
    alt_idx_diff = ZERO

    if inp.capital_gains_txns:
        cg = compute_capital_gains_txns(inp.capital_gains_txns, cg_rules, is_resident)
        stcg_111a += cg["stcg_111a"]
        ltcg_112a += cg["ltcg_112a"]
        ltcg_112 += cg["ltcg_112"]
        stcg_normal += cg["stcg_normal"]
        vda_gain += cg["vda_gain"]
        stcl_pool += cg["stcl_pool"]
        ltcl_pool += cg["ltcl_pool"]
        alt_idx_diff = cg["alt_indexed_ltcg_tax_diff"]
        warnings.extend(cg["warnings"])

    loss_setoff = ZERO
    u = min(stcl_pool, stcg_normal); stcg_normal -= u; stcl_pool -= u; loss_setoff += u
    u = min(stcl_pool, stcg_111a); stcg_111a -= u; stcl_pool -= u; loss_setoff += u
    u = min(stcl_pool, ltcg_112); ltcg_112 -= u; stcl_pool -= u; loss_setoff += u
    u = min(stcl_pool, ltcg_112a); ltcg_112a -= u; stcl_pool -= u; loss_setoff += u
    u = min(ltcl_pool, ltcg_112); ltcg_112 -= u; ltcl_pool -= u; loss_setoff += u
    u = min(ltcl_pool, ltcg_112a); ltcg_112a -= u; ltcl_pool -= u; loss_setoff += u

    cg_total = stcg_111a + ltcg_112a + ltcg_112 + vda_gain + stcg_normal
    if cg_total > ZERO:
        add_trace("Capital Gains", f"111A ₹{round_rupee(stcg_111a):,} | 112A ₹{round_rupee(ltcg_112a):,} | 112 ₹{round_rupee(ltcg_112):,} | VDA ₹{round_rupee(vda_gain):,}", "ltcg_112a", cg_total)

    # 5. Other Sources
    other_normal = ZERO
    lottery_income = ZERO
    savings_int = ZERO
    fd_int = ZERO
    if inp.other_sources:
        os = inp.other_sources
        savings_int = os.savings_interest
        fd_int = os.fd_interest
        fp_ded = min(os.family_pension / Decimal("3"), Decimal(regime_cfg["family_pension_deduction_cap"])) if os.family_pension > ZERO else ZERO
        other_normal = savings_int + fd_int + os.dividends + max(ZERO, os.family_pension - fp_ded) + os.gifts_taxable + os.foreign_income + os.other_taxable
        lottery_income = os.lottery_winnings
        if os.foreign_income > ZERO:
            warnings.append("Foreign income requires CA review for DTAA relief and Schedule FA disclosures.")
    else:
        other_normal = max(ZERO, inp.other_income)
    if other_normal + lottery_income > ZERO:
        add_trace("Other Sources", "Interest, dividends, family pension & other", "Total", other_normal + lottery_income)

    # 6. Brought-forward losses & aggregation
    if inp.losses.bf_business_loss > ZERO and biz_total > ZERO:
        u = min(inp.losses.bf_business_loss, biz_total); biz_total -= u; loss_setoff += u
    normal_gti = max(ZERO, taxable_salary + hp_total + biz_total + stcg_normal + other_normal)
    if inp.losses.bf_hp_loss > ZERO and normal_gti > ZERO and inp.regime == "old":
        u = min(inp.losses.bf_hp_loss, normal_gti); normal_gti -= u; loss_setoff += u
    special_gross = stcg_111a + ltcg_112a + ltcg_112 + vda_gain + lottery_income
    gti = normal_gti + special_gross
    add_trace("Aggregation", "Gross Total Income", "Total", gti)

    # 7. Deductions
    ded = inp.deductions
    ded_bd: dict[str, Decimal] = {}
    claimed = (
        ded.sec_80c + ded.sec_80ccc + ded.sec_80ccd_1 + ded.sec_80ccd_1b + ded.sec_80ccd_2
        + ded.sec_80d_self + ded.sec_80d_parents + ded.sec_80dd + ded.sec_80ddb
        + ded.sec_80e + ded.sec_80g + ded.sec_80gg_rent + ded.sec_80tta + ded.sec_80ttb + ded.sec_80u
    )
    emp_nps_in = max(ded.sec_80ccd_2, emp_nps_salary)
    nps_pct = Decimal(regime_cfg["employer_nps_pct_govt"] if inp.employer_type == "govt" else regime_cfg["employer_nps_pct_private"])
    nps_base = gross_salary if gross_salary > ZERO else taxable_salary
    nps_2 = round_rupee(min(emp_nps_in, nps_base * nps_pct)) if nps_base > ZERO else ZERO
    if nps_2 > ZERO:
        ded_bd["80CCD(2) / Sec 124 (Employer NPS)"] = nps_2

    if inp.regime == "old":
        c_comb = min(ded.sec_80c + ded.sec_80ccc + ded.sec_80ccd_1, Decimal(caps["80C_80CCC_80CCD1_combined"]))
        if c_comb > ZERO: ded_bd["80C / 80CCC / 80CCD(1) (Sec 123)"] = round_rupee(c_comb)
        if ded.sec_80ccd_1b > ZERO: ded_bd["80CCD(1B) (Sec 124)"] = round_rupee(min(ded.sec_80ccd_1b, Decimal(caps["80CCD_1B"])))
        d_s_cap = Decimal(caps["80D_self_senior"] if eff_cat in ("senior", "super_senior") else caps["80D_self_below_60"])
        d_p_cap = Decimal(caps["80D_parents_senior"] if ded.parents_senior else caps["80D_parents_below_60"])
        d_tot = min(ded.sec_80d_self, d_s_cap) + min(ded.sec_80d_parents, d_p_cap)
        if d_tot > ZERO: ded_bd["80D Health Insurance (Sec 126)"] = round_rupee(d_tot)
        if ded.sec_80dd > ZERO: ded_bd["80DD Dependent Disability (Sec 127)"] = Decimal(caps["80DD_severe"] if ded.sec_80dd_severe else caps["80DD_normal"])
        if ded.sec_80ddb > ZERO:
            ddb_cap = Decimal(caps["80DDB_senior"] if eff_cat in ("senior", "super_senior") else caps["80DDB_below_60"])
            ded_bd["80DDB Specified Diseases (Sec 128)"] = round_rupee(min(ded.sec_80ddb, ddb_cap))
        if ded.sec_80e > ZERO: ded_bd["80E Education Loan (Sec 129)"] = round_rupee(ded.sec_80e)
        if ded.sec_80g > ZERO: ded_bd["80G Donations (Sec 133)"] = round_rupee(ded.sec_80g)
        if ded.sec_80gg_rent > ZERO:
            if any(e.hra_received > ZERO for e in inp.employers):
                warnings.append("80GG disallowed alongside HRA exemption.")
            else:
                ded_bd["80GG Rent Paid"] = round_rupee(min(ded.sec_80gg_rent, Decimal(caps["80GG_monthly"]) * Decimal("12")))
        if eff_cat in ("senior", "super_senior") and is_resident:
            ttb_b = ded.sec_80ttb if ded.sec_80ttb > ZERO else (savings_int + fd_int)
            if ttb_b > ZERO: ded_bd["80TTB Senior Interest (Sec 153)"] = round_rupee(min(ttb_b, Decimal(caps["80TTB"])))
            if ded.sec_80tta > ZERO: warnings.append("80TTA skipped — resident seniors claim 80TTB (duplicate prevented).")
        else:
            tta_b = ded.sec_80tta if ded.sec_80tta > ZERO else savings_int
            if tta_b > ZERO: ded_bd["80TTA Savings Interest (Sec 153)"] = round_rupee(min(tta_b, Decimal(caps["80TTA"])))
        if ded.sec_80u > ZERO: ded_bd["80U Self Disability (Sec 154)"] = Decimal(caps["80U_severe"] if ded.sec_80u_severe else caps["80U_normal"])

    ded_allowed = min(normal_gti, sum(ded_bd.values(), ZERO))
    if ded_allowed > ZERO:
        add_trace("Deductions", f"Allowed deductions ({len(ded_bd)} items)", "ded_80c", -ded_allowed)

    normal_taxable = max(ZERO, normal_gti - ded_allowed)
    net_raw = normal_taxable + special_gross
    net_rounded = statutory_round_10(net_raw)
    if net_rounded < net_raw:
        normal_taxable = max(ZERO, normal_taxable - (net_raw - net_rounded))
    elif net_rounded > net_raw:
        normal_taxable += (net_rounded - net_raw)
    add_trace("Taxable Income", "Net taxable income (rounded to ₹10)", "rounding", net_rounded)

    # 8. Slabs & Special Tax
    if inp.regime == "new":
        slabs = regime_cfg["slabs"]
    elif eff_cat == "super_senior":
        slabs = regime_cfg["slabs_super_senior"]
    elif eff_cat == "senior":
        slabs = regime_cfg["slabs_senior"]
    else:
        slabs = regime_cfg["slabs_general"]

    normal_slab_tax, slab_bd = _compute_slabs(normal_taxable, slabs)
    add_trace("Normal Tax", f"Progressive slab tax ({regime_cfg['section']})", "new_regime" if inp.regime == "new" else "Total", normal_slab_tax)

    t_111a = round_rupee(stcg_111a * Decimal(cg_rules["stcg_111a_rate"]))
    t_112a = round_rupee(max(ZERO, ltcg_112a - Decimal(cg_rules["ltcg_112a_exemption"])) * Decimal(cg_rules["ltcg_112a_rate"]))
    t_112 = max(ZERO, round_rupee(ltcg_112 * Decimal(cg_rules["ltcg_112_other_rate"])) - round_rupee(alt_idx_diff))
    t_vda = round_rupee(vda_gain * Decimal(cg_rules["vda_rate"]))
    t_lot = round_rupee(lottery_income * Decimal(cg_rules["lottery_rate"]))
    spec_capped = t_111a + t_112a + t_112
    spec_uncapped = t_vda + t_lot
    spec_tax = spec_capped + spec_uncapped
    if spec_tax > ZERO:
        add_trace("Special Tax", "Capital gains, VDA & lottery tax", "ltcg_112a", spec_tax, "Excluded from rebate")

    # 9. Rebate & Marginal Relief
    rebate = ZERO
    mr_rebate = ZERO
    thr = Decimal(regime_cfg["rebate_threshold"])
    rmax = Decimal(regime_cfg["rebate_max"])
    if is_resident and eff_cat != "huf":
        if normal_taxable <= thr:
            rebate = min(normal_slab_tax, rmax)
            if rebate > ZERO:
                add_trace("Rebate", f"Rebate up to ₹{int(rmax):,} (normal income ≤ ₹{int(thr):,})", "rebate_87a", -rebate)
        elif regime_cfg["rebate_marginal_relief"] and inp.regime == "new":
            excess = normal_taxable - thr
            if normal_slab_tax > excess:
                mr_rebate = round_rupee(normal_slab_tax - excess)
                add_trace("Marginal Relief", f"Rebate marginal relief above ₹{int(thr):,}", "rebate_87a", -mr_rebate)
    elif not is_resident:
        warnings.append("Non-residents are ineligible for Sec 87A / 156 rebate and senior citizen slab benefits.")

    normal_after_rebate = max(ZERO, normal_slab_tax - rebate - mr_rebate)
    tax_after_rebate = normal_after_rebate + spec_tax

    # 10. Surcharge & Cess
    s_rate, s_raw, s_mr, s_final = _apply_surcharge_with_marginal_relief(
        normal_after_rebate, spec_capped, spec_uncapped, net_rounded,
        slabs, regime_cfg["surcharge_slabs"], Decimal(regime_cfg["special_income_surcharge_cap"]),
    )
    if s_final > ZERO or s_mr > ZERO:
        add_trace("Surcharge", f"Surcharge {(s_rate * HUNDRED).quantize(Decimal('0'))}% (net of ₹{s_mr:,} MR)", "Total", s_final)

    cess = round_rupee((tax_after_rebate + s_final) * Decimal(rule["cess_rate"]))
    if cess > ZERO:
        add_trace("Cess", "Health & Education Cess (4%)", "Total", cess)
    total_raw = tax_after_rebate + s_final + cess
    total_tax = statutory_round_10(total_raw)
    add_trace("Total Tax", "Total tax liability (rounded to ₹10)", "rounding", total_tax)

    # 11. Credits & Interest
    pay = inp.payments
    tds_tot = max(pay.tds, tds_employers) if inp.employers else pay.tds
    adv_paid = pay.advance_tax_q1 + pay.advance_tax_q2 + pay.advance_tax_q3 + pay.advance_tax_q4
    credits = tds_tot + pay.tcs + adv_paid + pay.self_assessment_tax
    assessed = max(ZERO, total_tax - tds_tot - pay.tcs)

    i_234a = i_234b = i_234c = f_234f = ZERO
    if assessed >= Decimal("10000") and not (eff_cat in ("senior", "super_senior") and not inp.has_business_income and is_resident):
        if adv_paid < assessed * Decimal("0.90"):
            i_234b = round_rupee((assessed - adv_paid) * Decimal("0.01") * Decimal("3"))
        for pct, cum, mos in (
            (Decimal("0.15"), pay.advance_tax_q1, Decimal("3")),
            (Decimal("0.45"), pay.advance_tax_q1 + pay.advance_tax_q2, Decimal("3")),
            (Decimal("0.75"), pay.advance_tax_q1 + pay.advance_tax_q2 + pay.advance_tax_q3, Decimal("3")),
            (Decimal("1.00"), adv_paid, Decimal("1")),
        ):
            req = assessed * pct
            if cum < req:
                i_234c += round_rupee((req - cum) * Decimal("0.01") * mos)
    if pay.return_delay_months > 0 and total_tax > credits:
        i_234a = round_rupee((total_tax - credits) * Decimal("0.01") * Decimal(pay.return_delay_months))
    if pay.is_belated and net_rounded > Decimal("250000"):
        f_234f = Decimal("1000") if net_rounded <= Decimal("500000") else Decimal("5000")

    tot_if = i_234a + i_234b + i_234c + f_234f
    bal = (total_tax + tot_if) - credits
    payable = statutory_round_10(bal) if bal > ZERO else ZERO
    refund = statutory_round_10(abs(bal)) if bal < ZERO else ZERO
    eff_rate = (total_tax * HUNDRED / gti).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if gti > ZERO else ZERO
    sw_ok, sw_note = _check_regime_switching(inp, rule)

    return TaxCalculationResult(
        tax_year_id=rule["id"], tax_year_label=rule["label"], legislation=leg,
        legislation_version=rule["legislation_version"], source_url=rule["source_url"],
        verification_date=rule["verification_date"], regime=inp.regime,
        regime_section=regime_cfg["section"], effective_category=eff_cat,
        gross_salary=round_rupee(gross_salary), salary_exemptions=round_rupee(salary_exemptions),
        standard_deduction=round_rupee(std_ded), taxable_salary=round_rupee(taxable_salary),
        house_property_income=round_rupee(hp_total), business_income=round_rupee(biz_total),
        presumptive_audit_required=audit_required,
        capital_gains_stcg_111a=round_rupee(stcg_111a), capital_gains_ltcg_112a=round_rupee(ltcg_112a),
        capital_gains_ltcg_112=round_rupee(ltcg_112), capital_gains_vda=round_rupee(vda_gain),
        capital_gains_normal=round_rupee(stcg_normal), other_income_normal=round_rupee(other_normal),
        lottery_income=round_rupee(lottery_income), gross_total_income=round_rupee(gti),
        loss_setoff_applied=round_rupee(loss_setoff), deductions_claimed=round_rupee(claimed),
        deductions_allowed=round_rupee(ded_allowed), deduction_breakdown=ded_bd,
        normal_taxable_income=round_rupee(normal_taxable), special_taxable_income=round_rupee(special_gross),
        net_taxable_income_raw=round_rupee(net_raw), net_taxable_income_rounded=net_rounded,
        slab_breakdown=slab_bd, normal_slab_tax=normal_slab_tax, special_rate_tax=spec_tax,
        total_tax_before_rebate=normal_slab_tax + spec_tax, rebate_amount=rebate,
        marginal_relief_rebate=mr_rebate, tax_after_rebate=tax_after_rebate,
        surcharge_rate_pct=(s_rate * HUNDRED).quantize(Decimal("0.01")),
        surcharge_before_relief=s_raw, surcharge_marginal_relief=s_mr, surcharge_final=s_final,
        cess_amount=cess, total_tax_liability_raw=round_rupee(total_raw), total_tax_liability=total_tax,
        interest_234a=i_234a, interest_234b=i_234b, interest_234c=i_234c, fee_234f=f_234f,
        total_interest_and_fees=tot_if, total_credits=round_rupee(credits),
        net_tax_payable=payable, estimated_refund=refund, effective_tax_rate_pct=eff_rate,
        warnings=warnings, regime_switching_eligible=sw_ok, regime_switching_note=sw_note, trace=trace,
    )


def _solve_breakeven(base_inp: TaxCalculationInput, new_tax: Decimal) -> Decimal:
    old_zero = calculate_tax(base_inp.model_copy(update={"regime": "old"}))
    if old_zero.total_tax_liability <= new_tax:
        return ZERO
    lo, hi = ZERO, max(Decimal("2000000"), base_inp.gross_salary)
    for _ in range(30):
        mid = ((lo + hi) / Decimal("2")).quantize(Decimal("1"))
        d = base_inp.deductions.model_copy(update={"sec_80e": base_inp.deductions.sec_80e + mid})
        if calculate_tax(base_inp.model_copy(update={"regime": "old", "deductions": d})).total_tax_liability <= new_tax:
            hi = mid
        else:
            lo = mid
    return round_rupee(hi)


def compare_regimes(inp: TaxCalculationInput) -> RegimeComparisonResult:
    old_res = calculate_tax(inp.model_copy(update={"regime": "old"}))
    new_res = calculate_tax(inp.model_copy(update={"regime": "new"}))
    if new_res.total_tax_liability <= old_res.total_tax_liability:
        rec, savings = "new", old_res.total_tax_liability - new_res.total_tax_liability
        summary = f"New Tax Regime ({new_res.regime_section}) saves ₹{int(savings):,} (effective rate {new_res.effective_tax_rate_pct}% vs {old_res.effective_tax_rate_pct}%)."
    else:
        rec, savings = "old", new_res.total_tax_liability - old_res.total_tax_liability
        summary = f"Old Tax Regime saves ₹{int(savings):,} with ₹{int(old_res.deductions_allowed):,} in deductions."
    return RegimeComparisonResult(
        tax_year_id=new_res.tax_year_id, tax_year_label=new_res.tax_year_label, legislation=new_res.legislation,
        old_regime=old_res, new_regime=new_res, recommended_regime=rec, savings_amount=savings,
        breakeven_deduction_estimate=_solve_breakeven(inp, new_res.total_tax_liability),
        switching_eligible=new_res.regime_switching_eligible, switching_note=new_res.regime_switching_note,
        summary=summary,
    )