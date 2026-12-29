"""Regression tests for TabNetBD 2015-2025 reconciliation (A/B/C) & Ma'at D-01 blockers."""

import json
import re
from pathlib import Path


TABNETBD_BOUNDS = {
    "study_a": {
        "2015": (31, 53), "2016": (16, 38), "2017": (7, 21), "2018": (10, 53),
        "2019": (13, 76), "2020": (15, 63), "2021": (24, 140), "2022": (36, 163),
        "2023": (37, 147), "2024": (41, 180), "2025": (46, 155),
    },
    "study_b": {
        "2015": (326, 359), "2016": (405, 440), "2017": (397, 416), "2018": (498, 515),
        "2019": (569, 586), "2020": (633, 653), "2021": (622, 636), "2022": (485, 499),
        "2023": (463, 478), "2024": (407, 421), "2025": (567, 592),
    },
    "study_c_primary": {
        "2015": (0, 0), "2016": (0, 0), "2017": (0, 0), "2018": (0, 0), "2019": (0, 0),
        "2020": (454, 600), "2021": (1479, 2010), "2022": (1155, 1305),
        "2023": (149, 155), "2024": (120, 125), "2025": (84, 86),
    },
}


def test_tabnetbd_study_c_primary_secondary_union_and_bounds() -> None:
    js = Path("assets/js/bc-series-data.js").read_text(encoding="utf-8")
    m = re.search(r"global\.BC_SERIES_2015_2025\s*=\s*(\{.*\});", js, re.S)
    assert m is not None
    bc = json.loads(m.group(1))

    # Study B inside [0-14, 0-19] for all 11 years
    for row in bc["study_b_scorpionism"]["byYear"]:
        lo, hi = TABNETBD_BOUNDS["study_b"][row["year"]]
        assert lo <= row["count"] <= hi, f"Study B {row['year']} out of TabNetBD bounds: {row['count']} not in [{lo},{hi}]"

    # Study C primary + secondary_only == union and primary inside [0-14, 0-19] for all 11 years
    c = bc["study_c_covid19"]
    assert c["primaryTotal"] == 3823
    assert c["secondaryOnlyTotal"] == 169
    assert c["primaryTotal"] + c["secondaryOnlyTotal"] == c["totalAih"] == 3992
    for row in c["byYear"]:
        lo, hi = TABNETBD_BOUNDS["study_c_primary"][row["year"]]
        assert row["primaryCount"] + row["secondaryOnlyCount"] == row["count"]
        assert lo <= row["primaryCount"] <= hi, (
            f"Study C primary {row['year']} out of TabNetBD bounds: {row['primaryCount']} not in [{lo},{hi}]"
        )

    # Study A inside [0-14, 0-19] for all 11 years
    tw_js = Path("assets/js/thoth-wave-data.js").read_text(encoding="utf-8")
    tw = json.loads(re.search(r"global\.THOTH_WAVES_2015_2025\s*=\s*(\{.*\});", tw_js, re.S).group(1))
    for yr, (lo, hi) in TABNETBD_BOUNDS["study_a"].items():
        val = tw["niches"]["study_a_pediatric_mh"]["by_year"][yr]["total"]["count"]
        assert lo <= val <= hi, f"Study A {yr} out of TabNetBD bounds: {val} not in [{lo},{hi}]"


def test_maat_d01_blockers_closed() -> None:
    # 1. top_category synced with suppressed categories_3char (no F32=49 or F32=34 leak)
    html = Path("index.html").read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_HARNESS_SNAPSHOT = (\{.*?\});\n", html, re.S)
    assert m is not None
    hl = json.loads(m.group(1))["annual_analytics"]["highlights"]
    assert hl["overall_chapter_v_ranking"]["top_category"]["count"] == "suppr."
    assert hl["top_in_dominant_age_group_chapter_v"]["top_category"]["count"] == "suppr."
    assert "cumulative_rate_per_100k: 121.42" in html
    assert "cumulative_rate_per_100k: 87.82" in html

    # 2. model.bim synced with bi/dax_measures.dax
    bim = Path("bi/sihsus_analytics.SemanticModel/model.bim").read_text(encoding="utf-8")
    assert 'IN {\\"2\\", \\"3\\"}' in bim
    assert bim.count("VAR Comp = Den - Num") >= 5

    # 3. No anti-oracle subtraction equations in AUTHOR_DEVELOPMENT_DIARY Entry 70/71
    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    for forbidden in ("37 - 34 = 3", "49 - 47 = 2", "14 - 10 = 4", "depressive_raw = 10"):
        assert forbidden not in diary, f"Anti-oracle equation leaked in diary: {forbidden}"
    assert "Hoje conferi meu observatório contra o TabNetBD" in diary
    assert "Today I cross-checked my observatory against TabNetBD" not in diary
    assert "Today I cross-checked my observatory against TabNetBD" in Path("scripts/export_diary_pdf.py").read_text(encoding="utf-8")


def test_bilingual_diary_pdfs_and_safety_gate() -> None:
    from scripts.export_diary_pdf import DIARY_MD, OUT_PDF_EN, OUT_PDF_PT, audit_diary_safety, md_to_html

    md_text = DIARY_MD.read_bytes().decode("utf-8")
    assert audit_diary_safety(md_text) == []
    assert OUT_PDF_PT.exists() and OUT_PDF_PT.stat().st_size > 100_000
    assert OUT_PDF_EN.exists() and OUT_PDF_EN.stat().st_size > 100_000
    assert "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf" in md_text
    assert "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf" in md_text
    assert "python -m acquisition.cli export-diary-pdf --lang both" in Path("docs/DIARY_SYNC_PROTOCOL.md").read_text(encoding="utf-8")

    # Verify Entry 71 language separation directly on rendered HTML editions
    pt_html = md_to_html(md_text, "test-sha", lang="pt")
    en_html = md_to_html(md_text, "test-sha", lang="en")
    assert "Hoje conferi meu observatório contra o TabNetBD" in pt_html
    assert "Today I cross-checked my observatory against TabNetBD" not in pt_html
    assert "Today I cross-checked my observatory against TabNetBD" in en_html
    assert pt_html.count('class="triad-seal-pill"') == 81
    assert en_html.count('class="triad-seal-pill"') == 81
    assert pt_html.count('class="triad-pending-bar"') == 11
    assert en_html.count('class="triad-pending-bar"') == 11
