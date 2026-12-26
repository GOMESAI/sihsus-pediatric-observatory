"""Parte 3 live UI, PT/EN badge localization, mobile topbar, a11y, filter & workbench decision tests."""

from pathlib import Path


def test_part3_mobile_topbar_i18n_a11y_filters_and_workbench_decision() -> None:
    ws = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    css = Path("assets/css/workspace.css").read_text(encoding="utf-8")
    si = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    html = Path("index.html").read_text(encoding="utf-8")

    # 1. PT/EN badge localization (no raw EXECUTIVE/TECHNICAL in PT-BR mode)
    assert "esc(routeMeta.lens.toUpperCase())" not in ws
    assert "'EXECUTIVO'" in ws and "'TÉCNICO'" in ws
    assert "aria-label=\"${isEn ? 'Reading lens' : 'Modo de leitura'}\"" in ws
    assert "aria-label=\"${isEn ? 'Language' : 'Idioma'}\"" in ws
    assert "aria-label=\"${isEn ? 'Close directory' : 'Fechar diretório'}\"" in ws

    # 2. Save pill has role=status & descriptive aria-label/text
    assert 'ws-save-pill' in ws and 'role="status"' in ws

    # 3. Executive cover uses jargon-free copy + 3 quick-jump audience pills
    assert "ws-cover-quick-actions" in ws
    assert "overview/government-brief" in ws and "overview/public-plain" in ws
    assert "Clear, verified public data in pediatric public health on hospital admissions" in ws

    # 4. Mobile <=600px topbar CSS prevents hamburger/search overlap & keeps >=36px targets
    assert "@media (max-width: 600px)" in css
    assert "min-height: 36px" in css
    assert "repeat(auto-fit, minmax(195px, 1fr))" in css

    # 5. Filter bar Reset button has explicit text & SEXO privacy note
    assert "↺ ${isEn ? 'Reset' : 'Limpar'}" in html
    assert "SEXO" in html and "LGPD Art. 14 / ECA" in html

    # 6. Search index matches Portuguese depression terms with & without accents
    assert "depressão" in si and "depressao" in si

    # 7. Workbench vs Publication decision documented explicitly
    wb = Path("docs/WORKBENCH_VS_PUBLICATION_DECISION.md").read_text(encoding="utf-8")
    assert "Bancada Interna" in wb and "localStorage" in wb and "Publicação Estática" in wb
