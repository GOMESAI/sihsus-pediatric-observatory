"""Regression tests enforcing Stage 3 closures (R7/R8, comparative A/B/C, PT/EN sweep, MAAT-TR-S2-08..14)."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_waves() -> dict:
    txt = (ROOT / "assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", txt, re.S)
    assert m is not None
    return json.loads(m.group(1))["niches"]


def _load_snapshot() -> dict:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_HARNESS_SNAPSHOT = (\{.*\});\s*\n", html)
    assert m is not None
    return json.loads(m.group(1))


def test_maat_tr_s2_14_study_a_rate_note_and_bc_2024_branch() -> None:
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "if (isA) {" in ws
    assert "97,905" in ws and "97.905" in ws
    assert "66.39/100k/yr" in ws and "66,39/100 mil/ano" in ws
    assert "730.30/100k" in ws and "730,30/100 mil" in ws
    assert "677.74–785.85" in ws and "677,74–785,85" in ws
    assert "if (spec.periodMode === '2024') {" in ws
    assert "416 T63.2 AIHs; no resident rate division" in ws
    assert "150 B34.2 AIHs; no resident rate division" in ws


def test_secondary_chapter_v_zero_verified_and_card4_consistent() -> None:
    snap = _load_snapshot()
    he = snap["historical_analytics"]["epidemiological_historical"]
    sec_h = he["secondary_chapter_v"]
    assert sec_h["secondary_chapter_v_aih_count"] == 0
    assert sec_h["principal_vs_secondary_comparison"]["principal_chapter_v"] == 715
    assert sec_h["total_accepted_aihs"] == 46134
    assert sec_h["secondary_non_chapter_v_count"] == 4792
    assert sec_h["no_secondary_recorded_count"] == 40627
    assert 715 + 4792 + 40627 + 0 == 46134

    # 2024 annual slice remains safely masked as <5 / suppr. and Card 4 prose matches it
    ae = snap["annual_analytics"]["epidemiological_annual"]
    assert ae["secondary_chapter_v"]["secondary_chapter_v_aih_count"] == "<5"
    assert ae["secondary_chapter_v"]["no_secondary_recorded_count"] == "suppr."

    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "breakdown has zero suppressed neighbors" not in ws
    assert "2015–2025 · DIAGSEC1..9 · 0 verified" in ws
    assert "0 verified across the 2015–2025 full period" in ws


def test_stage2_deferred_p3_closures_08_09_11_12() -> None:
    ns = (ROOT / "assets/js/navigation-schema.js").read_text(encoding="utf-8")
    ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")

    # MAAT-TR-S2-08: Not-Found breadcrumb
    assert "if (routeId === 'not-found')" in ns
    assert "404 · Not Found" in ns and "404 · Não Encontrada" in ns

    # MAAT-TR-S2-09: compact wave compare class
    assert 'class="ws-wave-compare"' in ui
    assert ".ws-wave-compare-pair" in css

    # MAAT-TR-S2-11: indicator-aware readout unit
    assert "Unit: AIH count (not patient)" in ui
    assert "Unit: Rate / 100k resident pop." in ui
    assert "Unit: Median stay days (DIAS_PERM" in ui
    assert "Unit: Nominal SUS billing BRL (VAL_TOT" in ui

    # MAAT-TR-S2-12: 2025-10..12 provisional caveat inside safe monthly notice
    assert "st.year === '2025'" in ui
    assert "2025-10..2025-12 remain provisional" in ui
    assert "2025-10..2025-12 permanecem provisórios" in ui


def test_r7_r8_comparative_abc_chart_and_series_integrity() -> None:
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    assert "function renderComparativeAbcCard(ctx)" in ws
    assert 'id="comparativeAbcCard"' in ws
    assert 'data-ws-comp-mode="absolute"' in ws
    assert 'data-ws-comp-mode="indexed"' in ws
    assert "global.THOTH_WAVES_2015_2025" in ws
    assert "do NOT sum A+B+C" in ws and "NÃO somar A+B+C" in ws
    assert "Baselines differ:" in ws and "Bases diferentes:" in ws
    assert "Equivalent Accessible Comparative Table" in ws
    assert "Tabela Acessível Equivalente Comparativa" in ws
    # Shape + dash differentiation for grayscale/forced-colors (color never alone)
    assert "stroke-dasharray=\"7 4\"" in ws
    assert "stroke-dasharray=\"2.5 3\"" in ws
    assert 'font-size="15.5"' in ws
    assert ".ws-comp-svg" in css
    assert "html[data-theme=\"light\"] .ws-comp-svg .comp-line-a" in css

    # Verify R7 reconciliation & zero 1..4 cells across all 33 annual points
    niches = _load_waves()
    expected = {
        "study_a_pediatric_mh": 715,
        "study_b_scorpionism": 5515,
        "study_c_covid19": 3992,
    }
    for sid, total in expected.items():
        by_y = niches[sid]["by_year"]
        assert len(by_y) == 11
        s = 0
        for y, obj in by_y.items():
            cnt = obj["total"]["count"]
            assert isinstance(cnt, int)
            assert cnt == 0 or cnt >= 5, f"Unsafe annual cell {sid} {y}: {cnt}"
            s += cnt
        assert s == total, f"{sid} sum {s} != {total}"
        assert niches[sid]["full_period"]["total"]["count"] == total


def test_r3_mini_legends_and_pt_en_sweep() -> None:
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    css = (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")
    bj = (ROOT / "docs/BUILD_JOURNAL.md").read_text(encoding="utf-8")
    assert ".r3-mini-legend" in css
    assert ws.count('class="r3-mini-legend"') >= 5
    # Old English-only strings inside PT mode chartMetaBarHtml & geography & age-distribution removed
    assert "unit: 'Unique AIHs'" not in ws
    assert "unit: 'Stay days (DIAS_PERM)'" not in ws
    assert "unit: 'Unique AIHs / Completeness %'" not in ws
    assert "period: '132m Validated'" not in ws
    assert "period: '2015–2025 (11y · 2025-10..12 prov.)'" not in ws
    assert "data-label=\"15–25 Cap.V\"" not in ws
    assert "data-label=\"All 0–17\"" not in ws
    assert "p class=\"kpi-lbl\">Raw MG (2024 12m)</p>" not in ws
    assert "of MOC AIHs" in ws and "das AIHs de MOC" in ws
    # MAAT-TR-S3-01/02: Card 4 & Card 6 use R3 hatched lanes for suppressed <5 values (never 0%/6%/14%)
    assert 'style="width:0%;"' not in ws
    assert 'style="width:6%;"' not in ws
    assert "supFlagged ? 0 :" in ws
    assert "supUiY ? 0 :" in ws
    assert "supDpT ? 0 :" in ws
    # MAAT-TR-S3-09: hide base YYYY=100 while Absolute AIHs mode is active
    assert "isIdx ? ' · base 2015=100' : ''" in ws
    assert "isIdx ? ' · base 2020=100' : ''" in ws
    # MAAT-TR-S3-05: BUILD_JOURNAL end date matches latest Entry 93 (2026-12-29)
    assert "`2026-12-07` to `2026-12-29`" in bj


def test_search_index_counter_parity_formula() -> None:
    si = (ROOT / "assets/js/search-index.js").read_text(encoding="utf-8")
    assert "const total = groups.reduce((acc, g) => acc + g.items.length, 0);" in si
    assert "total: suggested.length" in si


def test_comparative_meta_label_and_wave_integer_ticks() -> None:
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")

    # Live audit fix (final_step_53.png): AIH counts are never mislabeled as population Denominators
    assert "cfg.denominatorLabel ||" in ws
    assert "Total AIHs (never summed):" in ws
    assert "Totais em AIHs (nunca somados):" in ws
    assert "Index bases (=100):" in ws
    assert "Bases do índice (=100):" in ws

    # MAAT-TR-S4-07: localized Card 6 total_aihs, integer wave Y-ticks for aih, formatted cmpText
    assert "n.toLocaleString(loc)" in ws
    assert "const isIntInd = st.indicator === 'aih';" in ui
    assert "const diffFmt = `${diff >= 0 ? '+' : '-'}${Math.abs(diff).toLocaleString(" in ui
    assert "cmpText = `${st.cmpA} (${fmtS(cellA.display, isEn)})" in ui
