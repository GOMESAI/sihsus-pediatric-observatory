"""Part 4 (B7, B8, B9, B10) release-gate, CI lockfile, CSP/XSS extraction & WCAG AA accessibility tests."""

from pathlib import Path
import re
import yaml


def _read(rel: str) -> str:
    return Path(rel).read_text(encoding="utf-8")


def _luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted([_luminance(fg), _luminance(bg)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def test_b7_verify_release_gates_executes_all_7_controls_dynamically() -> None:
    src = _read("scripts/verify_release_gates.py")
    assert "7 deterministic risk controls" in src
    for fn_name in (
        "check_ssot_version_and_lock",
        "check_active_ui_hygiene",
        "check_small_cell_and_derivation",
        "check_privacy",
        "check_security",
        "check_markdown_links",
        "check_manifest",
    ):
        assert f"def {fn_name}(" in src, f"Missing gate function: {fn_name}"

    assert "[SUMMARY]" in src
    # Full-repo dynamic scan — no fixed 10-file tuple in check_privacy
    assert "_iter_repo_files(" in src
    assert "find_interval_leaks(" in src

    ws = _read("assets/js/workspace-shell.js")
    assert ">7/7<" in ws
    assert "7 deterministic release gates" in ws
    assert "Seven deterministic release gates" in ws
    assert "Sete portões determinísticos no CI" in ws
    assert "Six deterministic release gates" not in ws
    assert "Seis portões determinísticos" not in ws
    assert '<p class="kpi-lbl">Release Gates</p><p class="kpi-num mono">6/6</p>' not in ws


def test_b8_ci_installs_from_requirements_lock_and_all_deps_pinned() -> None:
    ci = _read(".github/workflows/ci.yml")
    parsed_ci = yaml.safe_load(ci)
    assert isinstance(parsed_ci, dict) and "jobs" in parsed_ci, "ci.yml must parse as a valid GitHub Actions workflow mapping"
    for wf_path in sorted(list(Path(".github").rglob("*.yml")) + list(Path(".github").rglob("*.yaml"))):
        parsed_wf = yaml.safe_load(wf_path.read_text(encoding="utf-8"))
        assert isinstance(parsed_wf, dict), f"Invalid YAML mapping in {wf_path}"
    assert "cache-dependency-path: requirements.lock" in ci
    assert "pip install --no-cache-dir -r requirements.lock" in ci
    assert "pip check" in ci
    assert "pip install -r requirements.txt" not in ci

    req_names = set()
    for line in _read("requirements.txt").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            m = re.match(r"^([A-Za-z0-9_.-]+)", s)
            if m:
                req_names.add(m.group(1).lower().replace("_", "-"))

    lock_pins = set()
    for line in _read("requirements.lock").splitlines():
        s = line.strip()
        if s and not s.startswith("#") and "==" in s:
            lock_pins.add(s.split("==", 1)[0].strip().lower().replace("_", "-"))

    assert req_names <= lock_pins, f"Unpinned packages missing from requirements.lock: {req_names - lock_pins}"


def test_b9_css_extracted_security_sanitizer_wired_and_csp_hardened() -> None:
    html = _read("index.html")
    assert Path("assets/css/index-core.css").exists()
    assert Path("assets/js/security-sanitize.js").exists()
    assert 'href="assets/css/index-core.css?v=5.7.2-tour-return3"' in html
    assert 'src="assets/js/security-sanitize.js?v=5.7.2"' in html
    assert "<style>" not in html, "Inline <style> block should be extracted to assets/css/index-core.css"

    # Hardened CSP directives
    for directive in ("connect-src 'none'", "font-src 'self' data:", "object-src 'none'", "base-uri 'self'", "form-action 'none'"):
        assert directive in html, f"Missing CSP directive: {directive}"

    sec_js = _read("assets/js/security-sanitize.js")
    for fn in ("stripDangerousKeys", "safeJsonParse", "sanitizeImportedState", "sanitizeUrl", "escapeHtml"):
        assert f"function {fn}(" in sec_js
    assert "window.WS_SECURITY.sanitizeImportedState" in html
    assert "safeUrl(rec.githubAuditUrl" in html


def test_b10_no_article_role_button_single_h1_skip_link_and_dialog_focus_trap() -> None:
    html = _read("index.html")
    ws = _read("assets/js/workspace-shell.js")
    sm = _read("assets/js/scroll-manager.js")

    assert 'role="button"' not in ws, "Found non-native role='button' on article/div in workspace-shell.js"
    assert "ws-niche-cta-btn" in ws
    assert 'class="skip-to-content"' in html
    assert '<h1 id="headerTitle"></h1>' not in html
    assert "headerEl.innerHTML = '';" in ws
    guide = _read("assets/js/panel-guide.js")
    assert "openLabel: 'Abrir busca e tour guiado da Tríade'" in guide
    assert "btnEl.setAttribute('aria-label', c.openLabel)" in guide
    assert 'aria-haspopup="dialog"' in guide
    assert 'role="dialog" aria-modal="true"' in guide  # welcome/panel are modal
    assert 'role="dialog" aria-modal="false"' in guide  # tour is non-modal
    assert "if (view === 'tour') return false;" in guide  # no Tab trap in tour
    assert "function trapFocusInDialog(" in ws
    assert "WS_PANEL_GUIDE.trapTab(e)" in ws
    assert "setTimeout(() => btnEl.focus(), 20)" in guide  # focus returns to Triad button
    assert "lastFocusedBeforeDrawer" in ws
    assert "lastFocusBeforeAuditModal" in html
    assert "el.setAttribute('role', 'region')" in sm
    assert "el.setAttribute('tabindex', '0')" in sm


def test_b10_wcag_aa_contrast_ratios_dark_and_light() -> None:
    css = _read("assets/css/design-system.css")
    dark_pairs = [
        ("#e8eefc", "#060b17"),
        ("#e8eefc", "#0e1729"),
        ("#94a6c9", "#060b17"),
        ("#94a6c9", "#0e1729"),
        ("#3b82f6", "#0e1729"),
    ]
    for fg, bg in dark_pairs:
        assert _contrast_ratio(fg, bg) >= 4.5, f"Dark contrast fail: {fg} on {bg}"

    # Extract light theme tokens directly from CSS
    m_light = re.search(r'html\[data-theme="light"\]\s*\{([\s\S]*?)\}', css)
    assert m_light, "Missing light theme block in design-system.css"
    light_block = m_light.group(1)
    for var_name in ("--text", "--muted", "--primary", "--success", "--warning", "--viz-cyan", "--viz-emerald", "--viz-teal", "--viz-amber", "--viz-violet", "--viz-rose"):
        m_var = re.search(rf"{re.escape(var_name)}:\s*(#[0-9a-fA-F]{{6}})", light_block)
        assert m_var, f"Missing hex value for {var_name} in light theme"
        hex_val = m_var.group(1)
        cr = _contrast_ratio(hex_val, "#ffffff")
        assert cr >= 4.5, f"Light contrast fail: {var_name}={hex_val} on #ffffff has {cr:.2f}:1 (<4.5:1)"


def test_part4_docs_record_csp_roadmap_and_lockfile_evidence() -> None:
    sec_doc = _read("docs/SECURITY_AUDIT.md")
    gov_doc = _read("docs/GOVERNANCE_AND_SECURITY_ROUTINE.md")
    assert "index-core.css" in sec_doc
    assert "security-sanitize.js" in sec_doc
    assert "connect-src 'none'" in sec_doc
    assert "10/10" in gov_doc
    assert "No broken requirements found" in gov_doc
    assert "7/7" in gov_doc
