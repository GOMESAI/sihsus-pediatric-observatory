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
    assert "merged PR #25" in cl
