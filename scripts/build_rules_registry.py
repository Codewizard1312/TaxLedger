"""Generate the versioned official Indian taxation rule registry JSON."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BASE_CAPS = {
    "80C_80CCC_80CCD1_combined": "150000",
    "80CCD_1B": "50000",
    "80D_self_below_60": "25000",
    "80D_self_senior": "50000",
    "80D_parents_below_60": "25000",
    "80D_parents_senior": "50000",
    "80D_preventive_sublimit": "5000",
    "80DD_normal": "75000",
    "80DD_severe": "125000",
    "80DDB_below_60": "40000",
    "80DDB_senior": "100000",
    "80GG_monthly": "5000",
    "80TTA": "10000",
    "80TTB": "50000",
    "80U_normal": "75000",
    "80U_severe": "125000",
    "hp_self_occupied_interest": "200000",
    "hp_loss_setoff_cap": "200000",
}

PRESUMPTIVE = {
    "44ad_limit_standard": "20000000",
    "44ad_limit_digital": "30000000",
    "44ad_rate_digital": "0.06",
    "44ad_rate_cash": "0.08",
    "44ada_limit_standard": "5000000",
    "44ada_limit_digital": "7500000",
    "44ada_rate": "0.50",
    "digital_receipt_min_ratio": "0.95",
}

OLD_SLABS_GENERAL = [
    {"min": "0", "max": "250000", "rate": "0.00"},
    {"min": "250000", "max": "500000", "rate": "0.05"},
    {"min": "500000", "max": "1000000", "rate": "0.20"},
    {"min": "1000000", "max": None, "rate": "0.30"},
]
OLD_SLABS_SENIOR = [
    {"min": "0", "max": "300000", "rate": "0.00"},
    {"min": "300000", "max": "500000", "rate": "0.05"},
    {"min": "500000", "max": "1000000", "rate": "0.20"},
    {"min": "1000000", "max": None, "rate": "0.30"},
]
OLD_SLABS_SUPER = [
    {"min": "0", "max": "500000", "rate": "0.00"},
    {"min": "500000", "max": "1000000", "rate": "0.20"},
    {"min": "1000000", "max": None, "rate": "0.30"},
]
SURCHARGE_NEW = [
    {"min": "0", "max": "5000000", "rate": "0.00"},
    {"min": "5000000", "max": "10000000", "rate": "0.10"},
    {"min": "10000000", "max": "20000000", "rate": "0.15"},
    {"min": "20000000", "max": None, "rate": "0.25"},
]
SURCHARGE_OLD = [
    {"min": "0", "max": "5000000", "rate": "0.00"},
    {"min": "5000000", "max": "10000000", "rate": "0.10"},
    {"min": "10000000", "max": "20000000", "rate": "0.15"},
    {"min": "20000000", "max": "50000000", "rate": "0.25"},
    {"min": "50000000", "max": None, "rate": "0.37"},
]

def old_regime_block(section="Normal Provisions (1961 Act)"):
    return {
        "section": section,
        "slabs_general": OLD_SLABS_GENERAL,
        "slabs_senior": OLD_SLABS_SENIOR,
        "slabs_super_senior": OLD_SLABS_SUPER,
        "standard_deduction": "50000",
        "family_pension_deduction_cap": "15000",
        "rebate_threshold": "500000",
        "rebate_max": "12500",
        "rebate_marginal_relief": False,
        "employer_nps_pct_private": "0.10",
        "employer_nps_pct_govt": "0.14",
        "surcharge_slabs": SURCHARGE_OLD,
        "special_income_surcharge_cap": "0.15",
    }

def deadlines_for(start_yr: int, end_yr: int, revised_yr: int, revised_month: str = "12-31", note: str = ""):
    suffix = f" ({note})" if note else ""
    return [
        {"id": "ADV-1", "title": "Advance Tax — 1st Instalment (15%)", "date": f"{start_yr}-06-15", "category": "Advance Tax", "applies_to": f"Net tax payable >= ₹10,000 (excl. resident senior non-business){suffix}"},
        {"id": "ADV-2", "title": "Advance Tax — 2nd Instalment (45%)", "date": f"{start_yr}-09-15", "category": "Advance Tax", "applies_to": "Net tax payable >= ₹10,000"},
        {"id": "ADV-3", "title": "Advance Tax — 3rd Instalment (75%)", "date": f"{start_yr}-12-15", "category": "Advance Tax", "applies_to": "Net tax payable >= ₹10,000"},
        {"id": "ADV-4", "title": "Advance Tax — 4th Instalment (100%)", "date": f"{end_yr}-03-15", "category": "Advance Tax", "applies_to": "All eligible taxpayers incl. presumptive (100% single shot)"},
        {"id": "ITR-NA", "title": "ITR Filing Due Date (Non-Audit)", "date": f"{end_yr}-07-31", "category": "ITR Filing", "applies_to": f"Individuals / HUFs not subject to tax audit{suffix}"},
        {"id": "AUD-REP", "title": "Tax Audit Report (Form 3CB-3CD / eq.)", "date": f"{end_yr}-09-30", "category": "Tax Audit", "applies_to": "Business / Profession requiring statutory audit"},
        {"id": "ITR-AUD", "title": "ITR Filing Due Date (Audit Cases)", "date": f"{end_yr}-10-31", "category": "ITR Filing", "applies_to": "Audit cases"},
        {"id": "ITR-REV", "title": "Belated / Revised Return Deadline", "date": f"{revised_yr}-{revised_month}", "category": "Revised / Belated", "applies_to": f"Verify CBDT notification{suffix}"},
    ]

SLABS_2023_24 = [
    {"min": "0", "max": "300000", "rate": "0.00"},
    {"min": "300000", "max": "600000", "rate": "0.05"},
    {"min": "600000", "max": "900000", "rate": "0.10"},
    {"min": "900000", "max": "1200000", "rate": "0.15"},
    {"min": "1200000", "max": "1500000", "rate": "0.20"},
    {"min": "1500000", "max": None, "rate": "0.30"},
]
SLABS_2024_25 = [
    {"min": "0", "max": "300000", "rate": "0.00"},
    {"min": "300000", "max": "700000", "rate": "0.05"},
    {"min": "700000", "max": "1000000", "rate": "0.10"},
    {"min": "1000000", "max": "1200000", "rate": "0.15"},
    {"min": "1200000", "max": "1500000", "rate": "0.20"},
    {"min": "1500000", "max": None, "rate": "0.30"},
]
SLABS_2025_26 = [
    {"min": "0", "max": "400000", "rate": "0.00"},
    {"min": "400000", "max": "800000", "rate": "0.05"},
    {"min": "800000", "max": "1200000", "rate": "0.10"},
    {"min": "1200000", "max": "1600000", "rate": "0.15"},
    {"min": "1600000", "max": "2000000", "rate": "0.20"},
    {"min": "2000000", "max": "2400000", "rate": "0.25"},
    {"min": "2400000", "max": None, "rate": "0.30"},
]

CG_2023_24 = {"stcg_111a_rate": "0.15", "ltcg_112a_rate": "0.10", "ltcg_112a_exemption": "100000", "ltcg_112_other_rate": "0.20", "ltcg_112_unlisted_indexation": True, "vda_rate": "0.30", "lottery_rate": "0.30", "property_grandfather_cutoff": None}
CG_POST_2024 = {"stcg_111a_rate": "0.20", "ltcg_112a_rate": "0.125", "ltcg_112a_exemption": "125000", "ltcg_112_other_rate": "0.125", "ltcg_112_unlisted_indexation": False, "vda_rate": "0.30", "lottery_rate": "0.30", "property_grandfather_cutoff": "2024-07-23"}

REGISTRY = {
    "registry_version": "2026.12.1",
    "last_verified_date": "2026-12-30",
    "disclaimer": "Independent educational and professional portfolio project. Not government-endorsed or an official tax-filing utility.",
    "official_sources": [
        {"id": "SRC-IT-PORTAL", "title": "Income Tax e-Filing Portal", "url": "https://www.incometax.gov.in/", "authority": "Income Tax Department, Government of India", "verified_date": "2026-12-30"},
        {"id": "SRC-IT-INDIA", "title": "Income Tax India — Acts, Rules, Notifications & CII", "url": "https://www.incometaxindia.gov.in/", "authority": "Central Board of Direct Taxes (CBDT)", "verified_date": "2026-12-30"},
        {"id": "SRC-BUDGET", "title": "Union Budget Documents", "url": "https://www.indiabudget.gov.in/", "authority": "Ministry of Finance, Government of India", "verified_date": "2026-12-30"},
        {"id": "SRC-INDIACODE", "title": "India Code — Central Acts Repository", "url": "https://www.indiacode.nic.in/", "authority": "Legislative Department, Ministry of Law & Justice", "verified_date": "2026-12-30"},
        {"id": "SRC-GST", "title": "GST Portal (Turnover Reconciliation Reference)", "url": "https://www.gst.gov.in/", "authority": "GSTN", "verified_date": "2026-12-30"},
    ],
    "cii_table": {
        "2001-02": 100, "2002-03": 105, "2003-04": 109, "2004-05": 113, "2005-06": 117,
        "2006-07": 122, "2007-08": 129, "2008-09": 137, "2009-10": 148, "2010-11": 167,
        "2011-12": 184, "2012-13": 200, "2013-14": 220, "2014-15": 240, "2015-16": 254,
        "2016-17": 264, "2017-18": 272, "2018-19": 280, "2019-20": 289, "2020-21": 301,
        "2021-22": 317, "2022-23": 331, "2023-24": 348, "2024-25": 363, "2025-26": 376,
        "2026-27": 384,
    },
    "section_crosswalk": [
        {"key": "new_regime", "title": "Default / New Tax Regime", "act_1961": "Sec 115BAC", "act_2025": "Sec 202", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "salary_std_deduction", "title": "Standard Deduction (Salary / Pension)", "act_1961": "Sec 16(ia)", "act_2025": "Sec 19", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "hp_interest", "title": "Home Loan Interest Deduction", "act_1961": "Sec 24(b)", "act_2025": "Sec 22", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "presumptive_44ad_ada", "title": "Presumptive Taxation (Business & Profession)", "act_1961": "Sec 44AD / 44ADA / 44AE", "act_2025": "Sec 58", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80c", "title": "PPF, EPF, ELSS, LIC, Principal Repayment", "act_1961": "Sec 80C", "act_2025": "Sec 123 (Sch XV)", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80ccd", "title": "NPS Contributions (1, 1B, Employer 2)", "act_1961": "Sec 80CCD", "act_2025": "Sec 124 (Sch XV)", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80d", "title": "Health Insurance & Preventive Check-up", "act_1961": "Sec 80D", "act_2025": "Sec 126", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80dd", "title": "Dependent with Disability", "act_1961": "Sec 80DD", "act_2025": "Sec 127", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80ddb", "title": "Medical Treatment for Specified Diseases", "act_1961": "Sec 80DDB", "act_2025": "Sec 128", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80e", "title": "Interest on Higher Education Loan", "act_1961": "Sec 80E", "act_2025": "Sec 129", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80g", "title": "Donations to Charitable Institutions", "act_1961": "Sec 80G", "act_2025": "Sec 133", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80tta_ttb", "title": "Interest on Deposits (General / Senior)", "act_1961": "Sec 80TTA / 80TTB", "act_2025": "Sec 153", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ded_80u", "title": "Person with Disability (Self)", "act_1961": "Sec 80U", "act_2025": "Sec 154", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "rebate_87a", "title": "Rebate for Resident Individuals", "act_1961": "Sec 87A", "act_2025": "Sec 156", "status": "verified", "source_url": "https://www.incometax.gov.in/"},
        {"key": "vda_115bbh", "title": "Virtual Digital Assets (VDA / Crypto)", "act_1961": "Sec 115BBH", "act_2025": "Sec 194", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "stcg_111a", "title": "STCG — Listed Equity / Equity MF (STT paid)", "act_1961": "Sec 111A", "act_2025": "Sec 196", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ltcg_112", "title": "LTCG — Real Estate / Gold / Unlisted Shares", "act_1961": "Sec 112", "act_2025": "Sec 197", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "ltcg_112a", "title": "LTCG — Listed Equity / Equity MF (STT paid)", "act_1961": "Sec 112A", "act_2025": "Sec 198", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "interest_234a", "title": "Interest — Late Return Filing", "act_1961": "Sec 234A", "act_2025": "Sec 423", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "interest_234b", "title": "Interest — Default in Advance Tax", "act_1961": "Sec 234B", "act_2025": "Sec 424", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "interest_234c", "title": "Interest — Deferment of Advance Tax", "act_1961": "Sec 234C", "act_2025": "Sec 425", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "fee_234f", "title": "Late Fee for Belated Return", "act_1961": "Sec 234F", "act_2025": "Sec 428", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
        {"key": "rounding", "title": "Rounding Off (Income, Tax & Refund)", "act_1961": "Sec 288A / 288B", "act_2025": "Sec 516", "status": "verified", "source_url": "https://www.incometaxindia.gov.in/"},
    ],
    "tax_years": {
        "FY2023-24": {
            "id": "FY2023-24", "label": "FY 2023–24 / AY 2024–25", "short_label": "FY 2023–24",
            "assessment_year": "AY 2024–25", "tax_year": None,
            "legislation": "Income Tax Act, 1961", "legislation_version": "Finance Act, 2023",
            "effective_from": "2023-04-01", "effective_to": "2024-03-31", "verification_date": "2026-12-30",
            "status": "Published", "source_url": "https://www.indiabudget.gov.in/",
            "itr_schema_available": True, "itr_schema_note": "Historical ITR-1/2/3/4 eligibility & computation rules.",
            "default_regime": "new", "cess_rate": "0.04",
            "new_regime": {
                "section": "Sec 115BAC", "slabs": SLABS_2023_24, "standard_deduction": "50000",
                "family_pension_deduction_cap": "15000", "rebate_threshold": "700000", "rebate_max": "25000",
                "rebate_marginal_relief": True, "employer_nps_pct_private": "0.10", "employer_nps_pct_govt": "0.14",
                "surcharge_slabs": SURCHARGE_NEW, "special_income_surcharge_cap": "0.15",
            },
            "old_regime": old_regime_block(),
            "capital_gains": CG_2023_24, "deduction_caps": BASE_CAPS, "presumptive": PRESUMPTIVE,
            "deadlines": deadlines_for(2023, 2024, 2024),
        },
        "FY2024-25": {
            "id": "FY2024-25", "label": "FY 2024–25 / AY 2025–26", "short_label": "FY 2024–25",
            "assessment_year": "AY 2025–26", "tax_year": None,
            "legislation": "Income Tax Act, 1961", "legislation_version": "Finance (No. 2) Act, 2024",
            "effective_from": "2024-04-01", "effective_to": "2025-03-31", "verification_date": "2026-12-30",
            "status": "Published", "source_url": "https://www.indiabudget.gov.in/",
            "itr_schema_available": True, "itr_schema_note": "Includes ₹75,000 standard deduction and post-July 23, 2024 capital gains rates.",
            "default_regime": "new", "cess_rate": "0.04",
            "new_regime": {
                "section": "Sec 115BAC", "slabs": SLABS_2024_25, "standard_deduction": "75000",
                "family_pension_deduction_cap": "25000", "rebate_threshold": "700000", "rebate_max": "25000",
                "rebate_marginal_relief": True, "employer_nps_pct_private": "0.14", "employer_nps_pct_govt": "0.14",
                "surcharge_slabs": SURCHARGE_NEW, "special_income_surcharge_cap": "0.15",
            },
            "old_regime": old_regime_block(),
            "capital_gains": CG_POST_2024, "deduction_caps": BASE_CAPS, "presumptive": PRESUMPTIVE,
            "deadlines": deadlines_for(2024, 2025, 2025, note="verify any CBDT extension"),
        },
        "FY2025-26": {
            "id": "FY2025-26", "label": "FY 2025–26 / AY 2026–27", "short_label": "FY 2025–26",
            "assessment_year": "AY 2026–27", "tax_year": None,
            "legislation": "Income Tax Act, 1961", "legislation_version": "Finance Act, 2025",
            "effective_from": "2025-04-01", "effective_to": "2026-03-31", "verification_date": "2026-12-30",
            "status": "Published", "source_url": "https://www.incometax.gov.in/",
            "itr_schema_available": True, "itr_schema_note": "Restructured 0–4–8–12–16–20–24L slabs and ₹60,000 Sec 87A rebate on normal income up to ₹12L.",
            "default_regime": "new", "cess_rate": "0.04",
            "new_regime": {
                "section": "Sec 115BAC", "slabs": SLABS_2025_26, "standard_deduction": "75000",
                "family_pension_deduction_cap": "25000", "rebate_threshold": "1200000", "rebate_max": "60000",
                "rebate_marginal_relief": True, "employer_nps_pct_private": "0.14", "employer_nps_pct_govt": "0.14",
                "surcharge_slabs": SURCHARGE_NEW, "special_income_surcharge_cap": "0.15",
            },
            "old_regime": old_regime_block(),
            "capital_gains": CG_POST_2024, "deduction_caps": BASE_CAPS, "presumptive": PRESUMPTIVE,
            "deadlines": deadlines_for(2025, 2026, 2026),
        },
        "TY2026-27": {
            "id": "TY2026-27", "label": "TY 2026–27 (Income-tax Act, 2025)", "short_label": "TY 2026–27",
            "assessment_year": None, "tax_year": "TY 2026–27",
            "legislation": "Income Tax Act, 2025", "legislation_version": "Income-tax Act, 2025 (effective 1 April 2026)",
            "effective_from": "2026-04-01", "effective_to": "2027-03-31", "verification_date": "2026-12-30",
            "status": "Published", "source_url": "https://www.incometaxindia.gov.in/",
            "itr_schema_available": False,
            "itr_schema_note": "Exports for TY 2026–27 are labelled as internal preparation worksheets until official CBDT JSON schemas for the Income-tax Act, 2025 are integrated.",
            "default_regime": "new", "cess_rate": "0.04",
            "new_regime": {
                "section": "Sec 202 (IT Act, 2025; eq. Sec 115BAC)", "slabs": SLABS_2025_26, "standard_deduction": "75000",
                "family_pension_deduction_cap": "25000", "rebate_threshold": "1200000", "rebate_max": "60000",
                "rebate_marginal_relief": True, "employer_nps_pct_private": "0.14", "employer_nps_pct_govt": "0.14",
                "surcharge_slabs": SURCHARGE_NEW, "special_income_surcharge_cap": "0.15",
            },
            "old_regime": old_regime_block("Opt-out Old Regime (eq. 1961 Act Slabs)"),
            "capital_gains": CG_POST_2024, "deduction_caps": BASE_CAPS, "presumptive": PRESUMPTIVE,
            "deadlines": deadlines_for(2026, 2027, 2028, revised_month="03-31", note="verify final CBDT notification"),
        },
    },
}

for rel in ["packages/tax-rules/tax_rules/rules_registry.json", "data/official-rules/rules_registry.json"]:
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(REGISTRY, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {p}")