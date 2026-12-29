"""Deterministic mobile performance budget checker (Permanent Rule R11).

Measures static asset and CSS/GPU budgets directly from repository source bytes and
fails closed if any ceiling regresses beyond the verified Stage 4 baseline.
Physical mobile GPU/FPS and screen readers remain outside static measurement and
must be reported separately as unverified until run on real hardware.
"""

from __future__ import annotations

from html.parser import HTMLParser
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Verified Stage 4 R11 ceilings (baseline at 9e6ae56 -> Stage 4 targets)
BUDGETS = {
    "index_html_max_bytes": 720_000,         # single-file compat with 34 static tests + dashboard_sync.py
    "inline_js_max_bytes": 705_000,          # incl. 267 KB DEFAULT_HARNESS_SNAPSHOT (open future modularization)
    "infinite_animations_max": 14,           # down from 17 (-3: duplicate wsNeonOrbit + non-composited ECG/synapse)
    "box_shadow_max": 64,                    # desktop baseline 62 -> 61 active rules (+ mobile 1-layer override)
    "backdrop_filter_max": 2,                # down from 4 (0 on seal pill; 0 on mobile <=768px)
    "active_will_change_max": 1,             # down from 5 active (scoped only to visible .ico-slow-spin)
    "content_visibility_auto_min": 2,        # 2 active non-neon selector blocks (dead overridden .ws-portal-card removed)
    "stroke_dashoffset_keyframes_max": 1,    # down from 3 (removed wsTriadEcg & wsTriadSynapse loops)
    "canvas_elements_max": 0,                # SVG-only observatory; no DPR-scaled canvas rasterizer
}


def _strip_css_comments(css: str) -> str:
    return re.sub(r"/\*[\s\S]*?\*/", "", css)


def _extract_brace_block(css: str, start_brace_idx: int) -> tuple[str, int]:
    """Return (inner_body, end_idx_exclusive) for the brace pair starting at start_brace_idx."""
    depth = 0
    for i in range(start_brace_idx, len(css)):
        ch = css[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return css[start_brace_idx + 1 : i], i + 1
    return css[start_brace_idx + 1 :], len(css)


def _iter_css_blocks(css: str, header_re: re.Pattern[str]) -> list[tuple[str, str]]:
    """Yield (matched_header, full_brace_balanced_body) pairs after stripping comments."""
    clean = _strip_css_comments(css)
    out: list[tuple[str, str]] = []
    pos = 0
    while True:
        m = header_re.search(clean, pos)
        if not m:
            break
        brace_idx = clean.find("{", m.end() - 1)
        if brace_idx == -1:
            break
        body, end_idx = _extract_brace_block(clean, brace_idx)
        out.append((m.group(0).strip(), body))
        pos = end_idx
    return out


class _TagContentExtractor(HTMLParser):
    """Stdlib HTMLParser collecting inline <script> (without src) and <style> bodies (no tag regex)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._active: str | None = None
        self._buf: list[str] = []
        self.inline_scripts: list[str] = []
        self.styles: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t == "script":
            has_src = any((k or "").lower() == "src" for k, _v in attrs)
            if not has_src:
                self._active = "script"
                self._buf = []
        elif t == "style":
            self._active = "style"
            self._buf = []

    def handle_data(self, data: str) -> None:
        if self._active is not None:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if self._active == t:
            body = "".join(self._buf)
            if t == "script":
                self.inline_scripts.append(body)
            elif t == "style":
                self.styles.append(body)
            self._active = None
            self._buf = []


def extract_inline_scripts(html_text: str) -> list[str]:
    """Return raw bodies of all inline <script> tags (excluding tags with a src attribute)."""
    parser = _TagContentExtractor()
    parser.feed(html_text)
    parser.close()
    return parser.inline_scripts


def extract_inline_styles(text: str) -> list[str]:
    """Return raw bodies of all <style> elements using stdlib HTMLParser."""
    parser = _TagContentExtractor()
    parser.feed(text)
    parser.close()
    return parser.styles


def find_stroke_dashoffset_keyframes(css: str) -> list[str]:
    """Parse full brace-balanced @keyframes (incl. vendor-prefixed/uppercase) for stroke-dashoffset."""
    hits: list[str] = []
    hdr_re = re.compile(r"@(?:-\w+-)?keyframes\s+([A-Za-z0-9_-]+)\s*\{", re.I)
    for header, body in _iter_css_blocks(css, hdr_re):
        if re.search(r"\bstroke-dashoffset\s*:", body, re.I):
            m = re.search(r"@(?:-\w+-)?keyframes\s+([A-Za-z0-9_-]+)", header, re.I)
            if m:
                hits.append(m.group(1))
    return hits


def _find_backdrop_filter_selectors(css: str) -> set[str]:
    """Return every CSS selector that declares an active (non-none) backdrop-filter."""
    clean = _strip_css_comments(css)
    sels: set[str] = set()
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", clean):
        sel_text, body = m.group(1).strip(), m.group(2)
        for val in re.findall(r"(?:-webkit-)?backdrop-filter\s*:\s*([^;}]+)", body, re.I):
            if not val.strip().lower().startswith("none"):
                for part in sel_text.split(","):
                    p = part.strip()
                    if p and not p.startswith("@"):
                        sels.add(p)
    return sels


_VIRION_DISABLE_RE = re.compile(
    r"(?:animation(?:-name)?\s*:\s*none\b|animation-play-state\s*:\s*paused\b|animation-duration\s*:\s*0(?:\.0+)?m?s\b)",
    re.I,
)


def _check_mobile_768_block(ws_css: str, required_bf_selectors: set[str]) -> tuple[bool, bool, list[str]]:
    """Inspect brace-balanced mobile @media blocks for backdrop-filter neutralization & virion spin."""
    mobile_768_blocks = _iter_css_blocks(ws_css, re.compile(r"@media\s*\(\s*max-width\s*:\s*768px\s*\)\s*\{", re.I))
    neutralized: set[str] = set()
    for _hdr, body in mobile_768_blocks:
        for rm in re.finditer(r"([^{}]+)\{([^{}]*)\}", body):
            sel_text, decls = rm.group(1).strip(), rm.group(2)
            parts = {p.strip() for p in sel_text.split(",") if p.strip()}
            if re.search(r"(?:-webkit-)?backdrop-filter\s*:\s*none\b", decls, re.I):
                neutralized.update(parts)

    # Guard .ico-slow-spin across all mobile breakpoints (<=768, <=600, <=480) & disable forms (MAAT-TR-S4-10)
    all_mobile_blocks = _iter_css_blocks(
        ws_css,
        re.compile(r"@media\s*\(\s*max-width\s*:\s*(?:768|600|480)px\s*\)\s*\{", re.I),
    )
    virion_disabled = False
    for _hdr, body in all_mobile_blocks:
        for rm in re.finditer(r"([^{}]+)\{([^{}]*)\}", body):
            sel_text, decls = rm.group(1).strip(), rm.group(2)
            parts = {p.strip() for p in sel_text.split(",") if p.strip()}
            if ".ico-slow-spin" in parts and _VIRION_DISABLE_RE.search(decls):
                virion_disabled = True

    missing = sorted(required_bf_selectors - neutralized)
    return (len(mobile_768_blocks) > 0 and len(missing) == 0), (not virion_disabled), missing


def _count_prop(clean_css: str, prop_re: str, skip_prefix: str | None = None) -> int:
    cnt = 0
    for val in re.findall(prop_re, clean_css, re.I):
        v = val.strip().lower()
        if skip_prefix and v.startswith(skip_prefix):
            continue
        cnt += 1
    return cnt


def measure_budget(root: Path = ROOT) -> dict:
    html_p = root / "index.html"
    html = html_p.read_text(encoding="utf-8")
    inline_scripts = extract_inline_scripts(html)
    inline_js_bytes = sum(len(s.encode("utf-8")) for s in inline_scripts)

    css_files = sorted((root / "assets/css").glob("*.css"))
    css_bytes = sum(p.stat().st_size for p in css_files)
    js_files = sorted((root / "assets/js").glob("*.js"))
    js_bytes = sum(p.stat().st_size for p in js_files)

    infinite = 0
    box_shadow = 0
    backdrop = 0
    will_change = 0
    cv_auto = 0
    dashoffset_names: list[str] = []
    bf_selectors: set[str] = set()

    for p in css_files:
        raw = p.read_text(encoding="utf-8")
        clean = _strip_css_comments(raw)
        infinite += len(re.findall(r"\binfinite\b", clean))
        box_shadow += _count_prop(clean, r"box-shadow\s*:\s*([^;}]+)", "none")
        backdrop += _count_prop(clean, r"(?:-webkit-)?backdrop-filter\s*:\s*([^;}]+)", "none")
        will_change += _count_prop(clean, r"will-change\s*:\s*([^;}]+)", "auto")
        cv_auto += len(re.findall(r"content-visibility\s*:\s*auto\b", clean, re.I))
        dashoffset_names.extend(find_stroke_dashoffset_keyframes(raw))
        bf_selectors.update(_find_backdrop_filter_selectors(raw))

    # Also scan <style> blocks (via HTMLParser) and inline style="..." in HTML/JS for active backdrop-filter / will-change
    for p in [html_p] + js_files:
        txt = p.read_text(encoding="utf-8")
        for style_body in extract_inline_styles(txt):
            sc = _strip_css_comments(style_body)
            backdrop += _count_prop(sc, r"(?:-webkit-)?backdrop-filter\s*:\s*([^;}]+)", "none")
            will_change += _count_prop(sc, r"will-change\s*:\s*([^;}]+)", "auto")
        for st_val in re.findall(r'style\s*=\s*"([^"]*)"', txt, re.I):
            backdrop += _count_prop(st_val, r"(?:-webkit-)?backdrop-filter\s*:\s*([^;}]+)", "none")
            will_change += _count_prop(st_val, r"will-change\s*:\s*([^;}]+)", "auto")

    ws_css_clean = _strip_css_comments((root / "assets/css/workspace.css").read_text(encoding="utf-8"))
    ds_css_clean = _strip_css_comments((root / "assets/css/design-system.css").read_text(encoding="utf-8"))
    ws_js = (root / "assets/js/workspace-shell.js").read_text(encoding="utf-8")

    mobile_bf_ok, mobile_virion_ok, missing_mobile_bf = _check_mobile_768_block(ws_css_clean, bf_selectors)

    canvas_count = len(re.findall(r"<canvas\b", html, re.I))
    has_dpr = any("devicePixelRatio" in p.read_text(encoding="utf-8") for p in [html_p] + js_files)

    metrics = {
        "index_html_bytes": html_p.stat().st_size,
        "inline_js_bytes": inline_js_bytes,
        "external_js_bytes": js_bytes,
        "external_css_bytes": css_bytes,
        "infinite_animations": infinite,
        "box_shadow_rules": box_shadow,
        "backdrop_filter_rules": backdrop,
        "backdrop_filter_selectors": sorted(bf_selectors),
        "mobile_missing_backdrop_neutralization": missing_mobile_bf,
        "active_will_change_rules": will_change,
        "content_visibility_auto_blocks": cv_auto,
        "stroke_dashoffset_keyframes": len(dashoffset_names),
        "stroke_dashoffset_keyframe_names": dashoffset_names,
        "canvas_elements": canvas_count,
        "uses_device_pixel_ratio": has_dpr,
        "offscreen_observer_pauses_neon_and_seal": (
            "dataset.perfOffscreen" in ws_js
            and '[data-perf-offscreen="true"]::after' in ws_css_clean
            and ".ws-neon-panel, .pub-hero, .pub-card" in ws_js
            and ".ico-pulse-stroke" in ws_js
            and ".ico-amber-sweep" in ws_js
        ),
        "mobile_disables_backdrop_filter": mobile_bf_ok,
        "mobile_keeps_virion_spin_active": (
            mobile_virion_ok
            and ".ico-slow-spin" in ws_css_clean
            and "animation: icoSlowSpin 16s linear infinite" in ws_css_clean
        ),
        "tab_hidden_pauses_hairline": 'html[data-tab-hidden="true"] .thoth-diary-bar::before' in ds_css_clean,
    }

    violations: list[str] = []
    if metrics["index_html_bytes"] > BUDGETS["index_html_max_bytes"]:
        violations.append(f"index.html {metrics['index_html_bytes']} > {BUDGETS['index_html_max_bytes']}")
    if metrics["inline_js_bytes"] > BUDGETS["inline_js_max_bytes"]:
        violations.append(f"inline JS {metrics['inline_js_bytes']} > {BUDGETS['inline_js_max_bytes']}")
    if metrics["infinite_animations"] > BUDGETS["infinite_animations_max"]:
        violations.append(f"infinite animations {metrics['infinite_animations']} > {BUDGETS['infinite_animations_max']}")
    if metrics["box_shadow_rules"] > BUDGETS["box_shadow_max"]:
        violations.append(f"box-shadow {metrics['box_shadow_rules']} > {BUDGETS['box_shadow_max']}")
    if metrics["backdrop_filter_rules"] > BUDGETS["backdrop_filter_max"]:
        violations.append(f"backdrop-filter {metrics['backdrop_filter_rules']} > {BUDGETS['backdrop_filter_max']}")
    if metrics["active_will_change_rules"] > BUDGETS["active_will_change_max"]:
        violations.append(f"will-change {metrics['active_will_change_rules']} > {BUDGETS['active_will_change_max']}")
    if metrics["content_visibility_auto_blocks"] < BUDGETS["content_visibility_auto_min"]:
        violations.append(f"content-visibility:auto {metrics['content_visibility_auto_blocks']} < {BUDGETS['content_visibility_auto_min']}")
    if metrics["stroke_dashoffset_keyframes"] > BUDGETS["stroke_dashoffset_keyframes_max"]:
        violations.append(f"stroke-dashoffset keyframes {metrics['stroke_dashoffset_keyframes']} > {BUDGETS['stroke_dashoffset_keyframes_max']}")
    if metrics["canvas_elements"] > BUDGETS["canvas_elements_max"]:
        violations.append(f"canvas elements {metrics['canvas_elements']} > {BUDGETS['canvas_elements_max']}")
    if not mobile_bf_ok:
        violations.append(f"mobile <=768px missing backdrop-filter:none for: {missing_mobile_bf}")
    for bool_key in (
        "offscreen_observer_pauses_neon_and_seal",
        "mobile_keeps_virion_spin_active",
        "tab_hidden_pauses_hairline",
    ):
        if not metrics[bool_key]:
            violations.append(f"missing required R11 guardrail: {bool_key}")

    return {
        "rule": "R11",
        "passed": len(violations) == 0,
        "budgets": BUDGETS,
        "metrics": metrics,
        "violations": violations,
        "unverified_scope": (
            "Physical mobile GPU/FPS throttling (e.g., iPhone 15 Pro Max / Android) and real "
            "screen readers cannot be measured statically; verify on device after deployment."
        ),
    }


def main() -> int:
    rep = measure_budget()
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
