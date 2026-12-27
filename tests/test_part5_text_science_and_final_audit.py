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

    # Task 2: deduplicated shortcuts, non-ambiguous scroll to niche hub, MG occurrence qualifiers, honest badges
    assert 'data-scroll-target="coverNicheHub"' in ws
    assert "Explorar Nichos A · B · C ↓" in ws
    assert "132/132 verif. interna" in ws and "2015–2025 verif. interna" in ws
    assert "5.515 AIHs de ocorrência em MG" in ws and "5.485 residentes de MG tratados em MG" in ws
    assert "3.992 AIHs de ocorrência em MG" in ws and "3.967 residentes de MG tratados em MG" in ws
    assert "base 2024 verificada" not in nav
    assert "A: Montes Claros 314330 · B/C: Minas Gerais" in nav

    # Task 3: framed niche menu container aligned with other panels on desktop & mobile (<=540px)
    assert 'class="ws-niche-hub-panel ws-neon-panel" id="coverNicheHub"' in ws
    assert re.search(r"\.ws-niche-hub-panel\s*\{[^}]*border:\s*1px solid var\(--border\);", wcss, re.S)
    assert re.search(r"\.ws-cover-hero,\s*\.ws-niche-hub-panel,\s*\.ws-niche-card,\s*\.ws-portal-card,\s*\.q-card\s*\{\s*padding:\s*15px 14px;", wcss, re.S)

    # Stage 2 (2026-12-26): A/B/C cover summaries, mode-switch parity, README restructure & CSS-only neon
    assert "function renderModeSummaryPanel(" in ws
    assert "idAttr: 'coverModeSummary', useNeon: true" in ws
    assert "idAttr: 'execSummaryModePanel', useNeon: false" in ws
    assert "Resumo executivo integrado: três nichos, de 0 a 17 anos" in ws
    assert "Resumo Técnico & Auditoria · Pipeline, Definições e Pendências" in ws
    assert "lt5_includes_zero = false" in ws
    assert "MODO TÉCNICO ATIVO EM TODO O PAINEL" in ws
    assert "assets/brand/triad-seal-official-reference.jpg" in _read("assets/js/triad-seal.js")
    assert Path("assets/brand/triad-seal-official-reference.jpg").exists()
    assert "justify-content: center;" in wcss.split(".ws-triad-seal-bar", 1)[1].split("}", 1)[0]
    assert "padding: 2.25px;" in wcss
    assert "padding: 1.875px;" in wcss
    assert "inset: -2px;" in wcss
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
