"""Versioned Indian tax rules loader and official source registry."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

REGISTRY_PATH = Path(__file__).parent / "rules_registry.json"


@lru_cache(maxsize=1)
def load_registry() -> dict[str, Any]:
    with REGISTRY_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def list_tax_years() -> list[dict[str, Any]]:
    reg = load_registry()
    return [
        {
            "id": y["id"],
            "label": y["label"],
            "short_label": y["short_label"],
            "assessment_year": y["assessment_year"],
            "tax_year": y["tax_year"],
            "legislation": y["legislation"],
            "legislation_version": y["legislation_version"],
            "effective_from": y["effective_from"],
            "effective_to": y["effective_to"],
            "verification_date": y["verification_date"],
            "status": y["status"],
            "source_url": y["source_url"],
            "itr_schema_available": y["itr_schema_available"],
            "itr_schema_note": y["itr_schema_note"],
        }
        for y in reg["tax_years"].values()
    ]


def get_tax_year_rule(tax_year_id: str) -> dict[str, Any]:
    reg = load_registry()
    years = reg["tax_years"]
    if tax_year_id not in years:
        raise ValueError(f"Unsupported tax year '{tax_year_id}'. Available: {list(years.keys())}")
    return years[tax_year_id]


def get_section_ref(key: str, legislation: str) -> str:
    reg = load_registry()
    for row in reg["section_crosswalk"]:
        if row["key"] == key:
            return row["act_2025"] if "2025" in legislation else row["act_1961"]
    return key


def get_cii(fy_key: str) -> int:
    table = load_registry()["cii_table"]
    if fy_key in table:
        return int(table[fy_key])
    return int(table["2026-27"])


def get_crosswalk() -> list[dict[str, Any]]:
    return load_registry()["section_crosswalk"]


def get_official_sources() -> list[dict[str, Any]]:
    return load_registry()["official_sources"]


def get_cii_table() -> dict[str, int]:
    return {k: int(v) for k, v in load_registry()["cii_table"].items()}