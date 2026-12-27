"""Automated tests for Axis II: Child & Adolescent Privacy Filter (<5 suppression & zero PII leaks)."""

import json
from pathlib import Path

from src.privacy_filter import (
    LEGAL_BASIS_REFERENCES,
    PRIVACY_FILTER_VERSION,
    SMALL_CELL_THRESHOLD,
    _apply_matrix_suppression,
    apply_complementary_suppression_row,
    apply_public_privacy_filter,
    audit_public_artifact_privacy,
    enforce_anti_quasi_id_gate,
    find_interval_leaks,
    make_cell,
    suppress_vector,
)


def test_small_cell_and_complementary_suppression_rules() -> None:
    assert SMALL_CELL_THRESHOLD == 5
    assert make_cell(0)["suppressed"] is False
    assert make_cell(0)["display"] == "0"
    assert make_cell(3)["suppressed"] is True
    assert make_cell(3)["display"] == "<5"
    assert make_cell(3)["count"] is None

    # Amendment C/D/E: 0 beside suppressed cell becomes '<5' (0–4); prefers >=9 companion (20) so [0, 4] holds under M1+M2 while leaving 6 open
    row = apply_complementary_suppression_row([0, 2, 6, 20])
    assert row[0]["suppressed"] is True and row[0]["display"] == "<5"
    assert row[1]["suppressed"] is True
    assert row[1]["suppressionReason"] == "small_cell"
    assert row[1]["display"] == "<5"
    assert row[2]["suppressed"] is False
    assert row[3]["suppressed"] is True
    assert row[3]["suppressionReason"] == "complementary"
    assert row[3]["display"] == "suppr."


def test_apply_public_privacy_filter_strips_all_row_level_and_redacts_small_cells() -> None:
    raw_snapshot = {
        "epidemiological_analytics": {
            "research_explorer_records": [{"recordRef": "EX-" + "001", "nasc" + "Ym": "2024-" + "01", "cn" + "es": "214" + "9999"}],
            "clinical_plausibility": {
                "total_flagged_count": 2,
                "flagged_records": [
                    {"alertId": "A1", "ruleId": "AGE_CLINICAL_ANOMALY", "flag": "AGE_CLINICAL_ANOMALY", "nasc" + "Ym": "2024-" + "01", "cn" + "es": "214" + "9999"}
                ],
            },
            "secondary_chapter_v": {"detail_rows": [{"recordRef": "SC-1"}]},
            "self_harm_x60_x84": {"detail_rows": [{"recordRef": "SH-1"}]},
            "secondary_surveillance": {
                "undetermined_intent_y10_y34": {"detail_rows": [{"recordRef": "UI-1"}]},
                "drug_poisoning_t36_t50": {"detail_rows": [{"recordRef": "DP-1"}]},
            },
            "cid10_semantic": {
                "blocks_summary": [
                    {"block": "F50-F59", "total": 2, "ages": {"0-4": 0, "5-9": 0, "10-14": 2, "15-17": 0}},
                    {"block": "F30-F39", "total": 100, "ages": {"0-4": 1, "5-9": 6, "10-14": 30, "15-17": 63}},
                ],
                "plausibility_by_block": [
                    {"block": "F00-F09", "total": 10, "COMPATIVEL": 2, "ATIPICO": 8, "INCONSISTENCIA_PROVAVEL": 0}
                ],
                "cooccurrence": {"cap_v_with_any_secondary": 1, "cap_v_secondary_pairs": [{"principalBlock": "F10-F19", "secondaryGroup": "V01-Y98", "count": 1}]},
                "f01_audit": {"f01_total_series": 17, "f01_2024_count": 9, "f01_by_year": {"2023": 3, "2024": 9}, "f00_f03_total": 4, "f01_single_cnes_concentration": True},
            },
        }
    }
    pub = apply_public_privacy_filter(raw_snapshot)
    dumped = json.dumps(pub, ensure_ascii=False)

    assert pub["privacy_governance"]["environment"] == "PUBLIC_AGGREGATED"
    assert pub["privacy_governance"]["small_cell_threshold"] == 5
    assert any("15.211/2025" in ref for ref in LEGAL_BASIS_REFERENCES)
    assert ('"nasc' + 'Ym": "2024-' + '01"') not in dumped
    assert ('"cn' + 'es": "214' + '9999"') not in dumped
    assert ('"recordRef": "EX-' + '001"') not in dumped

    sem = pub["epidemiological_analytics"]["cid10_semantic"]
    assert sem["blocks_summary"][0]["total"] is None
    assert sem["blocks_summary"][0]["public_total"]["display"] == "<5"
    assert sem["cooccurrence"]["cap_v_with_any_secondary"] is None
    assert sem["f01_audit"]["f01_by_year"]["2023"] is None
    assert sem["f01_audit"]["f00_f03_total"] is None
    assert sem["f01_audit"]["f01_single_establishment_anonymized"] is True

    # Double application must remain strictly idempotent (never turn suppressed <5 cells back into "0")
    pub2 = apply_public_privacy_filter(pub)
    sem2 = pub2["epidemiological_analytics"]["cid10_semantic"]
    assert sem2["blocks_summary"][0]["public_total"]["display"] == "<5"
    assert sem2["blocks_summary"][0]["public_total"]["suppressed"] is True
    assert pub2["epidemiological_analytics"]["clinical_plausibility"]["rule_summary_public"][0]["display"] == "<5"


def test_public_html_and_markdown_reports_pass_privacy_audit() -> None:
    for rel in (
        "index.html",
        "docs/clinical_plausibility_audit_2024.md",
        "docs/clinical_plausibility_audit_2015_2025.md",
        "docs/CID10_SEMANTIC_AND_F01_REPORT.md",
    ):
        txt = Path(rel).read_text(encoding="utf-8")
        assert audit_public_artifact_privacy(txt) == [], f"Privacy finding in {rel}"


def test_privacy_shield_barrier_blocks_quasi_id_k_lt_5() -> None:
    """PRIVACY_SHIELD_BARRIER fails closed on k < 5 quasi-identifier classes or leaked public patterns."""
    import pandas as pd
    import pytest

    unsafe_df = pd.DataFrame(
        [
            {"competency": "2024-01", "dt_inter": "2024-01-05", "dt_saida": "2024-01-07", "idade_anos": 14.0, "sex_code": "1", "diag_princ": "F329", "cnes_code": "2149999"},
            {"competency": "2024-01", "dt_inter": "2024-01-05", "dt_saida": "2024-01-07", "idade_anos": 14.0, "sex_code": "1", "diag_princ": "F329", "cnes_code": "2149999"},
        ]
    )
    with pytest.raises(PermissionError, match="PRIVACY_SHIELD_BARRIER"):
        enforce_anti_quasi_id_gate({"safe": True}, df_candidate=unsafe_df)

    with pytest.raises(PermissionError, match="PRIVACY_SHIELD_BARRIER"):
        enforce_anti_quasi_id_gate('{"nasc' + 'Ym": "2010-' + '05"}')

    res = enforce_anti_quasi_id_gate({"aggregated_total": 407, "suppressed": "<5"})
    assert res["passed"] is True


def test_v2_complementary_label_and_interval_leak_prevention() -> None:
    """v2.0.0: complementary cells >=5 use 'suppr.'; tight-bound forcing (1+1+5=7) is blocked."""
    assert PRIVACY_FILTER_VERSION == "2.0.0"
    assert make_cell(6, force_complementary=True)["display"] == "suppr."
    assert make_cell(2, force_complementary=True)["display"] == "<5"

    # Tight bound: two <5 cells plus 5 against sum 115 with 34+74 open forces (1, 1)
    assert find_interval_leaks(["<5", "<5", 5, 34, 74], 115) != []
    assert find_interval_leaks(["<5", "<5", "suppr.", 34, 74], 115) != []
    # P1-3: impossible 'suppr.' assignment (5+5=10 > 9) must be flagged as invalid
    assert find_interval_leaks(["suppr.", "suppr."], 9) != []
    masked, tot_sup = suppress_vector([1, 1, 5, 34, 74], known_total=115)
    assert tot_sup is False
    # Prefers >=9 companion (34) so a single complementary cell satisfies full [0, 4] under M1+M2 while leaving 5 open
    assert masked == ["<5", "<5", 5, "suppr.", 74]
    assert find_interval_leaks(masked, 115) == []

    # 2D minimal 2x2 cycle preserves large cells (187, 13, 19, 14, 29, 234)
    rows = [
        {"sg": "dep", "<1": 1, "1-4": 0, "5-9": 0, "10-14": 94, "15-17": 187},
        {"sg": "mood", "<1": 0, "1-4": 0, "5-9": 0, "10-14": 13, "15-17": 19},
        {"sg": "mbd", "<1": 4, "1-4": 14, "5-9": 29, "10-14": 120, "15-17": 234},
    ]
    cols = ["<1", "1-4", "5-9", "10-14", "15-17"]
    masked_rows, sup_r, sup_c = _apply_matrix_suppression(rows, cols)
    assert not any(sup_r) and not any(sup_c)
    assert masked_rows[0]["public_cells"]["<1"]["display"] == "<5"
    assert masked_rows[0]["public_cells"]["10-14"]["display"] == "suppr."
    assert masked_rows[2]["public_cells"]["<1"]["display"] == "<5"
    assert masked_rows[2]["public_cells"]["1-4"]["display"] == "suppr."
    assert masked_rows[2]["public_cells"]["5-9"]["display"] == "suppr."
    assert masked_rows[2]["public_cells"]["10-14"]["display"] == "120"
    assert masked_rows[0]["public_cells"]["15-17"]["count"] == 187
    assert masked_rows[1]["public_cells"]["10-14"]["display"] == "suppr."
    assert masked_rows[2]["public_cells"]["15-17"]["count"] == 234

    # P1-2: suppressed column marginal with zero suppressed cells inside must suppress >=1 cell
    m_p12, _, sc_p12 = _apply_matrix_suppression(
        [{"sg": "dep", "5-9": 0}, {"sg": "mbd", "5-9": 5}],
        ["5-9"],
        col_totals=[None],
        suppressed_col_totals=[True],
    )
    assert sc_p12 == [True]
    assert m_p12[1]["public_cells"]["5-9"]["display"] == "suppr."


def test_v2_monthly_series_and_los_suppression_no_raw_1_4() -> None:
    """v2.0.0: monthly_series strips raw 1..4 ints & clears mean_los_cap_v; drilldown rebuilt from masked matrix."""
    raw = {
        "records_processed": 100,
        "annual_analytics": {
            "epidemiological_annual": {
                "chapter_v_by_age": {
                    "total_chapter_v_primary_aihs": 20,
                    "age_totals": {"< 1 year": 0, "1 to 4 years": 0, "5 to 9 years": 0, "10 to 14 years": 8, "15 to 17 years": 12},
                    "subgroups": [
                        {
                            "subgroupKey": "depressive_episodes",
                            "labelEn": "Depressive",
                            "labelPt": "Depressivos",
                            "total": 18,
                            "pctOfChapterV": 90.0,
                            "ages": [
                                {"ageEn": "< 1 year", "agePt": "<1a", "count": 0, "pctWithinSubgroup": 0.0, "pctWithinChapterV": 0.0},
                                {"ageEn": "1 to 4 years", "agePt": "1-4a", "count": 0, "pctWithinSubgroup": 0.0, "pctWithinChapterV": 0.0},
                                {"ageEn": "5 to 9 years", "agePt": "5-9a", "count": 0, "pctWithinSubgroup": 0.0, "pctWithinChapterV": 0.0},
                                {"ageEn": "10 to 14 years", "agePt": "10-14a", "count": 7, "pctWithinSubgroup": 38.9, "pctWithinChapterV": 35.0},
                                {"ageEn": "15 to 17 years", "agePt": "15-17a", "count": 11, "pctWithinSubgroup": 61.1, "pctWithinChapterV": 55.0},
                            ],
                        },
                        {
                            "subgroupKey": "mood_disorders",
                            "labelEn": "Mood",
                            "labelPt": "Humor",
                            "total": 2,
                            "pctOfChapterV": 10.0,
                            "ages": [
                                {"ageEn": "< 1 year", "agePt": "<1a", "count": 0, "pctWithinSubgroup": 0.0, "pctWithinChapterV": 0.0},
                                {"ageEn": "1 to 4 years", "agePt": "1-4a", "count": 0, "pctWithinSubgroup": 0.0, "pctWithinChapterV": 0.0},
                                {"ageEn": "5 to 9 years", "agePt": "5-9a", "count": 0, "pctWithinSubgroup": 0.0, "pctWithinChapterV": 0.0},
                                {"ageEn": "10 to 14 years", "agePt": "10-14a", "count": 1, "pctWithinSubgroup": 50.0, "pctWithinChapterV": 5.0},
                                {"ageEn": "15 to 17 years", "agePt": "15-17a", "count": 1, "pctWithinSubgroup": 50.0, "pctWithinChapterV": 5.0},
                            ],
                        },
                    ],
                    "drilldown_rows": [
                        {"subgroupKey": "mood_disorders", "ageEn": "10 to 14 years", "aihCount": 1, "pctWithinSubgroup": 50.0}
                    ],
                },
                "length_of_stay": {
                    "cohorts": {"all_accepted_aihs": {"aih_count": 100, "zero_day_los_count": 20}},
                    "by_chapter_v_subgroup": [
                        {"subgroupKey": "depressive_episodes", "aih_count": 18, "valid_los_count": 18, "zero_day_los_count": 2, "total_days": 50, "mean_days": 2.78},
                        {"subgroupKey": "mood_disorders", "aih_count": 2, "valid_los_count": 2, "zero_day_los_count": 0, "total_days": 5, "mean_days": 2.5},
                    ],
                },
            },
            "monthly_series": [
                {"competency": "2024-03", "status": "VALIDATED", "accepted_aihs": 50, "chapter_v_aihs": 2, "depressive_episodes": 1, "mood_disorders": 0, "other_chapter_v": 1, "mean_los_cap_v": 4.5, "chapter_v_share_pct": 4.0},
                {"competency": "2024-04", "status": "VALIDATED", "accepted_aihs": 50, "chapter_v_aihs": 18, "depressive_episodes": 18, "mood_disorders": 0, "other_chapter_v": 0, "mean_los_cap_v": 3.0, "chapter_v_share_pct": 36.0},
            ],
        },
    }
    pub = apply_public_privacy_filter(raw)
    ms = pub["annual_analytics"]["monthly_series"]
    assert ms[0]["chapter_v_aihs"] == "<5"
    assert ms[0]["depressive_episodes"] == "<5"
    assert ms[0]["other_chapter_v"] == "<5"
    assert ms[0]["mean_los_cap_v"] is None
    assert ms[0]["chapter_v_share_pct"] is None
    assert "chapter_v_display" not in ms[0]
    assert ms[1]["chapter_v_aihs"] == "suppr."
    assert ms[1]["mean_los_cap_v"] is None

    cv = pub["annual_analytics"]["epidemiological_annual"]["chapter_v_by_age"]
    assert cv["subgroups"][0]["total"] == "suppr."
    assert cv["subgroups"][1]["total"] == "<5"
    # drilldown_rows rebuilt directly from suppressed matrix (zero raw 1s)
    assert all(r["aihCount"] in ("<5", "suppr.") or (isinstance(r["aihCount"], int) and r["aihCount"] >= 5) for r in cv["drilldown_rows"])
    los_mood = pub["annual_analytics"]["epidemiological_annual"]["length_of_stay"]["by_chapter_v_subgroup"][1]
    assert los_mood["aih_count"] == "<5"
    assert los_mood["mean_days"] is None and los_mood["total_days"] is None
    # Strictly idempotent
    assert apply_public_privacy_filter(pub) == pub

    # P1-1 & P0-1: f01_sex_counts preserves '<5' vs 'suppr.' across double application,
    # and sex_distribution.depressive_f32_f33 mirrors suppressed subgroup total
    raw_f01_sex = {
        "epidemiological_analytics": {
            "chapter_v_by_age": {
                "total_chapter_v_primary_aihs": 14,
                "age_totals": {"< 1 year": 0, "1 to 4 years": 0, "5 to 9 years": 0, "10 to 14 years": 7, "15 to 17 years": 7},
                "subgroups": [
                    {"subgroupKey": "depressive_episodes", "labelEn": "Dep", "labelPt": "Dep", "total": 10, "ages": [{"ageEn": "10 to 14 years", "agePt": "10-14", "count": 5}, {"ageEn": "15 to 17 years", "agePt": "15-17", "count": 5}]},
                    {"subgroupKey": "mental_behavioral_disorders", "labelEn": "Other", "labelPt": "Outro", "total": 4, "ages": [{"ageEn": "10 to 14 years", "agePt": "10-14", "count": 2}, {"ageEn": "15 to 17 years", "agePt": "15-17", "count": 2}]},
                ],
            },
            "factorial_profile": {
                "sex_distribution": {"depressive_f32_f33": {"total": 10, "male": 0, "female": 10, "other": 0, "male_pct": 0.0, "female_pct": 100.0}}
            },
            "cid10_semantic": {
                "f01_audit": {"f01_total_series": 9, "f01_sex_counts": {"male": 2, "female": 7}}
            },
        }
    }
    p1 = apply_public_privacy_filter(raw_f01_sex)
    p2 = apply_public_privacy_filter(p1)
    assert p1 == p2
    assert p2["epidemiological_analytics"]["cid10_semantic"]["f01_audit"]["public_f01_sex_counts"]["male"]["display"] == "<5"
    assert p2["epidemiological_analytics"]["cid10_semantic"]["f01_audit"]["public_f01_sex_counts"]["female"]["display"] == "suppr."
    dep_sex = p2["epidemiological_analytics"]["factorial_profile"]["sex_distribution"]["depressive_f32_f33"]
    assert dep_sex["total"] == "suppr." and dep_sex["female"] == "suppr." and dep_sex["female_pct"] is None


def test_etapa2_allowlist_non_validated_monthly_and_f01_quasi_id_reduction() -> None:
    """Etapa 2: allowlist strips unknown blocks, non-VALIDATED rows are masked, highlights & F01 quasi-IDs hardened."""
    from src.privacy_filter import apply_public_privacy_filter, find_global_snapshot_leaks

    raw = {
        "records_processed": 100,
        "unknown_top_secret_block": {"raw_child_count": 2},
        "annual_analytics": {
            "year": 2099,
            "unknown_annual_block": {"x": 1},
            "epidemiological_annual": {
                "total_accepted_aihs": 100,
                "unknown_ep_block": {"y": 3},
                "chapter_v_by_age": {
                    "total_chapter_v_primary_aihs": 20,
                    "age_totals": {"< 1 year": 0, "1 to 4 years": 0, "5 to 9 years": 0, "10 to 14 years": 0, "15 to 17 years": 20},
                    "subgroups": [{"subgroupKey": "depressive_episodes", "total": 20, "ages": [{"ageEn": "15 to 17 years", "count": 20}]}],
                },
                "cid10_semantic": {
                    "f01_audit": {
                        "f01_total_series": 12,
                        "f01_2024_count": 6,
                        "f01_distinct_cnes_count": 1,
                        "f01_single_cnes_concentration": True,
                        "f01_age_range_years": [14, 17],
                        "f01_los_mean": 4.2,
                        "f01_los_min_max": [1, 9],
                        "f01_zero_val_tot_count": 2,
                        "f01_codes": {"F012": 10, "F019": 2},
                        "f01_sex_counts": {"male": 2, "female": 10},
                    }
                },
            },
            "monthly_series": [
                {
                    "competency": "2099-01",
                    "status": "VALIDATED",
                    "accepted_aihs": 50,
                    "chapter_v_aihs": 18,
                    "depressive_episodes": 18,
                    "mood_disorders": 0,
                    "other_chapter_v": 0,
                },
                {
                    "competency": "2099-02",
                    "status": "PENDING",
                    "accepted_aihs": 50,
                    "chapter_v_aihs": 2,
                    "depressive_episodes": 1,
                    "mood_disorders": 0,
                    "other_chapter_v": 1,
                    "mean_los_cap_v": 3.5,
                    "chapter_v_share_pct": 4.0,
                },
            ],
            "highlights": {
                "overall_chapter_v_ranking": {
                    "categories_3char": [
                        {"code": "F32", "count": 18, "pct_of_chapter_v": 90.0},
                        {"code": "F20", "count": 2, "pct_of_chapter_v": 10.0},
                    ]
                },
                "peak_month_chapter_v": {
                    "competency": "2099-01",
                    "chapter_v_aihs": 18,
                    "depressive_episodes": 16,
                    "mood_disorders": 0,
                    "other_chapter_v": 2,
                },
            },
        },
        "historical_analytics": {
            "monthly_series": [
                {"competency": "2099-01", "status": "VALIDATED", "accepted_aihs": 50, "chapter_v_aihs": 18, "depressive_episodes": 18, "mood_disorders": 0, "other_chapter_v": 0}
            ]
        },
    }

    pub = apply_public_privacy_filter(raw)
    # 1. Unknown keys stripped and recorded (without values)
    assert "unknown_top_secret_block" not in pub
    assert "unknown_annual_block" not in pub["annual_analytics"]
    assert "unknown_ep_block" not in pub["annual_analytics"]["epidemiological_annual"]
    assert pub["privacy_governance"]["allowlist_enforced"] is True
    assert "unknown_top_secret_block" in pub["privacy_governance"]["stripped_unknown_keys"]

    # 2. Non-VALIDATED monthly row masked identically to VALIDATED
    pending_row = pub["annual_analytics"]["monthly_series"][1]
    assert pending_row["chapter_v_aihs"] == "<5"
    assert pending_row["depressive_episodes"] == "<5"
    assert pending_row["other_chapter_v"] == "<5"
    assert pending_row["mean_los_cap_v"] is None
    assert pending_row["chapter_v_share_pct"] is None

    # 3. Highlights ranking & peak_month complementary suppression
    cats = pub["annual_analytics"]["highlights"]["overall_chapter_v_ranking"]["categories_3char"]
    assert cats[0]["count"] == "suppr." and cats[0]["pct_of_chapter_v"] is None
    assert cats[1]["count"] == "<5" and cats[1]["pct_of_chapter_v"] is None
    pm = pub["annual_analytics"]["highlights"]["peak_month_chapter_v"]
    assert pm["depressive_episodes"] == "suppr." and pm["other_chapter_v"] == "<5"

    # 4. F01 quasi-identifier mitigation
    f01 = pub["annual_analytics"]["epidemiological_annual"]["cid10_semantic"]["f01_audit"]
    assert f01["f01_distinct_cnes_count"] is None
    assert f01["f01_age_range_years"] is None
    assert f01["f01_age_band_public"] == "10–17y (aggregated)"
    assert f01["f01_los_min_max"] is None
    assert f01["f01_los_mean"] is None
    assert f01["f01_zero_val_tot_count"] == "<5"
    assert f01["f01_quasi_id_mitigated"] is True
    assert f01["f01_codes"]["F012"] is None and f01["public_f01_codes"]["F012"]["display"] == "suppr."

    # 5. Strictly idempotent
    assert apply_public_privacy_filter(pub) == pub

    # 6. Global solver flags unknown block, uniqueAihCount/median_days residual & cross-surface parity mismatch
    bad_unk = apply_public_privacy_filter(raw)
    bad_unk["rogue_new_block"] = {"a": 1}
    assert any(f["code"] == "UNKNOWN_UNSANITIZED_BLOCK" for f in find_global_snapshot_leaks(bad_unk))

    bad_stat = apply_public_privacy_filter(raw)
    bad_stat["annual_analytics"]["epidemiological_annual"]["secondary_chapter_v"] = {
        "subgroup_distribution": [{"uniqueAihCount": "<5", "pct": 9.9}]
    }
    bad_stat["annual_analytics"]["epidemiological_annual"]["length_of_stay"] = {
        "by_chapter_v_subgroup": [{"aih_count": "<5", "median_days": 2.0}]
    }
    st_leaks = find_global_snapshot_leaks(bad_stat)
    assert any("pct" in f["path"] and f["code"] == "SUPPRESSED_DERIVABLE_STAT" for f in st_leaks)
    assert any("median_days" in f["path"] and f["code"] == "SUPPRESSED_DERIVABLE_STAT" for f in st_leaks)

    bad_par = apply_public_privacy_filter(raw)
    bad_par["historical_analytics"]["monthly_series"][0]["chapter_v_aihs"] = 12
    assert any(f["code"] == "CROSS_SURFACE_PARITY_LEAK" for f in find_global_snapshot_leaks(bad_par))
