"""Automated tests for Git-native Power BI Project (.pbip + <5 DAX) and Readmission Methodological Boundary."""

import json
from pathlib import Path

from src.privacy_filter import audit_public_artifact_privacy


def test_powerbi_pbip_project_structure_and_star_schema_model() -> None:
    pbip = json.loads(Path("bi/sihsus_analytics.pbip").read_text(encoding="utf-8"))
    assert pbip["version"] == "1.0"
    assert pbip["artifacts"][0]["report"]["path"] == "sihsus_analytics.Report"

    pbism = json.loads(Path("bi/sihsus_analytics.SemanticModel/definition.pbism").read_text(encoding="utf-8"))
    assert pbism["version"] == "1.0"

    pbir = json.loads(Path("bi/sihsus_analytics.Report/definition.pbir").read_text(encoding="utf-8"))
    assert pbir["datasetReference"]["byPath"]["path"] == "../sihsus_analytics.SemanticModel"

    report_txt = Path("bi/sihsus_analytics.Report/report.json").read_text(encoding="utf-8")
    report = json.loads(report_txt)
    assert len(report["sections"]) == 4
    total_visuals = 0
    for sec in report["sections"]:
        vlist = sec.get("visualContainers", [])
        assert len(vlist) >= 5, f"Missing starter visualContainers in {sec.get('name')}"
        for vc in vlist:
            parsed_cfg = json.loads(vc["config"])
            assert "singleVisual" in parsed_cfg
            total_visuals += 1
    assert total_visuals == 20
    assert "C:\\Users\\" not in report_txt and "c:\\Users\\" not in report_txt

    bim_txt = Path("bi/sihsus_analytics.SemanticModel/model.bim").read_text(encoding="utf-8")
    assert "C:\\Users\\" not in bim_txt and "c:\\Users\\" not in bim_txt
    bim = json.loads(bim_txt)
    table_names = {t["name"] for t in bim["model"]["tables"]}
    expected_tables = {
        "dim_calendar",
        "dim_age_stratum",
        "dim_icd10_group",
        "dim_aih_type",
        "dim_clinical_plausibility",
        "fact_aih_admissions",
        "fact_secondary_diagnoses",
        "_Measures",
    }
    assert expected_tables.issubset(table_names)
    for tbl in bim["model"]["tables"]:
        parts = tbl.get("partitions", [])
        assert len(parts) >= 1, f"Missing Power Query M partition on table {tbl['name']}"
        assert parts[0]["source"]["type"] == "m"
    assert len(bim["model"]["relationships"]) == 6

    measures_tbl = next(t for t in bim["model"]["tables"] if t["name"] == "_Measures")
    assert len(measures_tbl["measures"]) == 30
    measure_map = {m["name"]: m for m in measures_tbl["measures"]}
    measure_names = set(measure_map.keys())
    for pub_name in (
        "Chapter V AIHs (Public <5 Safe)",
        "Self-Harm X60-X84 (Public <5 Safe)",
        "Undetermined Intent Y10-Y34 (Public <5 Safe)",
        "Drug Poisoning T36-T50 (Public <5 Safe)",
        "Chapter V Plausible (Public <5 Safe)",
        "Depressive F32-F33 (Public <5 Safe)",
        "Secondary Cap V (Public <5 Safe)",
        "F01 Vascular Dementia (Public <5 Safe)",
        "Individual Readmission Rate (Methodological Status)",
    ):
        assert pub_name in measure_names
    for raw_name in (
        "Chapter V Primary AIHs",
        "Chapter V Plausible AIHs",
        "Depressive F32-F33 AIHs",
        "Secondary Cap V AIHs",
        "Self-Harm X60-X84 AIHs (Separate)",
        "Undetermined Intent Y10-Y34 AIHs",
        "Drug Poisoning T36-T50 AIHs",
        "F01 Vascular Dementia Flagged AIHs",
    ):
        assert measure_map[raw_name].get("isHidden") is True, f"Raw helper measure must be hidden: {raw_name}"


def test_dax_library_includes_privacy_suppression_and_f01() -> None:
    dax = Path("bi/dax_measures.dax").read_text(encoding="utf-8")
    for token in (
        "Chapter V AIHs (Public <5 Safe)",
        "Self-Harm X60-X84 (Public <5 Safe)",
        "Undetermined Intent Y10-Y34 (Public <5 Safe)",
        "Drug Poisoning T36-T50 (Public <5 Safe)",
        "Chapter V Plausible (Public <5 Safe)",
        "Depressive F32-F33 (Public <5 Safe)",
        "Secondary Cap V (Public <5 Safe)",
        "F01 Vascular Dementia (Public <5 Safe)",
        "F01 Vascular Dementia Flagged AIHs",
        "Individual Readmission Rate (Methodological Status)",
        "AIH != Patient",
    ):
        assert token in dax


def test_readmission_boundary_doc_and_sql_template_are_privacy_clean() -> None:
    doc_path = Path("docs/READMISSION_METHODOLOGICAL_BOUNDARY.md")
    sql_path = Path("sql/future_readmission_linkage_spec.sql")
    assert doc_path.exists()
    assert sql_path.exists()

    doc_txt = doc_path.read_text(encoding="utf-8")
    sql_txt = sql_path.read_text(encoding="utf-8")

    assert "AIH != Patient" in doc_txt
    assert "CEP/CONEP" in doc_txt
    assert "46,134" in doc_txt
    assert "LAG(dt_saida) OVER" in sql_txt
    assert "TEMPLATE SPECIFICATION ONLY" in sql_txt
    assert audit_public_artifact_privacy(doc_txt) == []
    assert audit_public_artifact_privacy(sql_txt) == []
    assert "C:\\Users\\" not in doc_txt and "c:\\Users\\" not in doc_txt
    assert "C:\\Users\\" not in sql_txt and "c:\\Users\\" not in sql_txt
