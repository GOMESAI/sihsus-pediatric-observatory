"""Parte 2 (Prompt Mestre) — Independent numerical recalculation, scope labels, niche parity & SSOT audit tests."""

import json
import re
from pathlib import Path


def _load_snapshot() -> dict:
    html = Path("index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_HARNESS_SNAPSHOT\s*=\s*(\{.*?\});\s*\n", html, re.S)
    assert m, "DEFAULT_HARNESS_SNAPSHOT not found in index.html"
    return json.loads(m.group(1))


def test_independent_132m_reconciliation_matches_snapshot() -> None:
    """Recalculate all 132 months independently from logs/execution_history.jsonl (closes P2-1 & A5)."""
    snap = _load_snapshot()
    hist = snap["historical_analytics"]
    ann = snap["annual_analytics"]

    hist_log = Path("logs/execution_history.jsonl")
    if hist_log.exists():
        # Read chronological events and pick newest passing run with reconciliation.raw_rows per competency
        passing: dict[str, dict] = {}
        for line in hist_log.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            ev = json.loads(line)
            if str(ev.get("validation_status", "")) not in {"PASSED", "PASSED_WITH_WARNINGS"}:
                continue
            if str(ev.get("uf", "MG")).upper() != "MG":
                continue
            comp = str(ev.get("competency", ""))
            if not comp:
                continue
            has_rec = bool((ev.get("reconciliation") or {}).get("raw_rows"))
            if comp not in passing or has_rec or not bool((passing[comp].get("reconciliation") or {}).get("raw_rows")):
                passing[comp] = ev

        assert len(passing) == 132
        assert passing["2024-01"]["reconciliation"]["raw_rows"] == 122143
        assert passing["2024-01"]["reconciliation"]["after_munic_res_filter"] == 2803

        sum_raw = sum(int(e["reconciliation"]["raw_rows"]) for e in passing.values())
        sum_moc = sum(int(e["reconciliation"]["after_munic_res_filter"]) for e in passing.values())
        sum_acc = sum(int(e["reconciliation"]["final_validated_rows"]) for e in passing.values())
        assert sum_raw == 14430324
        assert sum_moc == 298329
        assert sum_acc == 46134

    # Snapshot cross-surface parity checks
    ms2401 = [r for r in hist["monthly_series"] if r["competency"] == "2024-01"]
    assert len(ms2401) == 1
    assert ms2401[0]["raw_rows"] == 122143
    assert ms2401[0]["after_munic_res"] == 2803
    assert ms2401[0]["accepted_aihs"] == 407

    y24 = [y for y in hist["yearly_series"] if y["year"] == 2024]
    assert len(y24) == 1
    assert y24[0]["raw_rows"] == ann["reconciliation_annual"]["raw_rows"] == 1558079
    assert y24[0]["after_munic_res"] == ann["reconciliation_annual"]["after_munic_res"] == 34454
    assert y24[0]["accepted_aihs"] == ann["reconciliation_annual"]["final_validated"] == 5281

    rec_h = hist["reconciliation_historical"]
    assert rec_h["raw_rows"] == 14430324
    assert rec_h["after_munic_res"] == 298329
    assert rec_h["final_validated"] == 46134
    assert rec_h["rejected_stage_1_geography"] == 14430324 - 298329
    assert rec_h["rejected_stage_2_age"] == 298329 - 46134
    assert rec_h["unique_rejected_records"] == 14430324 - 46134
    assert rec_h["reconciliation_balanced"] is True
    assert sum(y["raw_rows"] for y in hist["yearly_series"]) == 14430324
    assert sum(y["after_munic_res"] for y in hist["yearly_series"]) == 298329
    assert sum(y["accepted_aihs"] for y in hist["yearly_series"]) == 46134


def test_suppressed_pct_and_chapter_v_share_pct_integrity() -> None:
    """Suppressed counts must never keep derivable %, while public-total shares remain populated."""
    snap = _load_snapshot()
    hist = snap["historical_analytics"]
    ep_h = hist["epidemiological_historical"]

    # 1. Suppressed CID-10 blocks must have pctOfChapterV == None
    for blk in ep_h["cid10_semantic"]["blocks_summary"]:
        if blk["public_total"].get("suppressed"):
            assert blk["pctOfChapterV"] is None, f"Derivable pctOfChapterV on suppressed block {blk['block']}"

    # 2. DIAGSEC completeness percentages
    dc = ep_h["secondary_surveillance"]["diagsec_completeness"]
    assert dc["diagsec1_filled"] == 4792
    assert dc["diagsec1_pct"] == 10.4
    assert dc["st_primary_pct"] == 100.0
    assert dc["capv_primary_pct"] is None
    assert dc["diagsec2_to_9_pct"] is None

    # 3. Yearly chapter_v_share_pct stays populated when both totals are public
    by_yr = {y["year"]: y for y in hist["yearly_series"]}
    for yr in range(2015, 2026):
        assert isinstance(by_yr[yr]["chapter_v_share_pct"], (int, float)), f"Missing share pct for {yr}"
    assert by_yr[2024]["chapter_v_share_pct"] == 2.18
    assert by_yr[2025]["chapter_v_share_pct"] == 2.32

    # 4. Historical specialties sum to 715 (100%)
    specs = ep_h["factorial_profile"]["ward_specialty_and_network"]["chapter_v_specialties"]
    assert len(specs) == 5
    assert sum(s["count"] for s in specs) == 715


def test_ui_scope_reconciliation_and_f01_alerts() -> None:
    """Verify UI fixes for A5, A7, B4 (no spread contamination, explicit MOC 314330, >99%, ESPEC, F01)."""
    html = Path("index.html").read_text(encoding="utf-8")
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")

    # A5: no recSingle spread over historical/annual reconciliation
    assert "{ ...recSingle, ...historical.reconciliation_historical }" not in html
    assert "{ ...recSingle, ...annual.reconciliation_annual }" not in html
    assert "const buildScopeRec = (srcRec) =>" in html

    # A7: explicit Montes Claros/MG (314330) scope labels
    assert "Montes Claros/MG (MUNIC_RES 314330) · 2015–2025" in html
    assert "Montes Claros/MG (MUNIC_RES 314330) · ${annual.year}" in html
    assert "Montes Claros/MG (314330) · 2015–2025" in ws

    # B4: retention >99% (never 0%), ESPEC not truncated, F01 alerts, Chart 1 F32-F33 denominator, DIAGSEC note
    assert "${flowD.in_munic_pct || 0}%" not in html
    assert "${flowD.in_munic_pct || 0}%" not in ws
    assert "width:${flowD.in_munic_pct || 0}%" not in ws
    assert "Aggregated (suppr.)" in html and "Agregada (supr.)" in html
    assert "Aggregated (suppr.)" in ws and "Agregada (supr.)" in ws
    assert "(netD.chapter_v_specialties || []).slice(0, 4)" not in html
    assert "F32–F33 AIHs" in ws
    assert "Coding alert (INCONSISTENCIA_PROVAVEL)" in ws
    assert "Coding alert (INCONSISTENCIA_PROVAVEL)" in html
    assert "4,792 unique AIHs with DIAGSEC1" in ws
    assert "4.792 AIHs únicas com DIAGSEC1" in ws


def test_niche_parity_and_rate_scale_separation() -> None:
    """Verify A8 (Executive/Technical & EN/PT niche parity) and B4 (/10k vs /100k scale clarity)."""
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    p1 = Path("docs/SCIENTIFIC_REVALIDATION_P1.md").read_text(encoding="utf-8")

    # A8: identical counts & labels across Executive/Technical and EN/PT (Stage 1 unified component)
    assert "Mode switching alters prose depth only" in ws
    assert "A troca de modo altera só a profundidade textual" in ws
    assert "Niche B · T63.2 · X22" in ws and "Nicho B · T63.2 · X22" in ws
    assert "Niche C · B34.2" in ws and "Nicho C · B34.2" in ws
    assert "416 AIHs" in ws and "150 AIHs" in ws

    # B4: /10k and /100k equivalents & non-comparability warning
    for tok in ("117.46/100k", "436.68/100k", "117,46/100 mil", "436,68/100 mil", "Scale: /100k (ref. /10k MOC)", "Base: /100 mil (ref. /10 mil MOC)", "Base: /100 mil/ano (res. MG)"):
        assert tok in ws, f"Missing scale clarity token in workspace-shell.js: {tok}"
    for tok in ("117,46", "436,68", "Equiv. `/100.000`", "Nota de escala"):
        assert tok in p1, f"Missing scale clarity token in SCIENTIFIC_REVALIDATION_P1.md: {tok}"


def test_part2_cross_surface_ssot_counts() -> None:
    """Verify dynamic SSOT counts across profile, manifest, diary, README, index.html & governance docs."""
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "136 SHA-256" not in ws
    assert "(29 entries)" not in ws
    assert "(29 entradas)" not in ws

    profile = Path("assets/js/project-profile.js").read_text(encoding="utf-8")
    manifest = json.loads(Path("PROJECT_INTEGRITY_MANIFEST.json").read_text(encoding="utf-8"))
    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    diary_entries = len(re.findall(r"^### Entrada \d+", diary, re.M))

    assert f"manifestArtifactCount: {manifest['artifact_count']}" in profile
    assert f"diaryEntryCount: {diary_entries}" in profile
    assert "automatedTestCount: 219" in profile

    readme = Path("README.md").read_text(encoding="utf-8")
    assert "14,430,324" in readme and "298,329" in readme
    assert "102` tests" not in readme and "(`102` tests)" not in readme
    assert "`219` automated `pytest`" in readme

    prov = Path("docs/PROVENANCE_MATRIX_ABC.md").read_text(encoding="utf-8")
    assert "14.430.324" in prov and "298.329" in prov

    hist_rep = Path("docs/historical_2015_2025_report.md").read_text(encoding="utf-8")
    assert "14,430,324" in hist_rep and "298,329" in hist_rep
    assert "1,558,079 | 34,454 | 5,281" in hist_rep
