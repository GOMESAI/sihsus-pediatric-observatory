"""Adversarial privacy, complementary suppression, SSOT, semantics, and filter regression tests (v5.6.0)."""

import json
import re
from pathlib import Path

# Exact-match non-AIH structural/schema keys (never substring matching, so 'order' never silences 'mood_disorders').
EXACT_META_SKIP = frozenset({
    "chapter_v_distinct_cnes",
    "dim_aih_type",
    "dim_clinical_plausibility",
    "dim_age_stratum",
    "dim_icd10_group",
    "dim_calendar",
    "min_days",
    "max_days",
    "median_days",
    "mean_days",
    "std_days",
    "month",
    "year",
    "quarter",
    "yearscount",
    "small_cell_threshold",
    "months_validated",
    "months_expected",
    "total_years",
    "years_covered",
    "validated_years",
    "exported_file_count",
    "queries_verified",
})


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
            if any(seg in path for seg in ("privacy_governance", "coverage_summary", "source_url")):
                return
            for k, v in obj.items():
                kl = k.lower()
                if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                    if kl not in EXACT_META_SKIP:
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

    # 4. Sandbox JS source must not leak hardcoded raw 1..4 counts beside X60-X84 or '<5' labels
    html_outside = re.sub(
        r"// <HARNESS_SNAPSHOT_START>.*?// <HARNESS_SNAPSHOT_END>",
        "",
        html,
        flags=re.DOTALL,
    )
    assert re.search(r"Self-Harm\s+X60[–-]X84['\"]\s*,\s*[1-4]\s*\]", html_outside) is None
    assert re.search(r"Autoles[ãa]o\s+X60[–-]X84['\"]\s*,\s*[1-4]\s*\]", html_outside) is None
    assert re.search(r",\s*[1-4]\s*,\s*'<5'\]", html_outside) is None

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
    """P0 Parte 1: generic non-oracle scan ensuring public docs and UI prose block 1-4 disclosures & IDs."""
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
        r"\b31(?:1[5-9]|2[0-5])\d{9}\b",
        r"<5`?\s*\(\s*`?[1-4]`?\s*\)",
        r"\|\s*`?<5`?\s*\|\s*`?\d+[.,]\d+%`?",
        r"self_harm_x60_x84(?:_aihs)?\s*:\s*[1-4]\b",
        r"all_pediatric_deaths\s*:\s*[1-4]\b",
    ]
    violations = []
    for rel in public_files:
        txt = Path(rel).read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            m = re.search(pat, txt, re.IGNORECASE)
            if m:
                violations.append(f"{rel}: matched generic pattern {pat!r}")

    # Also scan index.html outside the JSON snapshot
    html = Path("index.html").read_text(encoding="utf-8")
    snap_m = re.search(r"// <HARNESS_SNAPSHOT_START>.*?// <HARNESS_SNAPSHOT_END>", html, re.DOTALL)
    outside = html[:snap_m.start()] + "\n" + html[snap_m.end():] if snap_m else html
    for pat in forbidden_patterns:
        m = re.search(pat, outside, re.IGNORECASE)
        if m:
            violations.append(f"index.html(outside snapshot): matched generic pattern {pat!r}")

    # Structural table-cell assertions: rows displaying '<5' must not expose derivable percentages beside it
    ann = Path("docs/annual_2024_report.md").read_text(encoding="utf-8")
    for line in ann.splitlines():
        if line.startswith("| `2024-03`") or line.startswith("| `2024-04`"):
            assert "| <5 |" in line or "| supr. |" in line
        if re.match(r"^\| `[A-Z]\d{2}`", line) and "| <5 |" in line:
            assert "| <5 | — |" in line

    hist = Path("docs/historical_2015_2025_report.md").read_text(encoding="utf-8")
    for line in hist.splitlines():
        if line.startswith("| `2017`"):
            assert "| <5 | <5 |" in line
        if line.startswith("| `2019`"):
            assert "| supr. | <5 |" in line

    f01 = Path("docs/CID10_SEMANTIC_AND_F01_REPORT.md").read_text(encoding="utf-8")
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
    raw_leaks = []

    def walk_raw(obj, path="$"):
        if isinstance(obj, dict):
            if any(seg in path for seg in ("privacy_governance", "coverage_summary", "source_url")):
                return
            for k, v in obj.items():
                kl = k.lower()
                if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                    if kl not in EXACT_META_SKIP:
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

    # 3b. Global non-oracle structural & cross-surface leak checker
    from src.privacy_filter import find_global_snapshot_leaks
    global_leaks = find_global_snapshot_leaks(snap)
    assert global_leaks == [], f"Global snapshot leaks found: {global_leaks[:10]}"

    # 4. Generic full-repo scan (ZERO self-exclusion!) for structural privacy leak classes
    generic_repo_patterns = (
        (r"<5`?\s*\(\s*`?[1-4]`?\s*\)", "exact small-cell integer beside <5"),
        (r"self_harm_x60_x84(?:_aihs)?\s*:\s*[1-4]\b", "unmasked X60-X84 small cell"),
        (r"all_pediatric_deaths\s*:\s*[1-4]\b", "unmasked pediatric death small cell"),
        (r"\|\s*`?<5`?\s*\|\s*`?\d+[.,]\d+%`?", "derivable percentage beside <5 in table"),
        (r"\b31(?:1[5-9]|2[0-5])\d{9}\b", "13-digit N_AIH identifier pattern"),
    )
    src_rate_pat = re.compile(r"compute_poisson_rate_ci95\(\s*[1-4]\s*,")
    doc_violations = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in (".git", "data", "logs", "__pycache__", ".pytest_cache", ".venv", "venv", "node_modules")]
        for fn in files:
            if not fn.endswith((".md", ".py", ".js", ".html", ".dax", ".bim", ".json", ".sql", ".yml", ".yaml")):
                continue
            if fn == "PROJECT_INTEGRITY_MANIFEST.json":
                continue
            fp = Path(root) / fn
            rel = fp.as_posix()
            txt = fp.read_text(encoding="utf-8", errors="replace")
            for pat, desc in generic_repo_patterns:
                if re.search(pat, txt, re.IGNORECASE):
                    doc_violations.append(f"{rel}: matched {desc}")
            if rel.startswith("src/") and fn.endswith(".py") and src_rate_pat.search(txt):
                doc_violations.append(f"{rel}: raw <5 literal passed to compute_poisson_rate_ci95")
    assert doc_violations == [], "Full-repo generic privacy violations:\n" + "\n".join(doc_violations)

    # 5. Structural cross-surface regression guards (non-oracle)
    assert snap["epidemiological_analytics"]["factorial_profile"]["sex_distribution"]["depressive_f32_f33"]["total"] == "suppr."
    f01_s = snap["annual_analytics"]["epidemiological_annual"]["cid10_semantic"]["f01_audit"]["public_f01_sex_counts"]
    assert f01_s["male"]["display"] == "<5" and f01_s["female"]["display"] == "suppr."

    # Every suppressed age marginal in chapter_v_by_age must have >=1 suppressed cell inside that column
    for scope, ep in (
        ("annual", snap["annual_analytics"]["epidemiological_annual"]),
        ("hist", snap["historical_analytics"]["epidemiological_historical"]),
    ):
        cv = ep["chapter_v_by_age"]
        for ak, at_val in cv["age_totals"].items():
            if at_val in ("<5", "suppr."):
                col_vals = [next(a["count"] for a in s["ages"] if a["ageEn"] == ak) for s in cv["subgroups"]]
                assert any(v in ("<5", "suppr.") for v in col_vals), f"{scope} suppressed col {ak} has no suppressed cell"

    # Positive non-oracle Markdown <-> JSON parity checks
    ann_md = Path("docs/annual_2024_report.md").read_text(encoding="utf-8")
    for comp in ("2024-01", "2024-07", "2024-08"):
        line = next(l for l in ann_md.splitlines() if l.startswith(f"| `{comp}`"))
        assert "| supr. |" in line, f"docs/annual_2024_report.md missing supr. parity on {comp}"
    assert "Top-15" in ann_md
    assert "Mode 3 2015–2025 remains **LOCKED**" not in ann_md

    f01_md = Path("docs/CID10_SEMANTIC_AND_F01_REPORT.md").read_text(encoding="utf-8")
    assert "prevalência do Capítulo V" not in f01_md

    readme = Path("README.md").read_text(encoding="utf-8")
    assert "F32`** (*Depressive episode*, `suppr.`" in readme


def test_thermometer_planted_synthetic_leaks_must_fail_gate_and_solver(tmp_path: Path) -> None:
    """Thermometer test: plant 100% synthetic violations and prove BOTH solver and gate fail closed."""
    from scripts.verify_release_gates import check_small_cell_and_derivation
    from src.privacy_filter import find_global_snapshot_leaks

    def _base_synthetic_snap() -> dict:
        return {
            "records_processed": 500,
            "icd10_groups": [{"labelEn": "Group A", "count": 400}, {"labelEn": "Group B", "count": 100}],
            "age_strata": [{"labelEn": "0 to 17", "count": 500}],
            "epidemiological_analytics": {
                "total_accepted_aihs": 500,
                "clinical_plausibility": {
                    "total_accepted_aihs": 500,
                    "plausible_count": 500,
                    "sensitivity_summary": {
                        "chapter_v_raw": 100,
                        "chapter_v_plausible_only": 100,
                        "depressive_raw": 40,
                        "depressive_plausible_only": 40,
                    },
                },
                "chapter_v_by_age": {
                    "total_chapter_v_primary_aihs": 20,
                    "age_totals": {"< 1 year": 10, "1 to 4 years": 10, "5 to 9 years": 0, "10 to 14 years": 0, "15 to 17 years": 0},
                    "subgroups": [
                        {
                            "subgroupKey": "sg_a",
                            "total": 20,
                            "ages": [
                                {"ageEn": "< 1 year", "count": 10, "suppressed": False, "display": "10"},
                                {"ageEn": "1 to 4 years", "count": 10, "suppressed": False, "display": "10"},
                            ],
                        }
                    ],
                },
                "factorial_profile": {
                    "territorial_flow": {
                        "chapter_v": {"in_munic_count": "suppr.", "outside_munic_count": "<5", "outside_top_munics": []}
                    },
                    "ward_specialty_and_network": {
                        "chapter_v_top_cnes": [
                            {"unit_label": "UNIT_01", "count": 10, "display": "10", "suppressed": False},
                            {"unit_label": "UNIT_02", "count": "suppr.", "display": "suppr.", "suppressed": True},
                            {"unit_label": "UNIT_03", "count": "<5", "display": "<5", "suppressed": True},
                        ],
                        "chapter_v_top2_cnes_share_pct": None,
                    },
                },
            },
            "historical_analytics": {
                "epidemiological_historical": {
                    "secondary_surveillance": {
                        "diagsec_completeness": {
                            "diagsec1_filled": 1000,
                            "diagsec2_to_9_filled": "<5",
                        }
                    }
                }
            },
            "warehouse_summary": {
                "table_counts": {"fact_secondary_diagnoses": "suppr."}
            },
        }

    # Baseline clean synthetic snapshot must produce zero findings
    assert find_global_snapshot_leaks(_base_synthetic_snap()) == []

    # 1. Raw small count
    s1 = _base_synthetic_snap()
    s1["icd10_groups"][0]["count"] = 2
    assert any(f["code"] == "RAW_SMALL_COUNT" for f in find_global_snapshot_leaks(s1))

    # 2. Single recoverable <5 interval leak
    s2 = _base_synthetic_snap()
    s2["icd10_groups"] = [{"labelEn": "Group A", "count": 498}, {"labelEn": "Group B", "count": "<5"}]
    assert any(f["code"] == "INTERVAL_LEAK" for f in find_global_snapshot_leaks(s2))

    # 3. Sensitivity raw-vs-plausible difference leak
    s3 = _base_synthetic_snap()
    s3["epidemiological_analytics"]["clinical_plausibility"]["sensitivity_summary"]["chapter_v_plausible_only"] = 98
    assert any(f["code"] == "SENSITIVITY_DIFF_LEAK" for f in find_global_snapshot_leaks(s3))

    # 4. Top-2 CNES share exposed alongside suppressed CNES
    s4 = _base_synthetic_snap()
    s4["epidemiological_analytics"]["factorial_profile"]["ward_specialty_and_network"]["chapter_v_top2_cnes_share_pct"] = 88.5
    assert any(f["code"] == "TOP2_CNES_SHARE_LEAK" for f in find_global_snapshot_leaks(s4))

    # 5. Territorial destination IBGE exposed when outside total is <5
    s5 = _base_synthetic_snap()
    s5["epidemiological_analytics"]["factorial_profile"]["territorial_flow"]["chapter_v"]["outside_top_munics"] = [{"munic": "999999", "count": "<5"}]
    assert any(f["code"] == "TERRITORIAL_DEST_LEAK" for f in find_global_snapshot_leaks(s5))

    # 6. DIAGSEC dual-total open count alongside suppressed DIAGSEC2..9
    s6 = _base_synthetic_snap()
    s6["warehouse_summary"]["table_counts"]["fact_secondary_diagnoses"] = 1002
    assert any(f["code"] == "DIAGSEC_DUAL_TOTAL_LEAK" for f in find_global_snapshot_leaks(s6))

    # 7. Dynamic-key raw small count inside f01_by_year (no count-like key name!)
    s7 = _base_synthetic_snap()
    s7["epidemiological_analytics"]["cid10_semantic"] = {"f01_audit": {"f01_total_series": 20, "f01_by_year": {"2099": 2}}}
    assert any(f["code"] == "RAW_SMALL_COUNT" for f in find_global_snapshot_leaks(s7))

    # 8. Residual numeric pct / mean_days on suppressed objects
    s8 = _base_synthetic_snap()
    s8["epidemiological_analytics"]["factorial_profile"]["ward_specialty_and_network"]["chapter_v_top_cnes"][2]["pct"] = 12.5
    s8["epidemiological_analytics"]["length_of_stay"] = {"by_chapter_v_subgroup": [{"subgroupKey": "sg_x", "aih_count": "<5", "mean_days": 3.5}]}
    s8_leaks = find_global_snapshot_leaks(s8)
    assert sum(1 for f in s8_leaks if f["code"] == "SUPPRESSED_DERIVABLE_STAT") >= 2

    # 9. Interval leak inside factorial_profile.sex_distribution
    s9 = _base_synthetic_snap()
    s9["epidemiological_analytics"]["factorial_profile"]["sex_distribution"] = {
        "chapter_v": {"total": 20, "male": "<5", "female": 18, "other": 0, "male_pct": None, "female_pct": None}
    }
    assert any(f["code"] == "INTERVAL_LEAK" and "sex_distribution" in f["path"] for f in find_global_snapshot_leaks(s9))

    # 10. Gate thermometer: plant synthetic .md, .bim, .sql & HTML snapshot leaks inside tmp_path
    planted_md = tmp_path / "synthetic_report.md"
    planted_md.write_text("Synthetic table cell " + "<5" + " (" + "2" + ")\n", encoding="utf-8")
    planted_bim = tmp_path / "synthetic.bim"
    planted_bim.write_text('{"note": "' + "<5" + " (" + "2" + ')"}\n', encoding="utf-8")
    planted_sql = tmp_path / "synthetic.sql"
    planted_sql.write_text("-- " + "all_pediatric_deaths" + ": " + "2" + "\n", encoding="utf-8")
    planted_html = tmp_path / "index.html"
    planted_html.write_text(
        "// <HARNESS_SNAPSHOT_START>\nconst DEFAULT_HARNESS_SNAPSHOT = "
        + json.dumps(s2)
        + ";\n// <HARNESS_SNAPSHOT_END>\n",
        encoding="utf-8",
    )
    gate_errs = check_small_cell_and_derivation(tmp_path)
    assert any("synthetic_report.md" in e for e in gate_errs), f"Gate failed to catch planted MD leak: {gate_errs}"
    assert any("synthetic.bim" in e for e in gate_errs), f"Gate failed to catch planted BIM leak: {gate_errs}"
    assert any("synthetic.sql" in e for e in gate_errs), f"Gate failed to catch planted SQL leak: {gate_errs}"
    assert any("INTERVAL_LEAK" in e for e in gate_errs), f"Gate failed to catch planted snapshot leak: {gate_errs}"
