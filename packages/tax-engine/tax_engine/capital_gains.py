"""Transaction-level Indian capital gains engine using pure Decimal arithmetic."""
from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from tax_rules import get_cii
from .models import CapitalGainTxn

ZERO = Decimal("0")


def _fy_for_date(d: date) -> str:
    start_year = d.year if d.month >= 4 else d.year - 1
    return f"{start_year}-{str(start_year + 1)[-2:]}"


def _months_between(acq: date, disp: date) -> int:
    return (disp.year - acq.year) * 12 + (disp.month - acq.month) - (1 if disp.day < acq.day else 0)


def compute_capital_gains_txns(
    txns: list[CapitalGainTxn],
    cg_rules: dict[str, Any],
    is_resident: bool,
) -> dict[str, Any]:
    stcg_111a = ZERO
    ltcg_112a = ZERO
    ltcg_112 = ZERO
    stcg_normal = ZERO
    vda_gain = ZERO
    stcl_pool = ZERO
    ltcl_pool = ZERO
    alt_indexed_ltcg_tax_diff = ZERO
    details: list[dict[str, Any]] = []
    warnings: list[str] = []

    cutoff_str = cg_rules.get("property_grandfather_cutoff")
    cutoff_date = date.fromisoformat(cutoff_str) if cutoff_str else None
    ltcg_112_rate = Decimal(cg_rules["ltcg_112_other_rate"])

    for t in txns:
        acq = date.fromisoformat(t.acquisition_date)
        disp = date.fromisoformat(t.disposal_date)
        if disp < acq:
            warnings.append(f"Skipped invalid dates on '{t.description}': disposal before acquisition.")
            continue

        months = _months_between(acq, disp)
        net_consideration = max(ZERO, t.sale_consideration - t.transfer_expenses)
        raw_gain = net_consideration - t.acquisition_cost

        if t.asset_type == "vda":
            if raw_gain > ZERO:
                vda_gain += raw_gain
                bucket = "vda_30"
            else:
                warnings.append(f"VDA loss on '{t.description}' cannot be set off or carried forward (Sec 115BBH / 194).")
                bucket = "vda_loss_disallowed"
            details.append({
                "description": t.description, "asset_type": t.asset_type,
                "holding_months": months, "term": "N/A", "bucket": bucket,
                "raw_gain": str(raw_gain), "taxable_gain": str(max(ZERO, raw_gain)),
            })
            continue

        if t.asset_type in ("listed_equity", "equity_mf"):
            is_long_term = months >= 12
        elif t.asset_type == "debt_mf":
            is_long_term = False
        else:
            is_long_term = months >= 24

        if t.asset_type in ("listed_equity", "equity_mf") and t.stt_paid:
            if is_long_term:
                bucket = "ltcg_112a"
                if raw_gain >= ZERO:
                    ltcg_112a += raw_gain
                else:
                    ltcl_pool += abs(raw_gain)
            else:
                bucket = "stcg_111a"
                if raw_gain >= ZERO:
                    stcg_111a += raw_gain
                else:
                    stcl_pool += abs(raw_gain)
        elif is_long_term:
            bucket = "ltcg_112"
            if raw_gain >= ZERO:
                effective_gain = raw_gain
                if (
                    t.asset_type == "real_estate"
                    and is_resident
                    and t.apply_indexation_if_eligible
                    and (cutoff_date is None or acq < cutoff_date)
                ):
                    cii_acq = Decimal(get_cii(_fy_for_date(acq)))
                    cii_disp = Decimal(get_cii(_fy_for_date(disp)))
                    indexed_cost = (t.acquisition_cost * cii_disp / cii_acq).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
                    indexed_gain = max(ZERO, net_consideration - indexed_cost)
                    if cutoff_date is None:
                        effective_gain = indexed_gain
                    else:
                        tax_flat = raw_gain * ltcg_112_rate
                        tax_idx = indexed_gain * Decimal("0.20")
                        if tax_idx < tax_flat:
                            alt_indexed_ltcg_tax_diff += (tax_flat - tax_idx)
                            warnings.append(
                                f"Grandfathered property '{t.description}': 20% with indexation saves ₹{(tax_flat - tax_idx).quantize(Decimal('1'))} vs 12.5% flat."
                            )
                ltcg_112 += effective_gain
            else:
                ltcl_pool += abs(raw_gain)
        else:
            bucket = "stcg_normal"
            if raw_gain >= ZERO:
                stcg_normal += raw_gain
            else:
                stcl_pool += abs(raw_gain)

        details.append({
            "description": t.description, "asset_type": t.asset_type,
            "holding_months": months, "term": "LTCG" if is_long_term else "STCG",
            "bucket": bucket, "raw_gain": str(raw_gain), "taxable_gain": str(max(ZERO, raw_gain)),
        })

    return {
        "stcg_111a": stcg_111a, "ltcg_112a": ltcg_112a, "ltcg_112": ltcg_112,
        "stcg_normal": stcg_normal, "vda_gain": vda_gain,
        "stcl_pool": stcl_pool, "ltcl_pool": ltcl_pool,
        "alt_indexed_ltcg_tax_diff": alt_indexed_ltcg_tax_diff,
        "details": details, "warnings": warnings,
    }