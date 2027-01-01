"""Parte 2 SSOT, official title, test-count parity, scientific semantics & legacy Pages bridge tests."""

import json
import re
from pathlib import Path


def test_part2_ssot_titles_semantics_and_legacy_bridge() -> None:
    meta = json.loads(Path("PROJECT_METADATA.json").read_text(encoding="utf-8"))
    ver = meta["version"]
    official_en = meta["project_name"]
    assert ver == "5.7.2"
    assert official_en == "SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)"

    # 1. CITATION.cff, project-profile.js & README agree on version, title, test count (246), diary count (95)
    cff = Path("CITATION.cff").read_text(encoding="utf-8")
    assert f'title: "{official_en}"' in cff
    assert f"version: {ver}" in cff
    assert "https://gomesai.github.io/sihsus-pediatric-observatory/" in cff

    profile = Path("assets/js/project-profile.js").read_text(encoding="utf-8")
    manifest = json.loads(Path("PROJECT_INTEGRITY_MANIFEST.json").read_text(encoding="utf-8"))
    assert f"officialTitle: '{official_en}'" in profile
    assert f"releaseVersion: 'v{ver}'" in profile
    assert "automatedTestCount: 246" in profile
    assert f"manifestArtifactCount: {manifest['artifact_count']}" in profile
    assert "diaryEntryCount: 95" in profile

    readme = Path("README.md").read_text(encoding="utf-8")
    assert f"**Release:** `v{ver}`" in readme
    assert f"**Current Real State (`v{ver}`):**" in readme
    assert "?v=5.4.0" not in readme
    assert "102` automated `pytest`" not in readme
    assert "`246` automated `pytest`" in readme
    assert "Peak Prevalence Months" not in readme
    assert "Quantum Research Workspace" not in readme
    assert "Quantum Workspace" not in readme
    assert "AIH ≠ unique patient" in readme
    assert "X60–X84 ≠ confirmed suicide attempt" in readme
    assert "MUNIC_RES ≠ MUNIC_MOV" in readme

    # 2. index.html <title>, PT/EN docTitle, and test counts aligned
    html = Path("index.html").read_text(encoding="utf-8")
    assert f"<title>{official_en}</title>" in html
    assert "Painel de Estudos & Engenharia de Dados" not in html
    assert "Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)" in html
    assert "pytest (51 tests)" not in html
    assert "pytest (51 testes)" not in html
    assert "104 pytest" not in html
    assert "104 testes" not in html
    assert "104 Pytest" not in html
    assert "246 pytest" in html
    assert "246 testes" in html
    for stale_count in ("227 tests", "227 testes", "227 Pytest", "227 verificações", "227 automated"):
        assert stale_count not in html, f"Stale test count in index.html: {stale_count}"
    for stale in ("196 tests", "196 automated", "196 Pytest", "196 verificações", "207 pytest", "207 testes", "207 Pytest", "213 pytest", "213 testes", "213 Pytest", "213 tests", "213 automated", "213 verificações", "219 pytest", "219 testes", "219 Pytest", "219 tests", "219 automated", "219 verificações", "223 pytest", "223 testes", "223 Pytest", "223 tests", "223 automated", "223 verificações"):
        assert stale not in html, f"Stale test count in index.html: {stale}"
        assert stale not in readme, f"Stale test count in README.md: {stale}"
    readme_pt = Path("README.pt-BR.md").read_text(encoding="utf-8")
    for stale in ("196 tests", "196 automated", "196 Pytest", "196 verificações", "207 pytest", "207 testes", "207 Pytest", "213 pytest", "213 testes", "213 Pytest", "213 tests", "213 automated", "213 verificações", "219 pytest", "219 testes", "219 Pytest", "219 tests", "219 automated", "219 verificações", "223 pytest", "223 testes", "223 Pytest", "223 tests", "223 automated", "223 verificações"):
        assert stale not in readme_pt, f"Stale test count in README.pt-BR.md: {stale}"

    # 3. Scientific semantics fixed in annual 2024 report
    ann = Path("docs/annual_2024_report.md").read_text(encoding="utf-8")
    assert "Epidemiological Prevalence Highlights" not in ann
    assert "Descriptive Hospital Volume Highlights (AIH Counts, `2024`)" in ann
    assert "AIH ≠ unique patient" in ann
    assert "MUNIC_RES = 314330 ≠ MUNIC_MOV" in ann

    # 4. Build Journal & AI Disclosure aligned (no stale 63/96 test claims or v5.3.0 header)
    bj = Path("docs/BUILD_JOURNAL.md").read_text(encoding="utf-8")
    assert "`v1.0` → `v5.7.1`" in bj
    assert "`95` Diary Entries" in bj
    assert "`96` automated checks" not in bj
    assert "`96` testes `pytest`" not in bj

    aid = Path("docs/AI_DISCLOSURE_AND_PROVENANCE.md").read_text(encoding="utf-8")
    assert "`63` automated `pytest`" not in aid
    assert "`246` automated `pytest`" in aid

    # 5. Zero live broken old Pages URL in tracked public docs/UI
    for rel in ("README.md", "PROJECT_METADATA.json", "CITATION.cff", "index.html", "assets/js/project-profile.js", "assets/js/workspace-shell.js"):
        txt = Path(rel).read_text(encoding="utf-8")
        assert "gomesai.github.io/refactored" not in txt.lower(), f"Old broken Pages URL in {rel}"

    # 6. Legacy bridge kit & v5.7.0 draft release notes exist and are clearly marked unpublished
    bridge_html = Path("docs/legacy_pages_bridge/index.html").read_text(encoding="utf-8")
    assert 'url=https://gomesai.github.io/sihsus-pediatric-observatory/' in bridge_html
    assert 'rel="canonical"' in bridge_html
    bridge_md = Path("docs/legacy_pages_bridge/README.md").read_text(encoding="utf-8")
    assert "NOT DEPLOYED" in bridge_md
    rn_draft = Path("docs/RELEASE_NOTES_v5.7.0.md").read_text(encoding="utf-8")
    assert "NO TAG OR GITHUB RELEASE PUBLISHED YET" in rn_draft

    # 7. Active UI jargon check
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "Quantum Research Workspace" not in ws
    assert "|| 'v5.6.0'" not in ws
    assert "v5.7.2" in ws
    assert re.search(r"releaseVersion:\s*'v5\.7\.2'", profile)
