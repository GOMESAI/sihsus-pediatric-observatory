"""Adversarial privacy, complementary suppression, SSOT, semantics, and filter regression tests (v5.6.0)."""

import json
import re
from pathlib import Path

META_SKIP = (
    "threshold", "month", "version", "rank", "los", "day", "min", "max",
    "expected", "code", "distinct_cnes", "mismatch", "missing_or",
    "missing_principal", "quarter", "priority", "order", "level", "schema",
    "window", "stride", "pilot_year", "seq", "yearscount", "valid_los",
)


def _load_snapshot(html: str) -> dict:
    m = re.search(
        r"// <HARNESS_SNAPSHOT_START>\s*const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\s*// <HARNESS_SNAPSHOT_END>",
        html,
        re.DOTALL,
    )
    assert m is not None, "DEFAULT_HARNESS_SNAPSHOT missing"
    return json.loads(m.group(1))


def test_adversarial_zero_small_cells_and_complementary_suppression_in_public_snapshot() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    snap = _load_snapshot(html)

    # 1. Zero raw integer 1..4 count fields anywhere in public snapshot
    leaks = []

    def walk(obj, path="$"):
        if isinstance(obj, dict):
            if any(seg in path for seg in ("privacy_governance", "warehouse_summary", "coverage_summary", "source_url")):
                return
            for k, v in obj.items():
                kl = k.lower()
                if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                    if not any(sk in kl for sk in META_SKIP):
                        leaks.append((f"{path}.{k}", v))
                else:
                    walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, it in enumerate(obj):
                walk(it, f"{path}[{i}]")

    walk(snap)
    assert leaks == [], f"Raw 1-4 count(s) leaked in DEFAULT_HARNESS_SNAPSHOT: {leaks[:10]}"

    # 2. Row-level records completely stripped
    for sec in (
        snap.get("epidemiological_analytics"),
        snap.get("annual_analytics", {}).get("epidemiological_annual"),
        snap.get("historical_analytics", {}).get("epidemiological_historical"),
    ):
        assert sec["research_explorer_records"] == []
        assert sec["research_explorer_redacted_for_privacy"] is True
        assert sec["clinical_plausibility"]["flagged_records"] == []
        assert sec["self_harm_x60_x84"]["detail_rows"] == []

    # 3. Adversarial subtraction checks: no single '<5' cell recoverable from total
    ann_at = snap["annual_analytics"]["epidemiological_annual"]["chapter_v_by_age"]["age_totals"]
    assert ann_at["< 1 year"] == "<5"
    assert ann_at["1 to 4 years"] == "<5"
    assert ann_at["5 to 9 years"] == "suppr.", "5-9y and 10-14y must be complementary-suppressed to block residual subtraction of <5 age cells"
    assert ann_at["10 to 14 years"] == "suppr."

    ms_cv = [r["chapter_v_aihs"] for r in snap["annual_analytics"]["monthly_series"]]
    assert ms_cv.count("<5") >= 1 and "suppr." in ms_cv, "2024 monthly Cap. V requires complementary suppression"

    ys_dep = [r["depressive_episodes"] for r in snap["historical_analytics"]["yearly_series"]]
    assert ys_dep.count("<5") >= 1 and "suppr." in ys_dep, "2015-2025 yearly F32-F33 requires complementary suppression"

    # 4. Sandbox JS source must not leak hardcoded raw 3, 1, 1, 3 counts
    assert "[isEn ? '4. Self-Harm X60–X84' : '4. Autolesão X60–X84', 3]" not in html
    assert "[isEn ? '< 1 year' : 'Menores de 1 ano', 1, '<5']" not in html
    assert "[isEn ? '10 to 14 years' : '10 a 14 anos', 34, '34']" not in html
    assert "[isEn ? '5 to 9 years' : '5 a 9 anos', 5, '5']" not in html

    # 5. Zero stale UI versions, stale test counts, or prevalence/incidence mislabeling
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "v4.1.0" not in html
    assert "99 pytest" not in ws
    assert "99 testes" not in ws
    assert "Pre-Git → v5.2.0" not in ws
    assert "Prevalence Highlights" not in html
    assert "Mês de Maior Prevalência" not in html
    assert "Grupo Etário de Maior Incidência" not in html

    # 6. Accent-insensitive search + honest public filter behavior
    si = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    assert "normalize('NFD')" in si
    assert "publicModeAgg ? 'disabled" in html
    assert "activeSubDenom" in html


def test_v570_global_backlit_design_and_dedicated_pages() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ds = Path("assets/css/design-system.css").read_text(encoding="utf-8")
    css = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    html = Path("index.html").read_text(encoding="utf-8")

    # Zero stale 136 manifest count or 102 test claims in active UI
    assert "<p class=\"kpi-num\">136</p>" not in ws
    assert "102 pytest" not in html
    assert "102 testes" not in html
    assert "Prevalência Anual" not in html

    # Zero mid-sentence ALL-CAPS NÃO / NOT in active prose
    assert "do NOT represent unique" not in ws
    assert "NÃO representam pacientes" not in ws
    assert "do NOT replace laboratory" not in ws
    assert "NÃO substituem a incidência" not in ws
    assert "What does this NOT prove?" not in ws
    assert "O que isso NÃO prova?" not in ws
    assert "do NOT modify the official" not in html
    assert "NÃO alteram a publicação" not in html

    # All 5 dedicated technical/audit/docs pages exist
    for key_marker in (
        "if (key === 'data-validation')",
        "if (key === 'qa-testing')",
        "if (key === 'data-integrity')",
        "if (key === 'technical-docs-map')",
    ):
        assert key_marker in ws

    # Backlit global CSS accents exist
    assert ".q-card::before" in ds
    assert ".q-card.glow::after" in ds
    assert ".pub-card.is-indigo" in css
    assert ".ws-page-header::before" in css


def test_part1_public_docs_and_ui_have_no_small_cell_or_individual_code_leaks() -> None:
    """P0 Parte 1: ensure README, public reports, release notes, and UI prose block 1-4 cells & derivations."""
    public_files = [
        "README.md",
        "PROJECT_ORIGIN.md",
        "docs/EPIDEMIOLOGICAL_EXPANSION.md",
        "docs/pilot_extraction_report.md",
        "docs/reports/latest_extraction_report.md",
        "docs/annual_2024_report.md",
        "docs/historical_2015_2025_report.md",
        "docs/clinical_plausibility_audit_2024.md",
        "docs/clinical_plausibility_audit_2015_2025.md",
        "docs/CID10_SEMANTIC_AND_F01_REPORT.md",
        "docs/data_dictionary.md",
        "docs/AI_DISCLOSURE_AND_PROVENANCE.md",
        "docs/BUILD_JOURNAL.md",
        "docs/RELEASE_NOTES_v2.5.0.md",
        "docs/RELEASE_NOTES_v3.1.0.md",
        "docs/RELEASE_NOTES_v4.1.0.md",
        "assets/js/search-index.js",
        "assets/js/workspace-shell.js",
    ]
    forbidden_patterns = [
        r"\b(?:F328|X845|X789|T420|T178|S931|T482|Y190|Y289|Y199|T192|T432|X649|3124127104549)\b",
        r"7\s*\+\s*0\s*\+\s*3\s*=\s*10",
        r"<5`?\s*\(\s*`?[1-4]`?\s*\)",
        r"<5`?\s*\|\s*`?\d+[.,]\d+%",
        r"\b114\b[^\n]{0,30}(?:plaus|clinicamente|clinically)",
        r"\b54\b[^\n]{0,30}(?:plaus|clinicamente|clinically)",
        r"\b281\b[^\n]{0,30}(?:plaus|clinicamente|clinically)",
    ]
    violations = []
    for rel in public_files:
        txt = Path(rel).read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            m = re.search(pat, txt, re.IGNORECASE)
            if m:
                violations.append(f"{rel}: matched {pat!r} -> {m.group(0)!r}")

    # Also scan index.html outside the JSON snapshot
    html = Path("index.html").read_text(encoding="utf-8")
    snap_m = re.search(r"// <HARNESS_SNAPSHOT_START>.*?// <HARNESS_SNAPSHOT_END>", html, re.DOTALL)
    outside = html[:snap_m.start()] + "\n" + html[snap_m.end():] if snap_m else html
    for pat in forbidden_patterns + [r"F32[–-]F33[^\n]{0,12}\b7\b", r"Other\s+Cap\.\s*V[^\n]{0,16}\b3\b", r"Outros\s+Cap\.\s*V[^\n]{0,16}\b3\b"]:
        m = re.search(pat, outside, re.IGNORECASE)
        if m:
            violations.append(f"index.html(outside snapshot): matched {pat!r} -> {m.group(0)!r}")

    # Specific table-cell assertions: no raw 1-4 counts in key masked tables
    ann = Path("docs/annual_2024_report.md").read_text(encoding="utf-8")
    for line in ann.splitlines():
        if line.startswith("| `2024-03`") or line.startswith("| `2024-04`"):
            assert "| <5 |" in line or "| supr. |" in line
            assert "| 4.50 |" not in line and "| 2.40 |" not in line
        if re.match(r"^\| `(?:F23|F60|F84|F05|F06|F41|F39|F09|F91|F22|F29)`", line):
            assert "| <5 | — |" in line

    hist = Path("docs/historical_2015_2025_report.md").read_text(encoding="utf-8")
    for line in hist.splitlines():
        if line.startswith("| `2017`"):
            assert "| <5 | <5 |" in line
        if line.startswith("| `2019`"):
            assert "| supr. | <5 |" in line

    f01 = Path("docs/CID10_SEMANTIC_AND_F01_REPORT.md").read_text(encoding="utf-8")
    assert "`13` AIHs faturaram" not in f01
    assert "`supr.` AIHs faturaram" in f01

    assert violations == [], "Public artifact privacy violations:\n" + "\n".join(violations)


def test_part1_adversarial_zero_derivation_across_all_surfaces() -> None:
    """P0 Parte 1 (A1-A4): mathematical interval-bound audit, cross-surface parity & full-repo doc/test derivation scan."""
    import os
    from src.privacy_filter import apply_public_privacy_filter, find_interval_leaks

    html = Path("index.html").read_text(encoding="utf-8")
    snap = _load_snapshot(html)

    # 1. Privacy filter v2.0.0 metadata & strict idempotency
    assert snap["privacy_governance"]["privacy_filter_version"] == "2.0.0"
    assert snap["privacy_governance"]["complementary_label"] == "suppr."
    assert apply_public_privacy_filter(snap) == snap, "DEFAULT_HARNESS_SNAPSHOT must be a fixed point of v2.0.0 filter"

    # 2. Zero raw 1..4 integer count fields anywhere (including monthly_series, highlights, cid10 levels, reconciliation)
    meta_skip = META_SKIP + ("months_validated", "months_expected", "years")
    raw_leaks = []

    def walk_raw(obj, path="$"):
        if isinstance(obj, dict):
            if any(seg in path for seg in ("privacy_governance", "warehouse_summary", "coverage_summary", "source_url")):
                return
            for k, v in obj.items():
                kl = k.lower()
                if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                    if not any(sk in kl for sk in meta_skip):
                        raw_leaks.append((f"{path}.{k}", v))
                else:
                    walk_raw(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, it in enumerate(obj):
                walk_raw(it, f"{path}[{i}]")

    walk_raw(snap)
    assert raw_leaks == [], f"Raw 1-4 count(s) leaked: {raw_leaks[:15]}"

    # 3. Mathematical interval feasibility check across all vectors/matrices/series
    leaks = []

    def check(label, vals, tot):
        if isinstance(tot, int) and not isinstance(tot, bool):
            lk = find_interval_leaks(vals, tot, threshold=5)
            if lk:
                leaks.append((label, tot, vals, lk))

    check("top.icd10_groups", [g["count"] for g in snap["icd10_groups"]], snap["records_processed"])
    check("top.age_strata", [a["count"] for a in snap["age_strata"]], snap["records_processed"])

    ms24 = snap["annual_analytics"]["monthly_series"]
    check("ms24.capV_col", [r["chapter_v_aihs"] for r in ms24], 115)
    check("ms24.dep_col", [r["depressive_episodes"] for r in ms24], 55)
    for r in ms24:
        assert "chapter_v_display" not in r and "depressive_display" not in r
        check(f"ms24[{r['competency']}].sub", [r["depressive_episodes"], r["mood_disorders"], r["other_chapter_v"]], r["chapter_v_aihs"])
        check(f"ms24[{r['competency']}].age_cv", list((r.get("age_counts_chapter_v") or {}).values()), r["chapter_v_aihs"])
        if r["chapter_v_aihs"] in ("<5", "suppr."):
            assert r.get("mean_los_cap_v") is None

    ys = snap["historical_analytics"]["yearly_series"]
    check("ys.capV_col", [r["chapter_v_aihs"] for r in ys], 715)
    check("ys.dep_col", [r["depressive_episodes"] for r in ys], 282)
    check("ys.mood_col", [r["mood_disorders"] for r in ys], 32)
    check("ys.xh_col", [r["self_harm_x60_x84"] for r in ys], 28)
    for r in ys:
        check(f"ys[{r['year']}].sub", [r["depressive_episodes"], r["mood_disorders"], r["other_chapter_v"]], r["chapter_v_aihs"])

    # Cross-surface parity ms24 <-> ms132 & zero implicit residuals in ms132 (esp. 2025-12)
    ms132 = snap["historical_analytics"]["monthly_series"]
    ms24_map = {r["competency"]: r for r in ms24}
    ys_map = {str(y["year"]): y for y in ys}
    by_yr = {}
    for r in ms132:
        by_yr.setdefault(r["competency"][:4], []).append(r)
        cv_v, dep_v = r.get("chapter_v_aihs"), r.get("depressive_episodes")
        if isinstance(cv_v, int) and isinstance(dep_v, int):
            assert not (0 < cv_v - dep_v < 5), f"Implicit 1-4 residual in ms132 {r['competency']}"
        if r["competency"] in ms24_map:
            for fk in ("chapter_v_aihs", "depressive_episodes", "self_harm_x60_x84"):
                assert r.get(fk) == ms24_map[r["competency"]].get(fk), f"ms132/ms24 mismatch {r['competency']}.{fk}"
    for yr, rows in by_yr.items():
        yt = ys_map.get(yr, {})
        for field in ("chapter_v_aihs", "depressive_episodes", "self_harm_x60_x84"):
            check(f"ms132[{yr}].{field}", [r[field] for r in rows], yt.get(field))

    # Highlights mirror checks
    assert snap["annual_analytics"]["highlights"]["top_subgroup_chapter_v"]["total"] == "suppr."
    pm_h = snap["historical_analytics"]["highlights_historical"]["peak_month_chapter_v"]
    assert pm_h["depressive_episodes"] == "suppr."

    # Epidemiological blocks: chapter_v_by_age, drilldown parity, LOS, cid10_semantic, f01_audit, factorial
    for scope, ep, acc in (
        ("pilot", snap["epidemiological_analytics"], snap["records_processed"]),
        ("annual", snap["annual_analytics"]["epidemiological_annual"], 5281),
        ("hist", snap["historical_analytics"]["epidemiological_historical"], 46134),
    ):
        cv = ep["chapter_v_by_age"]
        tot_cv = cv["total_chapter_v_primary_aihs"]
        sgs = cv["subgroups"]
        at = cv["age_totals"]
        check(f"{scope}.sg_totals", [s["total"] for s in sgs], tot_cv)
        check(f"{scope}.age_totals", list(at.values()), tot_cv)
        for s in sgs:
            check(f"{scope}.sg[{s['subgroupKey']}]", [a["count"] for a in s["ages"]], s["total"])
            for a in s["ages"]:
                if a.get("suppressed"):
                    assert a["display"] == a["count"] and a["publicCount"] is None
                    reason = a["suppressionReason"]
                    assert (reason == "small_cell" and a["display"] == "<5") or (reason == "complementary" and a["display"] == "suppr.")
        for ak in at:
            check(f"{scope}.col[{ak}]", [next(a["count"] for a in s["ages"] if a["ageEn"] == ak) for s in sgs], at[ak])
        # Drill-down 100% parity
        dd_map = {(r["subgroupKey"], r["ageEn"]): (r["aihCount"], r["pctWithinSubgroup"]) for r in cv["drilldown_rows"]}
        for s in sgs:
            for a in s["ages"]:
                key = (s["subgroupKey"], a["ageEn"])
                if a["count"] == 0:
                    assert key not in dd_map
                else:
                    assert dd_map.get(key) == (a["count"], a["pctWithinSubgroup"]), f"{scope} drilldown mismatch {key}"
        # LOS cohorts & subgroups
        co = ep["length_of_stay"]["cohorts"]
        pks = [k for k in ("principal_chapter_v", "secondary_chapter_v", "self_harm_with_chapter_v", "self_harm_without_chapter_v", "remaining_non_chapv_non_x") if k in co]
        check(f"{scope}.los_cohorts", [co[k]["aih_count"] for k in pks], co["all_accepted_aihs"]["aih_count"])
        check(f"{scope}.los_zero_day", [co[k]["zero_day_los_count"] if co[k]["zero_day_los_count"] is not None else "suppr." for k in pks], co["all_accepted_aihs"]["zero_day_los_count"])
        for x in ep["length_of_stay"]["by_chapter_v_subgroup"]:
            if x["aih_count"] in ("<5", "suppr."):
                assert x["mean_days"] is None and x["total_days"] is None
        # F01 & CID-10 levels
        sem = ep.get("cid10_semantic") or {}
        f01 = sem.get("f01_audit") or {}
        if f01:
            for fk in ("f01_by_year", "f01_procedures", "f01_sex_counts", "f01_espec_counts"):
                if isinstance(f01.get(fk), dict):
                    pm = f01.get(f"public_{fk}") or {}
                    vals = [pm[k]["display"] if pm.get(k, {}).get("suppressed") else f01[fk][k] for k in f01[fk]]
                    check(f"{scope}.{fk}", vals, f01.get("f01_total_series"))
        for b in sem.get("blocks_summary") or []:
            if isinstance(b.get("levels"), dict):
                check(f"{scope}.cid10.levels[{b['block']}]", list(b["levels"].values()), b["total"])

    assert leaks == [], f"Interval-bound leaks found: {leaks[:15]}"

    # 4. Dynamic full-repo scan (ALL tracked text files, NOT a fixed list!) for forbidden derivation equations
    forbidden_deriv = (
        r"715\s*[−\-]\s*712",
        r"563\s*\+\s*75\s*\+\s*63\s*\+\s*11",
        r"115\s*[−\-]\s*\(\s*5\s*\+\s*34\s*\+\s*74",
        r"->\s*\(1,\s*1\)",
        r"res[íi]duo\s+`?3`?",
        r"11\s*[→\-]>\s*supr\.",
        r"712\s*/\s*715",
        r"99[.,]58%\s*`?\s*\)?\s*Cap\.\s*V",
        r"02 Preta\s*=\s*11",
        r"self_harm_x60_x84:\s*[1-4]\b",
        r"\[0,1,1,1,0\]",
        r"all_pediatric_deaths:\s*2\b",
        r"99[.,]6%`?\s*(?:local|in-municipality|Cap\.\s*V)",
    )
    doc_violations = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in (".git", "data", "logs", "__pycache__", ".pytest_cache")]
        for fn in files:
            if not fn.endswith((".md", ".py", ".js", ".html")) or fn == "test_adversarial_privacy_audit.py":
                continue
            fp = Path(root) / fn
            txt = fp.read_text(encoding="utf-8", errors="replace")
            for pat in forbidden_deriv:
                mm = re.search(pat, txt, re.IGNORECASE)
                if mm:
                    doc_violations.append(f"{fp}: matched {pat!r} -> {mm.group(0)!r}")
    assert doc_violations == [], "Full-repo derivation leaks:\n" + "\n".join(doc_violations)

    # 5. Juiz Auditor Round-2 regression guards (P0-1, P0-2, P0-3, P1-1, P1-2, P2-2, P2-3)
    assert snap["epidemiological_analytics"]["factorial_profile"]["sex_distribution"]["depressive_f32_f33"]["total"] == "suppr."
    f01_s = snap["annual_analytics"]["epidemiological_annual"]["cid10_semantic"]["f01_audit"]["public_f01_sex_counts"]
    assert f01_s["male"]["display"] == "<5" and f01_s["female"]["display"] == "suppr."

    # Every suppressed age marginal in chapter_v_by_age must have >=1 suppressed cell inside that column (P1-2)
    for scope, ep in (
        ("annual", snap["annual_analytics"]["epidemiological_annual"]),
        ("hist", snap["historical_analytics"]["epidemiological_historical"]),
    ):
        cv = ep["chapter_v_by_age"]
        for ak, at_val in cv["age_totals"].items():
            if at_val in ("<5", "suppr."):
                col_vals = [next(a["count"] for a in s["ages"] if a["ageEn"] == ak) for s in cv["subgroups"]]
                assert any(v in ("<5", "suppr.") for v in col_vals), f"{scope} suppressed col {ak} has no suppressed cell"

    # Cross-surface Markdown <-> JSON parity checks (P0-2)
    ann_md = Path("docs/annual_2024_report.md").read_text(encoding="utf-8")
    for comp in ("2024-01", "2024-07", "2024-08"):
        line = next(l for l in ann_md.splitlines() if l.startswith(f"| `{comp}`"))
        assert "| supr. |" in line, f"docs/annual_2024_report.md missing supr. parity on {comp}"
    assert "Category `F32` (*Episódio depressivo*, `34` AIHs" not in ann_md
    assert "Top-15" in ann_md
    assert "Mode 3 2015–2025 remains **LOCKED**" not in ann_md

    exp_md = Path("docs/EPIDEMIOLOGICAL_EXPANSION.md").read_text(encoding="utf-8")
    assert "'2'=2" not in exp_md

    f01_md = Path("docs/CID10_SEMANTIC_AND_F01_REPORT.md").read_text(encoding="utf-8")
    assert "apenas `<5` AIH apresentou" not in f01_md
    assert "prevalência do Capítulo V" not in f01_md

    # Diary completeness check (P0-3)
    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    for bad in ("F328", "`3` `X60–X84`", "`4 → <5`", "`3 → <5`", "[5–9a: 1 (<5)"):
        assert bad not in diary, f"Diary still contains leaking token: {bad}"

    # R-PRIV-10: README.md, embedded README inside index.html (EN/PT), and CHANGELOG.md parity
    readme = Path("README.md").read_text(encoding="utf-8")
    assert "(*Depressive episode*, `34` AIHs, `45.9%`)" not in readme
    assert "F32`** (*Depressive episode*, `suppr.`" in readme

    html_full = Path("index.html").read_text(encoding="utf-8")
    snap_s = html_full.find("const DEFAULT_HARNESS_SNAPSHOT")
    snap_e = html_full.find("// <HARNESS_SNAPSHOT_END>")
    html_prose = html_full[:snap_s] + html_full[snap_e:]
    assert "<code>34</code> AIHs, <code>45.9%</code>" not in html_prose
    assert "<code>34</code> AIHs, <code>45,9%</code>" not in html_prose

    changelog = Path("CHANGELOG.md").read_text(encoding="utf-8")
    for bad_cl in ("(`3`, `1`, `1`, `3` → `null`)", "`4 → <5`", "`3 → <5`", "5–9y: 1, 10–14y: 3", "block `1+1=2` deduction"):
        assert bad_cl not in changelog, f"CHANGELOG.md still contains leaking token: {bad_cl}"
