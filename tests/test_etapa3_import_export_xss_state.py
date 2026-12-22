"""Etapa 3 adversarial & regression tests: import/export separation, XSS, arithmetic & readonly state."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from src.privacy_filter import find_global_snapshot_leaks


ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")


def _run_node_security(js_expr: str) -> dict | None:
    if not NODE:
        return None
    script = (
        "const fs = require('fs');\n"
        "const vm = require('vm');\n"
        "const code = fs.readFileSync('assets/js/security-sanitize.js', 'utf8');\n"
        "const ctx = { window: {}, console };\n"
        "vm.createContext(ctx);\n"
        "vm.runInContext(code, ctx);\n"
        "const S = ctx.window.WS_SECURITY;\n"
        f"const res = (function() {{ {js_expr} }})();\n"
        "console.log(JSON.stringify(res));\n"
    )
    proc = subprocess.run(
        [NODE, "-e", script],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout.strip())


def test_etapa3_hostile_import_remasks_small_cells_and_rejects_fake_reconciliation() -> None:
    """Hostile synthetic snapshot with fake reconciliation_balanced=true and 1..4 counts is neutralized."""
    out = _run_node_security(
        """
        const hostile = {
          execution_id: 'EXEC-<img src=x onerror=alert(1)>',
          uf: 'MG',
          competency: '2024-01',
          validation_status: 'PASSED',
          records_read: 1000,
          after_munic_res: 900,
          records_processed: 500,
          rejected_rows: 10,
          unknown_secret_block: { leak: 3 },
          reconciliation: {
            raw_rows: 1000,
            rejected_stage_1_geography: 100,
            after_munic_res: 900,
            rejected_stage_2_age: 100,
            after_age_0_17: 800,
            rejected_stage_3_dates: 0,
            after_date_validation: 800,
            rejected_stage_4_quality: 0,
            final_validated: 500,
            unique_rejected_records: 10,
            reconciliation_balanced: true
          },
          epidemiological_analytics: {
            total_accepted_aihs: 500,
            chapter_v_by_age: {
              total_chapter_v_primary_aihs: 20,
              age_counts: { '10-14': 3, '15-17': 17 }
            },
            f01_audit: {
              f01_total_series: 12,
              f01_single_establishment_anonymized: true,
              f01_cnes_list: ['9999999'],
              f01_distinct_cnes_count: 1,
              f01_age_range_years: [14, 17]
            }
          },
          annual_analytics: {
            year: 2024,
            monthly_series: [
              { competency: '2024-01', status: 'PENDING', chapter_v_aihs: 2, depressive_episodes: 1 }
            ]
          }
        };
        const clean = S.sanitizeImportedPublicSnapshot(hostile);
        return {
          hasUnknown: 'unknown_secret_block' in clean,
          balanced: clean.reconciliation.reconciliation_balanced,
          age10_14: clean.epidemiological_analytics.chapter_v_by_age.age_counts['10-14'],
          hasCnesList: 'f01_cnes_list' in clean.epidemiological_analytics.f01_audit,
          cnesCount: clean.epidemiological_analytics.f01_audit.f01_distinct_cnes_count,
          ageBand: clean.epidemiological_analytics.f01_audit.f01_age_band_public,
          pendingMonthCv: clean.annual_analytics.monthly_series[0].chapter_v_aihs,
          escapedExec: S.escapeHtml(clean.execution_id)
        };
        """
    )
    if out is not None:
        assert out["hasUnknown"] is False
        assert out["balanced"] is False
        assert out["age10_14"] == "<5"
        assert out["hasCnesList"] is False
        assert out["cnesCount"] is None
        assert out["ageBand"] == "10–17y (aggregated)"
        assert out["pendingMonthCv"] == "<5"
        assert "<img" not in out["escapedExec"]
    else:
        js = (ROOT / "assets" / "js" / "security-sanitize.js").read_text(encoding="utf-8")
        assert "function sanitizeImportedPublicSnapshot(" in js
        assert "function verifyReconciliationArithmetic(" in js
        assert "delete f01.f01_cnes_list;" in js
        assert "f01.f01_age_band_public = '10–17y (aggregated)';" in js
        assert "function sanitizeNonCountNumeric(" in js
        assert "rec.reconciliation_balanced = (recIn.reconciliation_balanced === false) ? false : arithOk;" in js


def test_etapa3_public_export_excludes_private_notes_and_backup_is_labeled() -> None:
    """Public sanitized export must strip notebooks/logs/fields/checks; private backup must carry notice."""
    out = _run_node_security(
        """
        const state = {
          lang: 'pt',
          notebooks: { w1: 'private note' },
          logs: ['secret log'],
          fields: { f1: { verified: true } },
          checks: { c1: true },
          customTasks: [{ id: '1', text: 'private task' }],
          customDeliverables: [{ id: 'd1', title: 'private del' }],
          harnessImportedSnapshot: { execution_id: 'E1', records_read: 100, records_processed: 90, rejected_rows: 10 }
        };
        const pub = S.buildPublicSanitizedExport(state, { version: '5.7.0' });
        const bkp = S.buildPrivateWorkbenchBackup(state);
        return {
          pubKeys: Object.keys(pub),
          pubKind: pub._authorship.export_kind,
          bkpKind: bkp._export_kind,
          hasNotice: typeof bkp._backup_notice === 'string' && bkp._backup_notice.includes('PRIVATE LOCAL WORKBENCH BACKUP')
        };
        """
    )
    if out is not None:
        for forbidden in ("notebooks", "logs", "fields", "checks", "customTasks", "customDeliverables"):
            assert forbidden not in out["pubKeys"]
        assert out["pubKind"] == "PUBLIC_SANITIZED_AGGREGATES"
        assert out["bkpKind"] == "PRIVATE_LOCAL_WORKBENCH_BACKUP"
        assert out["hasNotice"] is True
    else:
        js = (ROOT / "assets" / "js" / "security-sanitize.js").read_text(encoding="utf-8")
        assert "function buildPublicSanitizedExport(" in js
        assert "export_kind: 'PUBLIC_SANITIZED_AGGREGATES'" in js
        assert "function buildPrivateWorkbenchBackup(" in js
        assert "_export_kind: 'PRIVATE_LOCAL_WORKBENCH_BACKUP'" in js


def test_etapa3_index_html_no_demo_spread_and_readonly_checkboxes() -> None:
    """Verify index.html separates public/private export, avoids demo spread on real import, and disables readonly checkboxes."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "exportBackupBtn" in html
    assert "buildPublicSanitizedExport" in html
    assert "buildPrivateWorkbenchBackup" in html
    assert "sanitizeImportedPublicSnapshot(rawImported)" in html
    assert "${autoEditDis}" in html
    assert "${methodDis}" in html
    assert "${localWorkbenchEdit ? '' : 'readonly disabled'}" in html
    assert "n=${fmtPub(c.valid_los_count ?? 0)}" in html


def test_etapa3_global_solver_flags_unknown_annual_and_historical_keys() -> None:
    """Etapa 2 residual fix: find_global_snapshot_leaks must flag unknown keys in annual_analytics and historical_analytics."""
    snap = {
        "execution_id": "SYNTH-01",
        "annual_analytics": {"year": 2024, "unexpected_annual_block": {"x": 10}},
        "historical_analytics": {"period": "2015-2025", "unexpected_hist_block": {"y": 10}},
    }
    leaks = find_global_snapshot_leaks(snap)
    paths = {item["path"] for item in leaks if item["code"] == "UNKNOWN_UNSANITIZED_BLOCK"}
    assert "$.annual_analytics.unexpected_annual_block" in paths
    assert "$.historical_analytics.unexpected_hist_block" in paths


def test_etapa3_dax_diagsec1_completeness_has_small_cell_guard() -> None:
    """Etapa 2 residual fix: DIAGSEC1 Completeness % must guard <5 numerator and denominator."""
    dax = (ROOT / "bi" / "dax_measures.dax").read_text(encoding="utf-8")
    assert "IF((WithSec1 > 0 && WithSec1 < 5) || (Den > 0 && Den < 5), BLANK(), DIVIDE(WithSec1, Den, 0))" in dax
