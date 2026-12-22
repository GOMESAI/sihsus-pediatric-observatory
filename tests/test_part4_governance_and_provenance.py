"""Parte 4 governance, A/B/C provenance matrix, CodeQL/Dependabot routine & unpublished profile plan tests."""

from pathlib import Path


def test_part4_provenance_matrix_governance_and_profile_draft() -> None:
    prov = Path("docs/PROVENANCE_MATRIX_ABC.md").read_text(encoding="utf-8")
    for token in ("14.430.324", "46.134", "715", "F32–F33 = 282", "F012 = 17", "97.905", "416", "4.517.400", "150", "3,32/100k", "RACA_COR"):
        assert token in prov, f"Missing provenance token: {token}"

    gov = Path("docs/GOVERNANCE_AND_SECURITY_ROUTINE.md").read_text(encoding="utf-8")
    assert "GitHub Default CodeQL Setup" in gov
    assert "open-pull-requests-limit: 0" in gov
    assert "requirements.lock" in gov
    assert "48h" in gov

    prof_plan = Path("docs/GITHUB_PROFILE_POLISH_PLAN.md").read_text(encoding="utf-8")
    assert "NENHUMA ALTERAÇÃO FOI FEITA NO PERFIL PÚBLICO" in prof_plan
    assert "linkedin.com/in/gabriel-gomes-599030142" in prof_plan

    contrib = Path("CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "scripts/verify_release_gates.py" in contrib
    assert "PROVENANCE_MATRIX_ABC.md" in contrib

    sec = Path("SECURITY.md").read_text(encoding="utf-8")
    assert "GitHub Default CodeQL Setup" in sec
    assert "GOVERNANCE_AND_SECURITY_ROUTINE.md" in sec

    ci = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert '"fix/**"' in ci
    assert "permissions:\n  contents: read" in ci

    cl = Path("CHANGELOG.md").read_text(encoding="utf-8")
    assert "Unreleased — Merged on `main` `3e37025`" in cl
    assert "Pending Tag/Release" in cl

    for rel_rule in (
        ".agent/rules/diary-sync-protocol.md",
        ".agent/rules/twin-judges-protocol.md",
        "docs/DIARY_SYNC_PROTOCOL.md",
        "docs/TWIN_JUDGES_LEARNING_LOG.md",
    ):
        assert "R-DIARY-01" in Path(rel_rule).read_text(encoding="utf-8"), f"Missing R-DIARY-01 in {rel_rule}"

    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    assert "MARCO HISTÓRICO DO OBSERVATÓRIO" in diary
    assert "### Entrada 42" in diary
    assert "### Entrada 43" in diary

    triad_rule = Path(".agent/rules/triad-harness-designer-judge.md").read_text(encoding="utf-8")
    foundations = Path("docs/SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md").read_text(encoding="utf-8")
    for tok in ("R-DATA-01", "R-VIZ-01", "R-TRIAD-01", "Kahn", "RECORD", "Chartability", "Okabe-Ito"):
        assert tok in triad_rule, f"Missing {tok} in triad-harness-designer-judge.md"
        assert tok in foundations, f"Missing {tok} in SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md"

    for rel_named in (
        ".agent/rules/twin-judges-protocol.md",
        ".agent/rules/triad-harness-designer-judge.md",
        "docs/SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md",
        "docs/AUTHOR_DEVELOPMENT_DIARY.md",
    ):
        txt = Path(rel_named).read_text(encoding="utf-8")
        for identity in ("Ptah (Executor)", "Ma'at (Auditor)", "Thoth"):
            assert identity in txt, f"Missing official Triad identity {identity} in {rel_named}"
    assert "merged PR #25" in cl
