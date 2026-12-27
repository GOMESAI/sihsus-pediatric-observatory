"""Regression tests for Overview layout, Explore & Audit order, back-arrow history, PT/EN orthography & Chart NaN fix."""

from pathlib import Path


def test_ux_order_backarrow_orthography_and_nan_fix() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    ns = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    css = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    html = Path("index.html").read_text(encoding="utf-8")

    # 1. Methodological highlight moved to END of Overview card (after .exec-sixq-grid)
    grid_idx = ws.find('<div class="exec-sixq-grid">\n            ${spec.q6.map')
    note_idx = ws.find('<div class="ws-method-highlight ${spec.accent}"', grid_idx)
    assert grid_idx != -1 and note_idx > grid_idx

    # 2. Back arrow button + history stack present
    assert "id=\"wsBackArrowBtn\"" in ws
    assert "function goBack()" in ws
    assert "nav.routeHistory" in ws
    assert ".ws-back-arrow-btn" in css
    assert "focusAnchor: 'harnessMenuEspecialCard'" not in html

    # 3. Exact Explore & Audit order on Niche A
    i_charts = ws.find("data-ws-route=\"research/charts\">${isEn ? '2015–2025 Charts & Indicators")
    i_icd = ws.find("data-ws-route=\"research/icd10\">${isEn ? 'ICD-10 Semantic Matrix & F01")
    assert i_charts != -1 and i_icd > i_charts

    # 4. Exact order on Executive Summary
    e_h = ws.find("1. Simular Harness (Sandbox Operacional)")
    e_c = ws.find("2. Gráficos 2015–2025")
    e_m = ws.find("3. Matriz Semântica CID-10 & F01")
    e_r = ws.find("4. Ler README Completo")
    e_v = ws.find("5. Voltar à Capa")
    assert -1 not in (e_h, e_c, e_m, e_r, e_v)
    assert e_h < e_c < e_m < e_r < e_v

    # 5. Exact order on exported-reports
    exp_block = ws[ws.index("// exported-reports"):]
    x_h = exp_block.index("Harness Sandbox & Logs' : 'Harness & Logs'")
    x_c = exp_block.index("2015–2025 Charts' : 'Gráficos 2015–2025'")
    x_m = exp_block.index("ICD-10 Semantic Matrix' : 'Matriz Semântica CID-10'")
    x_r = exp_block.index("Complete README' : 'README Completo'")
    x_v = exp_block.index("Back to Cover' : 'Voltar à Capa'")
    assert x_h < x_c < x_m < x_r < x_v

    # 6. PT-BR/EN orthography & interrogative parallelism
    for q in ("O que é?", "Por que importa?", "Qual é a população-alvo?", "Qual é a fonte dos dados?", "Qual é o método utilizado?", "Qual é a situação atual?"):
        assert q in ws
    assert "Situação Atual do Projeto" in ns
    assert "Status Real do Projeto" not in ns

    # 7. Chart NaN safety helper present for masked '<5' / 'suppr.' values
    assert "const safeNum = x =>" in ws
    assert "const dispMaskedCount = (raw, hasSupNeighbor) =>" in ws
    assert "12/12 validadas" in ws

    # 8. Acquisition route & Status heading parity
    assert "key === 'data-acquisition'" in ws
    assert "Situação Atual, Modos (1–3) & Cobertura 2015–2025" in ws
    assert "Status Real, Modos (1–3)" not in ws
