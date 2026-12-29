"""Regression tests enforcing Permanent Rules R6, R9, and R10 (Triad Reform Stage 2).

Every test here was designed to fail on pre-fix commit 87879f5 / c47cd54:
- R6: scale='full' collapsed to 1 stub point; Niche C mislabeled '2015–2025'; C safe months (2021/2022) & A (2025) blocked globally.
- R9: index.html static PASS_VALID banner claimed "All 9 stages pass" during RUNNING 3/9 & privacy_filter_applied: false.
- R10: Invalid #hash silently redirected to 'cover' instead of rendering an explicit accessible Not-Found view.
"""

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def _load_waves() -> dict:
    txt = (ROOT / "assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", txt, re.S)
    assert m is not None
    return json.loads(m.group(1))["niches"]


def test_r6_full_mode_displays_complete_active_series_not_collapsed_stub() -> None:
    ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    # Collapsed 1-point stub must be gone
    assert "return [pointFromSlice('2015–2025', niche.full_period, st, isEn)];" not in ui
    assert "label: '2015–2025'" not in ui
    # Full mode maps fullYears (11 active for A/B, 6 active for C excluding structural pre-pandemic 0s)
    assert "const fullYears = isStudyC ? years.filter(y => !niche.by_year[y].structural_zero_pre_pandemic) : years;" in ui
    assert "return fullYears.map(y => {" in ui
    # Play Wave disabled when viewing static full-period overview
    assert "(reducedMotion || st.scale === 'full')" in ui
    # Pluralization fixed (1 period / N periods, 1 período / N períodos)
    assert "points.length === 1 ? 'period' : 'periods'" in ui
    assert "points.length === 1 ? 'período' : 'períodos'" in ui
    # Verify actual data counts: A=11, B=11, C=6 active years
    niches = _load_waves()
    assert len(niches["study_a_pediatric_mh"]["by_year"]) == 11
    assert len(niches["study_b_scorpionism"]["by_year"]) == 11
    c_active = [y for y, v in niches["study_c_covid19"]["by_year"].items() if not v.get("structural_zero_pre_pandemic")]
    assert len(c_active) == 6
    assert c_active == ["2020", "2021", "2022", "2023", "2024", "2025"]


def test_r6_safe_monthly_years_unlocked_without_weakening_suppression() -> None:
    ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert "function monthSafetyForYear(niche, yr)" in ui
    assert "function safeMonthlyYears(niche)" in ui
    assert "data-wave-safe-year=" in ui
    assert "isSafeYearMonthRangeFiltered" in ui

    niches = _load_waves()
    for sid, expected_safe in (
        ("study_a_pediatric_mh", ["2025"]),
        ("study_b_scorpionism", [str(y) for y in range(2015, 2026)]),
        ("study_c_covid19", ["2021", "2022"]),
    ):
        actual_safe = sorted({
            m["competency"][:4]
            for m in niches[sid]["monthly"]
            if not m.get("pre_pandemic")
            and all(
                not x.get("suppressed") and not x.get("pre_pandemic")
                for x in niches[sid]["monthly"]
                if x["competency"][:4] == m["competency"][:4]
            )
        })
        assert actual_safe == expected_safe, f"{sid} safe monthly years mismatch: {actual_safe} != {expected_safe}"
        # Every unlocked safe month must carry integer >= 5 (zero suppressed, zero 1..4)
        for yr in actual_safe:
            ms = [m for m in niches[sid]["monthly"] if m["competency"].startswith(yr + "-")]
            assert len(ms) == 12
            for m in ms:
                assert m["suppressed"] is False
                assert isinstance(m["count"], int) and (m["count"] == 0 or m["count"] >= 5)


def test_r6_p3_rate_omitted_and_pt_numerator_label_cleaned() -> None:
    ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    assert "const allRateOmitted = points.length > 0 && points.every(p => p.rateOmitted);" in ui
    assert "No annual resident rate published (occurrence basis ≠ resident denominator)" in ui
    assert "!(points.length > 0 && points.every(p => p.rateOmitted))" in ui
    assert "isEn ? 'All' : 'Todos'" in ui


def test_r9_synthetic_manifest_banner_derived_from_runtime_state() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    # Old hardcoded unconditional sc.noteEn / sc.statusBadge banner render must be replaced
    assert 'id="opBannerStatus"' in html
    assert 'id="opBannerBadge"' in html
    assert "const opBannerIsFinal = activeCutoff >= maxOpStep;" in html
    assert "const opBannerFailed = sc.failAt >= 0 && activeCutoff > sc.failAt;" in html
    assert "privacy filter NOT yet applied" in html
    assert "filtro de privacidade AINDA não aplicado" in html
    assert 'escapeHtml(opBannerNote)' in html
    assert '<span class="muted" style="color:var(--text);">${escapeHtml(isEn ? sc.noteEn : sc.notePt)}</span>' not in html
    assert '<span class="badge ${sc.statusBadge} mono">${escapeHtml(manifestObj.validation_status)}</span>' not in html


def test_r10_invalid_hash_renders_explicit_escaped_not_found_view() -> None:
    nav = (ROOT / "assets/js/navigation-schema.js").read_text(encoding="utf-8")
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "function parseRawHashRoute()" in nav
    assert "parseRawHashRoute," in nav
    assert "function renderNotFoundSection(ctx, rawHash)" in ws
    assert 'id="wsNotFoundPage" role="alert"' in ws
    assert "esc(String(rawHash || '').slice(0, 120))" in ws
    assert "if (parsed.raw && !parsed.valid)" in ws
    assert "navigateTo('not-found', { skipHashUpdate: true });" in ws
    # Must preserve root URL landing cleanly on cover
    assert "const startRoute = parsed.route || 'cover';" in ws


def test_r3_menu_especial_no_fake_10pct_bar_and_no_2024_typo() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    ws = (ROOT / "assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ui = (ROOT / "assets/js/thoth-wave-ui.js").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_pt = (ROOT / "README.pt-BR.md").read_text(encoding="utf-8")
    bj = (ROOT / "docs/BUILD_JOURNAL.md").read_text(encoding="utf-8")
    diary = (ROOT / "docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")

    # R3: Zero fake 0/6/8/10/12/14/15/16% magnitude bars anywhere in HTML or JS (tightened post MAAT-TR-S3-01/02)
    fake_bar_pats = (
        re.compile(r"(?:sup|Sup|suppr|Suppr)\w*\s*\?\s*(?:6|8|10|12|14|15|16)\s*:"),
        re.compile(r"\)\s*\?\s*(?:6|8|10|12|14|15|16)\s*:"),
        re.compile(r"hbar-fill[^>]*width\s*:\s*(?:0|6|8|10|12|14|15|16)%"),
    )
    for pat in fake_bar_pats:
        assert not pat.findall(html), f"Fake bars in index.html ({pat.pattern}): {pat.findall(html)}"
        assert not pat.findall(ws), f"Fake bars in workspace-shell.js ({pat.pattern}): {pat.findall(ws)}"
        assert not pat.findall(ui), f"Fake bars in thoth-wave-ui.js ({pat.pattern}): {pat.findall(ui)}"
    assert "r3-suppressed-col" in (ROOT / "assets/css/workspace.css").read_text(encoding="utf-8")

    # MAAT-TR-S2-04 (NOT REPRODUCED on disk): core/bronze.py emits RD{uf}_{start}_{end}_pediatric_bronze.parquet
    bronze_src = (ROOT / "core/bronze.py").read_text(encoding="utf-8")
    assert 'stem = f"RD{target_uf}_{start_year}_{end_year}_pediatric_bronze"' in bronze_src
    assert "RDMG_2024_2024_pediatric_bronze.parquet" in html
    assert "RDMG_2024_2024_pediatric_bronze.parquet" in ws

    # MAAT-TR-S2-02, 03, 06: CSV per-point basis, pre_pandemic month-range gate, overlapping quarters, padR=24
    assert "const padR = 24;" in ui
    assert "p.rateOmitted ? 'omitted_occurrence_series' : 'occurrence_in_MG'" in ui
    assert "curMonthMode === 'pre_pandemic') && (st.monthFrom !== '01' || st.monthTo !== '12')" in ui
    assert "Overlapping quarters:" in ui
    assert "Trimestres sobrepostos:" in ui
    assert "Sex & Residence→Occurrence Flow (${fYrLbl})" in ui

    # MAAT-TR-S2-05: SSOT parity across README*, BUILD_JOURNAL, and diary header
    assert "`249` SHA-256 artifacts" in readme
    assert "are reviewed and approved by the author" in readme
    assert "[Diary Entries `1–93`](./docs/AUTHOR_DEVELOPMENT_DIARY.md)" in readme
    assert "Entries `1–93` approved by author" in readme
    assert "`249` artefatos SHA-256" in readme_pt
    assert "[Entradas `1–93`](./docs/AUTHOR_DEVELOPMENT_DIARY.md) do diário foram revisadas e aprovadas" in readme_pt
    assert "`227` automated checks" in bj
    assert "`94` entradas" in bj
    assert "Entradas `1–94`" in diary
    assert "Entradas `82–93` revisadas e aprovadas" in diary
