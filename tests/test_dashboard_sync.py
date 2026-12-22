"""Tests for automatic Harness Demo snapshot synchronization into HTML dashboards."""

import json
from pathlib import Path

import pandas as pd
import pytest

from acquisition.services.dashboard_sync import (
    SNAPSHOT_END_MARKER,
    SNAPSHOT_START_MARKER,
    build_dashboard_snapshot,
    sync_dashboard_from_latest,
    update_dashboard_html_snapshot,
)


def _write_test_config(base_dir: Path, pilot_approved: bool = True, full_enabled: bool = False) -> Path:
    cfg_dir = base_dir / "config"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cfg_file = cfg_dir / "project_config.yaml"
    cfg_file.write_text(
        f"""
acquisition:
  default_uf: "MG"
  pilot_approved: {str(pilot_approved).lower()}
  full_extraction_enabled: {str(full_enabled).lower()}
""".strip(),
        encoding="utf-8",
    )
    return cfg_file


def test_build_snapshot_and_update_html(tmp_path: Path) -> None:
    cfg_path = _write_test_config(tmp_path)
    logs_dir = tmp_path / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = tmp_path / "data" / "raw" / "sihsus"
    raw_dir.mkdir(parents=True, exist_ok=True)
    val_dir = tmp_path / "data" / "validated"
    val_dir.mkdir(parents=True, exist_ok=True)

    dbc_path = raw_dir / "RDMG2402.dbc"
    dbc_path.write_bytes(b"synthetic-dbc-bytes")

    val_csv = val_dir / "RDMG2402_validated.csv"
    pd.DataFrame(
        [{"FAIXA_ETARIA": "< 1 year", "GRUPO_CID10": "other_or_unmapped"}] * 6
        + [{"FAIXA_ETARIA": "15 to 17 years", "GRUPO_CID10": "depressive_episodes"}] * 2
        + [{"FAIXA_ETARIA": "10 to 14 years", "GRUPO_CID10": "mental_behavioral_disorders"}] * 2
    ).to_csv(val_csv, index=False)

    rej_csv = val_dir / "RDMG2402_rejected.csv"
    pd.DataFrame(
        [{"REJECTION_REASON": "MUNIC_RES_MISMATCH"}] * 6
        + [{"REJECTION_REASON": "AGE_OUT_OF_RANGE_OR_INVALID"}] * 5
    ).to_csv(rej_csv, index=False)

    event = {
        "execution_id": "exec-test-999",
        "timestamp": "2026-12-10T01:00:00+00:00",
        "source_file": str(dbc_path),
        "competency": "2024-02",
        "extraction_mode": "PILOT_DOWNLOAD",
        "records_read": 21,
        "records_processed": 10,
        "validation_status": "PASSED",
        "output_locations": {"validated": {"csv": str(val_csv)}, "rejected": {"csv": str(rej_csv)}},
    }
    (logs_dir / "execution_history.jsonl").write_text(json.dumps(event) + "\n", encoding="utf-8")

    html_file = tmp_path / "index.html"
    html_file.write_text(
        "<html><body><script>\n"
        f"    {SNAPSHOT_START_MARKER}\n"
        "    const DEFAULT_HARNESS_SNAPSHOT = { execution_id: 'old' };\n"
        f"    {SNAPSHOT_END_MARKER}\n"
        "    const AFTER_MARKER = true;\n"
        "</script></body></html>",
        encoding="utf-8",
    )

    res = sync_dashboard_from_latest(
        config_path=cfg_path,
        logs_dir=logs_dir,
        html_paths=[html_file],
    )
    assert res["updated_files"] == [str(html_file)]
    snap = res["snapshot"]
    assert snap["execution_id"] == "exec-test-999"
    assert snap["competency"] == "2024-02"
    assert snap["records_read"] == 21
    assert snap["after_munic_res"] == 15
    assert snap["records_processed"] == 10
    assert snap["rejected_rows"] == 11
    assert snap["mode3_locked"] is True
    # LGPD/ECA v2.0.0: small cells (1..4) in public snapshot must be masked as '<5'
    age_map = {s["labelEn"]: s["count"] for s in snap["age_strata"]}
    assert age_map["< 1 year"] == 6
    assert age_map["15 to 17 years"] == "<5"
    assert age_map["10 to 14 years"] == "<5"
    assert {g["count"] for g in snap["icd10_groups"]} == {0, "<5", 6}

    updated_html = html_file.read_text(encoding="utf-8")
    assert '"execution_id": "exec-test-999"' in updated_html
    assert "const AFTER_MARKER = true;" in updated_html
    assert updated_html.count(SNAPSHOT_START_MARKER) == 1


def test_sync_raises_when_logs_missing(tmp_path: Path) -> None:
    cfg_path = _write_test_config(tmp_path)
    with pytest.raises(FileNotFoundError):
        build_dashboard_snapshot(config_path=cfg_path, logs_dir=tmp_path / "empty_logs")


def test_update_dashboard_raises_if_snapshot_missing(tmp_path: Path) -> None:
    bad_html = tmp_path / "broken.html"
    bad_html.write_text("<html></html>", encoding="utf-8")
    with pytest.raises(ValueError):
        update_dashboard_html_snapshot({"execution_id": "x"}, html_paths=[bad_html])
