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

    assert "Faixa Estrita de 0 a 17 Anos" in ws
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
