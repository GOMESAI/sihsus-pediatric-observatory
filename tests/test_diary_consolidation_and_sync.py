"""Automated tests for Historical Diary Consolidation, Privacy & Permanent Sync Protocol."""

from pathlib import Path

from src.privacy_filter import audit_public_artifact_privacy


def test_diary_and_sync_protocol_files_exist_and_are_privacy_clean() -> None:
    targets = (
        Path(".agent/rules/diary-sync-protocol.md"),
        Path("docs/DIARY_SYNC_PROTOCOL.md"),
        Path("docs/AUTHOR_DEVELOPMENT_DIARY.md"),
        Path("docs/BUILD_JOURNAL.md"),
    )
    for p in targets:
        assert p.exists(), f"Missing diary/protocol file: {p}"
        txt = p.read_text(encoding="utf-8")
        assert len(txt) > 500
        assert audit_public_artifact_privacy(txt) == []
        assert "C:\\Users\\" not in txt
        assert "c:\\Users\\" not in txt


def test_author_diary_preserves_provenance_revisions_and_v4_1_facts() -> None:
    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    for marker in (
        "Registro original do autor",
        "Registro técnico verificado",
        "Reconstrução retrospectiva",
        "Limitação documental",
        "Memória Histórica & Revisões de Decisões",
        "cd2fa3f",
        "F012",
        "17",
        "<5",
        "SQL == Python",
        "v4.1.0",
        "2026-11-28",
        "2026-12-14",
    ):
        assert marker in diary, f"Missing marker in AUTHOR_DEVELOPMENT_DIARY.md: {marker}"


def test_permanent_sync_protocol_and_pr_template_enforced() -> None:
    rule = Path(".agent/rules/diary-sync-protocol.md").read_text(encoding="utf-8")
    proto = Path("docs/DIARY_SYNC_PROTOCOL.md").read_text(encoding="utf-8")
    pr_tpl = Path(".github/pull_request_template.md").read_text(encoding="utf-8")

    assert "trigger: always_on" in rule
    assert "13 Mandatory Relevance Triggers" in rule
    assert "13 Gatilhos Obrigatórios" in proto
    assert "audit_public_artifact_privacy" in rule
    assert "AUTHOR_DEVELOPMENT_DIARY.md" in pr_tpl


def test_workspace_build_journal_integrates_v4_1_without_duplication() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    idx_end = shell_js.index("if (key === 'harness-overview'")
    bj_block = shell_js[shell_js.index("if (key === 'build-journal')") : idx_end]

    assert "8 · 2026-12-14 (v4.1)" in bj_block
    assert "AUTHOR_DEVELOPMENT_DIARY.md" in bj_block
    assert "DIARY_SYNC_PROTOCOL.md" in bj_block
    assert "<details" in bj_block
    assert "63 pytest" not in bj_block
    assert "AUTHORIZE_FULL_2015_2025" not in shell_js
    assert "10 Post-Verification Steps" in bj_block
    assert "10 Etapas Pós-Validação" in bj_block


def test_diary_pdf_links_mirrored_and_btn_primary_anchor_contrast() -> None:
    css = Path("assets/css/index-core.css").read_text(encoding="utf-8")
    assert "a.btn-primary" in css
    assert "a.btn-primary:hover" in css

    proto = Path("docs/DIARY_SYNC_PROTOCOL.md").read_text(encoding="utf-8")
    rule = Path(".agent/rules/diary-sync-protocol.md").read_text(encoding="utf-8")
    assert "Procedimento Verificado em 10 Etapas" in proto
    assert "Mandatory 10-Step Post-Verification Execution Protocol" in rule

    idx_html = Path("index.html").read_text(encoding="utf-8")
    ql_start = idx_html.index("function renderQuickLogs()")
    ql_block = idx_html[ql_start : idx_html.index("function renderNotebook()")]
    assert "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf" in ql_block
    assert "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf" in ql_block
    assert "docs/AUTHOR_DEVELOPMENT_DIARY.md" in ql_block
    assert '#docs/build-journal' in ql_block
    assert "thoth-diary-bar" in ql_block

    ds_css = Path("assets/css/design-system.css").read_text(encoding="utf-8")
    assert "--link-accent: #34d399;" in ds_css
    assert "--link-accent: #166534;" in ds_css
    assert "prefers-reduced-motion: reduce" in ds_css
    assert ".site-footer a" in ds_css
    import re

    assert re.search(r"(?<![a-zA-Z-])color\s*:\s*var\(--primary\)", idx_html) is None

    # Verify Entry 73 author snapshot respects LGPD minimization (no email, no recruiter-only field)
    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    bj = Path("docs/BUILD_JOURNAL.md").read_text(encoding="utf-8")
    assert "linkedin.com/in/gabriel-gomes-599030142" in diary
    assert "Sovrano AI" in diary and "Sovrano AI" in bj
    assert "gmail.com" not in diary.lower() and "gmail.com" not in bj.lower()
    assert "visível só para recrutadores" not in diary.lower()
    assert "Transcricionista médico" not in diary

    # Verify PT-BR certificate dates & External Validation History LGPD redaction
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "'dez/2026'" in shell_js and "'nov–dez/2026'" in shell_js
    assert "'nov/2026'" in shell_js and "'nov/2017'" in shell_js

    val_hist = Path("docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md")
    assert val_hist.exists()
    vh_txt = val_hist.read_text(encoding="utf-8")
    assert audit_public_artifact_privacy(vh_txt) == []
    for forbidden in ("gmail.com", "thenrique", "luanaoliveira", "luana oliveira", "thiago"):
        assert forbidden not in vh_txt.lower(), f"Third-party PII leaked in validation history: {forbidden}"
        assert forbidden not in diary.lower(), f"Third-party PII leaked in diary: {forbidden}"
    assert "I am happy with how this started. I will prospect more people" in diary
    assert "23/12/2026" in shell_js and "atualização semanal" in shell_js.lower()
    assert "23/12/2026" in idx_html and "atualização semanal" in idx_html.lower()
    assert "1FAIpQLSdxMTLv3DZppzmZZSYXt80HifvO1scMXPoePrMcpS7bWxoyUg" in vh_txt
