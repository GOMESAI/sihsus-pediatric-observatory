"""Study A protocol runner (0–17 pediatric mental health, Montes Claros/MG, Chapter V & X60–X84)."""

import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from core.contracts import StudyProtocolSpec, enforce_pediatric_envelope
from src.epidemiological_analytics import compute_epidemiological_expansion
from src.privacy_filter import find_interval_leaks, make_cell, suppress_vector

SPEC_STUDY_A = StudyProtocolSpec(
    study_id="study_a_pediatric_mh",
    title_en="Study A · Pediatric Mental Health & Self-Harm Surveillance (0–17y)",
    title_pt="Estudo A · Saúde Mental Infantojuvenil & Vigilância X60–X84 (0–17a)",
    target_scope_label="Montes Claros/MG residents (MUNIC_RES=314330), 0–17 years",
    icd10_inclusion_rules=["F00-F99 (principal & DIAGSEC1..9)"],
    secondary_cause_rules=["X60-X84", "Y10-Y34", "T36-T50"],
    municipality_filter="314330",
    allow_adults=False,
)


def run_study_a(df_input: pd.DataFrame, spec: StudyProtocolSpec, output_dir: Path) -> Dict[str, Any]:
    """Execute Study A deterministically inside isolated data/studies/study_a_pediatric_mh/."""
    pediatric_df, _, env_stats = enforce_pediatric_envelope(df_input)
    munic = str(spec.municipality_filter or "314330").strip()
    cohort_df = pediatric_df.loc[pediatric_df["MUNIC_RES"].astype(str).str.strip() == munic].copy()

    # Reuse authoritative expansion engine (AIH grain, DIAGSEC1..9, X60–X84 bidirectional, DIAS_PERM)
    if "COMPETENCIA" not in cohort_df.columns and "_bronze_competency" in cohort_df.columns:
        cohort_df["COMPETENCIA"] = cohort_df["_bronze_competency"]
    exp = compute_epidemiological_expansion(cohort_df, raw_dir=None)
    rec = exp.get("reconciliation", {})

    age_cells = []
    age_totals = exp.get("chapter_v_by_age", {}).get("age_totals", {})
    age_labels = list(age_totals.keys())
    counts = [int(age_totals[k]) for k in age_labels]
    masked_vals, _ = suppress_vector(counts, known_total=sum(counts)) if counts else ([], False)
    suppressed_cells = [make_cell(v) for v in masked_vals]
    # Extra interval-feasibility guard against tight 1..2 value bounds (width < 3)
    if suppressed_cells:
        tot_known = sum(counts)
        def _has_tight_pin(cells_list: list[Dict[str, Any]]) -> bool:
            vals = [c["display"] if c["suppressed"] else c["count"] for c in cells_list]
            if find_interval_leaks(vals, tot_known):
                return True
            sup_i = [i for i, c in enumerate(cells_list) if c["suppressed"]]
            if not sup_i:
                return False
            known_s = sum(c["count"] for c in cells_list if not c["suppressed"] and c["count"] is not None)
            rem = tot_known - known_s
            for i in sup_i:
                if cells_list[i]["display"] != "<5":
                    continue
                min_o = sum(1 if cells_list[j]["display"] == "<5" else 5 for j in sup_i if j != i)
                max_o = sum(4 if cells_list[j]["display"] == "<5" else rem for j in sup_i if j != i)
                lo_i, hi_i = max(1, rem - max_o), min(4, rem - min_o)
                if hi_i - lo_i < 2:
                    return True
            return False

        while _has_tight_pin(suppressed_cells):
            cands = [(c["count"], idx) for idx, c in enumerate(suppressed_cells) if not c["suppressed"] and (c["count"] or 0) >= 5]
            if not cands:
                break
            _, min_i = min(cands)
            suppressed_cells[min_i] = make_cell(suppressed_cells[min_i]["count"], force_complementary=True)
    for stratum_lbl, cell in zip(age_labels, suppressed_cells):
        age_cells.append(
            {
                "age_stratum": stratum_lbl,
                "chapter_v_aihs": cell["count"],
                "display": cell["display"],
                "suppressed": cell["suppressed"],
            }
        )

    sh_cell = make_cell(int(rec.get("self_harm_x60_x84_aihs", 0)))
    summary = {
        "study_id": spec.study_id,
        "grain_guardrail": "Unique N_AIH hospitalization records (not unique patients); X60–X84 recorded independently without claiming suicide attempt",
        "pediatric_envelope": env_stats,
        "territory_filter": munic,
        "accepted_pediatric_aihs": int(rec.get("total_accepted_aihs", len(cohort_df))),
        "principal_chapter_v_aihs": int(rec.get("principal_chapter_v_aihs", 0)),
        "secondary_chapter_v_aihs": int(rec.get("secondary_chapter_v_aihs", 0)),
        "any_chapter_v_union_aihs": int(rec.get("any_chapter_v_unique_aihs", rec.get("principal_chapter_v_aihs", 0))),
        "self_harm_x60_x84_aihs": sh_cell["display"] if sh_cell["suppressed"] else sh_cell["count"],
        "self_harm_x60_x84_public_cell": sh_cell,
        "principal_cap_v_public_cell": make_cell(int(rec.get("principal_chapter_v_aihs", 0))),
        "chapter_v_age_distribution_public": age_cells,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "study_a_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary
