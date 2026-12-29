"""Part 5 (A6, C1-C5) hero legibility, bilingual concordance, scientific labels, Pages decision & final inventory tests."""

from pathlib import Path
import re


def _read(rel: str) -> str:
    return Path(rel).read_text(encoding="utf-8")


def test_a6_hero_decorative_overlays_disabled() -> None:
    wcss = _read("assets/css/workspace.css")
    dcss = _read("assets/css/design-system.css")

    assert "animation: obsAuroraDrift" not in wcss
    assert re.search(r"\.ws-cover-aurora\s*\{[^}]*display:\s*none;", wcss, re.S)
    assert re.search(r"\.pub-hero::before\s*\{[^}]*display:\s*none;", wcss, re.S)
    assert re.search(r"\.pub-card::after\s*\{[^}]*display:\s*none;", wcss, re.S)
    assert re.search(r"\.q-card\.glow::after\s*\{[^}]*display:\s*none;", dcss, re.S)
    assert "background-image: none;" in wcss


def test_c1_bilingual_concordance_locale_and_no_mojibake() -> None:
    ws = _read("assets/js/workspace-shell.js")
    html = _read("index.html")

    for bad in (
        "0–17 Anos Estrito",
        "0–17 anos estrito",
        "132 DBCs Únicos",
        "Publicação: In Preparation",
        "lote CLI 132 DBCs Pending",
        "Neutral Bronze -> Barreira 1",
    ):
        assert bad not in ws, f"Unresolved C1 string in workspace-shell.js: {bad}"

    assert "faixa estrita de 0 a 17 anos" in ws
    assert "132 arquivos DBC" in ws
    assert "Publicação: Em preparação" in ws
    assert "Protocol Review Gate" in ws
    assert "Protocol Review Gate" in html
    assert "toLocaleString(isEn ? 'en-US' : 'pt-BR')" in ws

    for label, txt in (("workspace-shell.js", ws), ("index.html", html)):
        assert not re.search(r"[\ufffd]|Ã[£¡©ª³µº]|â€", txt), f"Mojibake detected in {label}"


def test_c2_no_quantum_method_label_or_prevalence_mislabel() -> None:
    ws = _read("assets/js/workspace-shell.js")
    dcss = _read("assets/css/design-system.css")
    cid_rep = _read("docs/CID10_SEMANTIC_AND_F01_REPORT.md")

    assert "Quantum UI / BI" not in ws
    assert "Quantum JSON theme files" not in ws
    assert "Web Observatory & BI" in ws
    assert "visual tokens only" in dcss
    assert "volume de AIHs do Capítulo V" in cid_rep
    assert "prevalência" not in cid_rep.lower()


def test_c4_legacy_pages_bridge_decision_recorded() -> None:
    bridge = _read("docs/legacy_pages_bridge/README.md")
    assert "DECISION RECORDED" in bridge
    assert "Option A" in bridge
    assert "NOT DEPLOYED" in bridge


def test_final_audit_inventory_covers_all_23_items() -> None:
    inv = _read("docs/FINAL_AUDIT_INVENTORY_2026_12_21.md")
    expected_ids = [f"**A{i}**" for i in range(1, 9)] + [f"**B{i}**" for i in range(1, 11)] + [f"**C{i}**" for i in range(1, 6)]
    for item_id in expected_ids:
        assert item_id in inv, f"Missing item {item_id} in FINAL_AUDIT_INVENTORY_2026_12_21.md"
    assert "PARCIAL INTENCIONAL" in inv
    assert "B9" in inv


def test_cover_hero_dedup_flow_and_mobile_framing() -> None:
    """Tasks 1, 2, 3 (2026-12-26 mobile/desktop visual audit): cover de-dup, flow, MG qualifiers & framing."""
    ws = _read("assets/js/workspace-shell.js")
    wcss = _read("assets/css/workspace.css")
    prof = _read("assets/js/project-profile.js")
    nav = _read("assets/js/navigation-schema.js")

    # Task 1: kicker removed, exact title preserved, single 'observatório' & single '0 a 17' in hero copy
    assert 'class="ws-cover-scope-kicker"' not in ws
    assert "Observatório Pediátrico de Internações <span class=\"ws-title-accent\">SIH/SUS</span>" in ws
    assert "Dados públicos verificados e claros em saúde pediátrica sobre internações hospitalares de crianças e adolescentes no SUS — faixa estrita de 0 a 17 anos, com proteção rigorosa da privacidade infantil e limites metodológicos transparentes." in ws
    assert "Escudo 0–17a" not in ws
    assert "0–17y Shield" not in ws
    assert "observatório" not in prof.split("subtitlePt:", 1)[1].split(",", 1)[0].lower()

    # Task 2: deduplicated shortcuts, scroll to unified niche component, MG occurrence qualifiers, honest badges
    assert 'data-scroll-target="unifiedNicheSection"' in ws
    assert "Explorar Nichos A · B · C ↓" in ws
    assert "132/132 competências conferidas" in ws
    assert "5.515 AIHs por ocorrência em MG" in ws and "5.485 de residentes mineiros internados em MG" in ws
    assert "3.992 AIHs por ocorrência" in ws and "3.967" in ws
    assert "base 2024 verificada" not in nav
    assert "A: Montes Claros 314330 · B/C: Minas Gerais" in nav

    # Stage 1 (2026-12-27): Unified single component replaces duplicate summary + Personalized Niche Menu
    assert 'coverNicheHub' not in ws
    assert 'coverModeSummary' not in ws
    assert 'ws-niche-hub-panel' not in ws
    assert 'ws-niche-card' not in ws
    assert 'data-niche-card-route' not in ws
    assert 'ws-niche-hub-panel' not in wcss
    assert 'ws-niche-card' not in wcss
    assert 'ws-summary-abc' not in wcss
    assert 'manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 219' not in ws
    assert 'manifestArtifactCount != null ? Number(cfg.manifestArtifactCount) : 248' in ws

    # Stage 1: Unified component reused on Cover AND overview/executive-summary (single source of truth)
    assert "function renderModeSummaryPanel(" in ws
    assert "idAttr: 'unifiedNicheSection', useNeon: true" in ws
    assert "idAttr: 'execSummaryModePanel', useNeon: true" in ws
    assert "Explore os três nichos pediátricos (0 a 17 anos)" in ws
    assert "Resumo Técnico & Auditoria: Nichos A, B e C (0–17 anos)" in ws
    assert "lt5_includes_zero = true" in ws
    assert "MODO TÉCNICO ATIVO EM TODO O PAINEL" in ws
    assert "F01.2 (DIAG_PRINC: F012)" in ws
    assert "Infecções por coronavírus (B34.2)" in ws
    assert "416 AIHs em 2024" in ws and "3.209 pareadas" in ws and "150 AIHs em 2024" in ws
    assert "assets/brand/triad-seal-official-reference.jpg" in _read("assets/js/triad-seal.js")
    assert Path("assets/brand/triad-seal-official-reference.jpg").exists()
    assert "justify-content: center;" in wcss.split(".ws-triad-seal-bar", 1)[1].split("}", 1)[0]
    assert "padding: 2.25px;" in wcss
    assert "padding: 1.875px;" in wcss
    assert "inset: -2px;" in wcss
    _assert_stage1_unified_niche_card_accessibility_and_wcag_253()
    assert ".exec-sixq-grid.is-cols-2" in wcss
    assert "exec-sixq-grid is-cols-2" in ws
    assert "align-items: start;" in wcss.split(".exec-sixq-grid", 1)[1].split("}", 1)[0]
    assert "#pipelineContainer > :last-child:nth-child(3n+1)" in _read("assets/css/index-core.css")
    assert "@property --ws-neon-angle" in wcss
    assert "@keyframes wsNeonOrbit" in wcss
    assert ".ws-neon-panel::after" in wcss
    assert "mask-composite: exclude;" in wcss
    assert re.search(r"@media \(prefers-reduced-motion: reduce\)\s*\{.*\.ws-neon-panel::after\s*\{\s*animation:\s*none\s*!important;", wcss, re.S)
    readme = _read("README.md")
    for sec in ("## Table of Contents", "## 1. Overview of the Three Niches", "## 2. Comparative Scope Table", "### 3.2. Niche B — Pediatric Scorpionism", "### 3.3. Niche C — Pediatric COVID-19", "### 5.2. Niche B — Scorpionism", "### 5.3. Niche C — COVID-19", "## 7. Bibliographic Review & Verified Official Sources", "10.1590/1414-462X202331010324", "10.1590/S1679-49742020000500021"):
        assert sec in readme, f"Missing restructured README section: {sec}"
    html = _read("index.html")
    assert "Escorpionismo Pediátrico" in html and "Pediatric Scorpionism" in html
    assert "COVID-19 Pediátrica" in html and "Pediatric COVID-19" in html


def _assert_stage1_unified_niche_card_accessibility_and_wcag_253() -> None:
    """Stage 1 regression gate: single entry point per niche, AT-safe guards, WCAG 2.5.3 & AA contrast."""
    ws = _read("assets/js/workspace-shell.js")
    wcss = _read("assets/css/workspace.css")

    # Heading hierarchy: Cover already owns <h1>, so unified section must render <h2> (and cards <h3>)
    fn_block = ws.split("function renderModeSummaryPanel(", 1)[1].split("function renderCoverSection(", 1)[0]
    assert "<h1" not in fn_block, "Unified niche component must not inject a second <h1> on the Cover"
    assert '<h2 class="uc-section-title">' in fn_block
    assert '<h3 class="uc-title"' in fn_block

    # Exactly one semantic anchor per niche per mode; never tabindex="-1" on CTA or Tech row link
    assert fn_block.count('class="uc-cta ws-niche-cta-btn"') == 1
    assert fn_block.count('class="uc-row-link ws-niche-cta-btn"') == 1
    assert 'tabindex="-1"' not in fn_block
    assert "AIH ≠" in fn_block

    # Enlarged hit zones only on header/KPI/footer — never on .uc-body
    assert fn_block.count('data-uc-hit="true"') == 3
    assert 'class="uc-body" data-uc-hit' not in fn_block

    # AT-safe synthetic click & selection guards
    bind_block = ws.split("/* Unified Niche Component (Stage 1):", 1)[1].split("document.querySelectorAll('[data-ws-route]')", 1)[0]
    assert "hasPointerDown" in bind_block
    assert "e.detail === 0" in bind_block
    assert "containsNode" in bind_block
    assert "is-row-focus" in bind_block and "is-focus-visible" in bind_block

    # N-01 baseline alignment lock
    assert re.search(r"\.uc-unit-group\s*\{[^}]*flex-direction:\s*column;", wcss, re.S)

    # WCAG 2.5.3 Label in Name: every visible CTA label appears contiguously inside its aria-label
    for cta_var, aria_var in (("ctaExec", "ariaExec"), ("ctaTech", "ariaTech")):
        pairs = re.findall(
            rf"{cta_var}:\s*isEn\s*\?\s*'([^']+)'\s*:\s*'([^']+)'", fn_block
        )
        arias = re.findall(
            rf"{aria_var}:\s*isEn\s*\?\s*'([^']+)'\s*:\s*'([^']+)'", fn_block
        )
        assert len(pairs) == 3 and len(arias) == 3
        for (en_c, pt_c), (en_a, pt_a) in zip(pairs, arias):
            assert en_c in en_a, f"WCAG 2.5.3 EN mismatch: {en_c!r} not in {en_a!r}"
            assert pt_c in pt_a, f"WCAG 2.5.3 PT mismatch: {pt_c!r} not in {pt_a!r}"

    # Verify zero stale Stage 0 unused-token comments leaked into workspace.css
    for stale_hex in ("#fffbeb", "#b45309"):
        assert stale_hex not in wcss.split("STAGE 1 — UNIFIED NICHE COMPONENT", 1)[1]

    # MAAT-S1-01 regression gate: light-mode .uc-cta:hover must keep solid --nc-btn-bg (never pale pastel tint)
    assert 'html[data-theme="light"] .uc-cta:hover { background: var(--nc-btn-bg);' in wcss
    assert 'html:not([data-theme="light"]) .uc-cta:hover' in wcss
    # MAAT-S1-02 regression gate: Niche A never says "out-of-state residents absent"
    assert "out-of-state residents absent" not in fn_block
    assert "MOC res. treated outside MG absent." in fn_block
    assert "res. de MOC internados fora de MG ausentes." in fn_block
    assert "MG res. treated outside MG absent" in fn_block
    assert "res. de MG internados fora de MG ausentes" in fn_block
