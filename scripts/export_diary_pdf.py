"""Fail-closed bilingual generator for the chronological PDFs of docs/AUTHOR_DEVELOPMENT_DIARY.md.

Generates two sanitized editions with zero extra Python packages (uses stdlib + local Chromium):
  - docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf (Full Portuguese edition)
  - docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf (English executive & navigation
    companion + bilingual headers + verbatim Entry 71 original English quote + complete record)

Automatically invoked by `python -m acquisition.cli export-diary-pdf --lang both` during every
first-person diary update under docs/DIARY_SYNC_PROTOCOL.md. Fails closed if any PII, local path,
secret token, or anti-oracle <5 leak pattern is detected.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIARY_MD = ROOT / "docs" / "AUTHOR_DEVELOPMENT_DIARY.md"
OUT_DIR = ROOT / "docs" / "exports"
OUT_PDF_PT = OUT_DIR / "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf"
OUT_PDF_EN = OUT_DIR / "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf"

# Entries 1..APPROVED_THROUGH_ENTRY have been reviewed and approved by Gabriel Gomes da Silva.
# Any future entry (> APPROVED_THROUGH_ENTRY) automatically omits the approval seal until reviewed.
APPROVED_THROUGH_ENTRY = 93
APPROVED_DATE_PT = "27/12/2026"
APPROVED_DATE_EN = "2026-12-27"
APPROVED_DATE_BATCH2_PT = "29/12/2026"
APPROVED_DATE_BATCH2_EN = "2026-12-29"

# Verbatim Entry 71 English blockquote — rendered exclusively in the EN PDF edition.
ENTRY_71_PT_QUOTE = (
    "Hoje conferi meu observatório contra o TabNetBD, a nova plataforma oficial de tabulação do SUS. "
    "Os nichos A e B coincidiram com a fonte oficial em todos os anos de 2015 a 2025. "
    "O nicho C coincidiu até 2022 e depois divergiu acima do teto oficial a partir de 2023. "
    "Ainda não sei se o erro está nos arquivos legados, na minha extração ou no novo repositório do governo, "
    "e não vou adivinhar. Encontrar essa divergência não é uma falha do projeto; é a auditoria funcionando "
    "como foi projetada. A verdade nos dados vem antes de defender meus próprios números."
)
ENTRY_71_ORIGINAL_EN_QUOTE = (
    "Today I cross-checked my observatory against TabNetBD, the new official SUS tabulation platform. "
    "Niches A and B matched the official source in every year from 2015 to 2025. "
    "Niche C matched through 2022 and then diverged above the official ceiling from 2023 onward. "
    "I do not yet know whether the error is in legacy files, in my extraction, or in the new government repository, "
    "and I will not guess. Finding this divergence is not a failure of the project; it is the audit working "
    "as designed. Truth in the data comes before defending my own numbers."
)

SAFETY_PATTERNS = {
    "windows_user_path": r"[A-Za-z]:\\Users\\[^\s\"'`]+",
    "email_address": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "cloud_token": r"(?:ghp_|github_pat_|AKIA|AIza|xox[baprs]-)[A-Za-z0-9_\-]{8,}",
    "cnes_numeric_id": r"\bCNES\s*[=:]\s*\d{6,7}\b",
    "naih_13_digits": r"\b\d{13}\b",
    "cep_pattern": r"\b\d{5}-\d{3}\b",
    "subtraction_lt5": r"\b\d+\s*[-−]\s*\d+\s*=\s*[1-4]\b",
    "addition_lt5_leak": r"\b1\s*\+\s*1\s*=\s*2\b",
    "raw_study_a_5_14": r"(?:< ?1a?|< ?1 year|1[–-]4a?|1 to 4 years)[^.\n]{0,12}\b(?:=|:\s*)[`'\"]?(?:5|14)\b",
    "gt96_bound_leak": r">\s*96\s*%\s*local",
    "raw_k5_sum5": r"somando\s+`?5`?\s+no\s+total",
    "never_0_csv_flag": r"\bnever_0\b",
}


def audit_diary_safety(text: str) -> list[str]:
    findings: list[str] = []
    for idx, line in enumerate(text.splitlines(), 1):
        for name, pat in SAFETY_PATTERNS.items():
            if re.search(pat, line, re.I):
                findings.append(f"L{idx} [{name}]")
    return findings


def _inline_md(s: str) -> str:
    esc = html.escape(s, quote=False)
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', esc)
    return esc


def _render_triad_seal_svg(uid: str, size_px: int = 38) -> str:
    """Vector emblem mirroring assets/js/triad-seal.js (locked in IN DEVELOPMENT)."""
    return (
        f'<svg class="triad-seal-svg" width="{size_px}" height="{size_px}" viewBox="0 0 160 160" role="img" '
        f'aria-label="Triad of Judges Seal (IN DEVELOPMENT): SIH/SUS, AIH not equal to Patient, Ptah, Ma\'at, Thoth">'
        f'<defs>'
        f'<radialGradient id="{uid}bg" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#0ea5e9" stop-opacity="0.28"/>'
        f'<stop offset="70%" stop-color="#0284c7" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="#061224" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}neo" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#67e8f9"/>'
        f'<stop offset="50%" stop-color="#00d4ff"/>'
        f'<stop offset="100%" stop-color="#0284c7"/>'
        f'</linearGradient>'
        f'<path id="{uid}top" d="M 22,80 A 58,58 0 1,1 138,80"/>'
        f'<path id="{uid}bot" d="M 20,82 A 60,60 0 0,0 140,82"/>'
        f'</defs>'
        f'<circle cx="80" cy="80" r="76" fill="url(#{uid}bg)"/>'
        f'<circle cx="80" cy="80" r="74" fill="none" stroke="url(#{uid}neo)" stroke-width="2.4" stroke-opacity="0.82"/>'
        f'<circle cx="80" cy="80" r="68" fill="none" stroke="url(#{uid}neo)" stroke-width="1.1" stroke-opacity="0.48"/>'
        f'<text font-size="7.4" font-weight="700" fill="#e0f2fe" letter-spacing="0.8">'
        f'<textPath href="#{uid}top" startOffset="50%" text-anchor="middle">TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT</textPath></text>'
        f'<text font-size="6.8" font-weight="700" fill="#bae6fd" letter-spacing="0.7" opacity="0.95">'
        f'<textPath href="#{uid}bot" startOffset="50%" text-anchor="middle">IN DEVELOPMENT • PTAH • MA\'AT • THOTH</textPath></text>'
        f'<g stroke="url(#{uid}neo)" fill="none" stroke-width="1.4" stroke-opacity="0.62">'
        f'<ellipse cx="80" cy="64" rx="34" ry="20"/>'
        f'<ellipse cx="66" cy="89" rx="34" ry="20" transform="rotate(60 66 89)"/>'
        f'<ellipse cx="94" cy="89" rx="34" ry="20" transform="rotate(-60 94 89)"/>'
        f'</g>'
        f'<g stroke="#67e8f9" fill="none" stroke-width="1.5" opacity="0.88">'
        f'<path d="M43 102 Q 62 66 80 36 Q 98 66 117 102 Q 80 112 43 102"/>'
        f'</g>'
        f'<g transform="translate(80,36)">'
        f'<circle r="11.5" fill="#071830" stroke="url(#{uid}neo)" stroke-width="1.4"/>'
        f'<path d="M-5.5,-2 H5.5 M0,-5.5 V4.5 M-5.5,-2 L-7.5,2.5 H-3.5 Z M5.5,-2 L3.5,2.5 H7.5 Z" fill="none" stroke="#e0f2fe" stroke-width="1.1" stroke-linejoin="round"/>'
        f'</g>'
        f'<g transform="translate(43,102)">'
        f'<circle r="11.5" fill="#071830" stroke="url(#{uid}neo)" stroke-width="1.4"/>'
        f'<path d="M-2,-5.5 H2 V-2 H5.5 V2 H2 V5.5 H-2 V2 H-5.5 V-2 H-2 Z" fill="none" stroke="#e0f2fe" stroke-width="1.1" stroke-linejoin="round"/>'
        f'</g>'
        f'<g transform="translate(117,102)">'
        f'<circle r="11.5" fill="#071830" stroke="url(#{uid}neo)" stroke-width="1.4"/>'
        f'<rect x="-4.5" y="-5.5" width="9" height="11" rx="1.2" fill="none" stroke="#e0f2fe" stroke-width="1.1"/>'
        f'<path d="M-2.5,-2 H2.5 M-2.5,0.5 H2.5 M-2.5,3 H1" stroke="#e0f2fe" stroke-width="1"/>'
        f'</g>'
        f'<path d="M80 52 L102 61 V81 C102 95 80 108 80 108 C80 108 58 95 58 81 V61 Z" fill="#061428" stroke="url(#{uid}neo)" stroke-width="1.8"/>'
        f'<path d="M62 74 H70 L74 65 L79 84 L84 68 L88 74 H98" fill="none" stroke="#67e8f9" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<g fill="#e0f2fe" opacity="0.92">'
        f'<circle cx="72" cy="87" r="3.2"/>'
        f'<path d="M66.5 96 C66.5 91.5 77.5 91.5 77.5 96 Z"/>'
        f'<rect x="83" y="90" width="2.4" height="6" rx="0.6"/>'
        f'<rect x="87" y="87" width="2.4" height="9" rx="0.6"/>'
        f'<rect x="91" y="84" width="2.4" height="12" rx="0.6"/>'
        f'</g>'
        f'</svg>'
    )


def _render_entry_seal_pill(entry_num: int, entry_total: int, is_en: bool) -> str:
    """Render panel-matching Triad Seal footer for approved entries; plain pending tag for future >92."""
    if entry_num > APPROVED_THROUGH_ENTRY:
        label = (
            f"Entry {entry_num}/{entry_total} · Pending author review (seal withheld)"
            if is_en
            else f"Entrada {entry_num}/{entry_total} · Pendente de revisão do autor (sem selo de aprovação)"
        )
        return f'<div class="triad-pending-bar"><span>{html.escape(label)}</span></div>'
    app_date = (
        (APPROVED_DATE_EN if entry_num <= 81 else APPROVED_DATE_BATCH2_EN)
        if is_en
        else (APPROVED_DATE_PT if entry_num <= 81 else APPROVED_DATE_BATCH2_PT)
    )
    svg = _render_triad_seal_svg(f"ts{entry_num}", size_px=28)
    if is_en:
        title = f"IN DEVELOPMENT • Entry {entry_num}/{entry_total} Approved"
        sub = f"Reviewed &amp; approved by author ({app_date}) · Internal audit — not peer review"
    else:
        title = f"em desenvolvimento • Entrada {entry_num}/{entry_total} Aprovada"
        sub = f"Revisado e Aprovado pelo autor ({app_date}) · Auditoria interna — não substitui revisão por pares"
    return (
        f'<div class="triad-seal-pill">'
        f'{svg}'
        f'<div class="triad-seal-meta">'
        f'<strong>{title}</strong>'
        f'<span>{sub}</span>'
        f'</div>'
        f'</div>'
    )


def _en_companion_block(entry_count: int) -> str:
    return f"""
  <div class="en-companion">
    <h2>English Executive Guide &amp; Chronological Milestones (Companion Overview)</h2>
    <p><strong>Author-reviewed status &amp; fidelity note:</strong> Entries <strong>1–{APPROVED_THROUGH_ENTRY}</strong> were reviewed and approved by Gabriel Gomes da Silva (<code>1–81</code> on <code>{APPROVED_DATE_EN}</code>; <code>82–93</code> on <code>{APPROVED_DATE_BATCH2_EN}</code>); Entry <strong>94</strong> is pending author review (seal withheld). The global <strong>Triad of Judges</strong> observatory seal remains strictly in <strong><code>IN DEVELOPMENT</code></strong> while external validation (started <code>2026-12-23</code>, <code>N = 11</code> anonymized responses as of <code>2026-12-29</code>) is ongoing. Per the Narrative Integrity Rule, this English edition pairs an <strong>English executive timeline, governance guide, and glossary</strong> with the <strong>verbatim Entry 71 original English quote</strong> and the complete record below.</p>
    <table>
      <thead><tr><th>Phase / Entries</th><th>Date Range</th><th>Key Engineering, Epidemiological &amp; Audit Milestones</th></tr></thead>
      <tbody>
        <tr><td><strong>Entries 01–10</strong> <em>(Approved)</em></td><td>2026-11-28 &rarr; 2026-12-14</td><td>Initial spreadsheet concept replaced by Python/Pandas Extraction Harness (<code>RDMG2401.dbc</code>), stage reconciliation, bilingual EN/PT workspace, SQLite Star Schema, and LGPD/ECA 2-environment <code>&lt;5</code> privacy isolation.</td></tr>
        <tr><td><strong>Entries 11–20</strong> <em>(Approved)</em></td><td>2026-12-18 &rarr; 2026-12-19</td><td>Full 2015–2025 MG extraction (132/132 DBCs, 14.43M raw rows &rarr; 1.98M pediatric 0–17y), Neutral Bronze layer (<code>DuckDB</code> + <code>Pandera</code>), symmetric A/B/C Niche Hub (Mental Health, Scorpionism, COVID-19), and IBGE Censo 2022 rates.</td></tr>
        <tr><td><strong>Entries 21–42</strong> <em>(Approved)</em></td><td>2026-12-19 &rarr; 2026-12-21</td><td>Security hardening, <code>requirements.lock</code>, CI gates, removal of client-side PIN copy lock, public-privacy anti-differencing (<code>v2.0.0</code>), Twin Judges protocol, and permanent first-person diary rule (<code>R-DIARY-01</code>).</td></tr>
        <tr><td><strong>Entries 43–62</strong> <em>(Approved)</em></td><td>2026-12-21 &rarr; 2026-12-23</td><td>Triad of Judges identity (<strong>Ptah</strong> Executor &middot; <strong>Ma'at</strong> Auditor w/ Veto &middot; <strong>Thoth</strong> Signature/Expansion/Public Evidence), <code>0–17</code> ECA terminology harmonization, Neo-Blue <code>IN DEVELOPMENT</code> seal, temporal wave explorer, and Study C <code>2020–2025</code> active window.</td></tr>
        <tr><td><strong>Entries 63–69</strong> <em>(Approved)</em></td><td>2026-12-23</td><td>External Manager Audit (<code>P0-1</code>..<code>P0-6</code>, <code>P1-1</code>..<code>P1-10</code>): official <code>RACACOR.CNV</code> dictionary proof (<code>03=Brown/Parda</code>, <code>04=Yellow</code>), filter contract, annual vs. cumulative rates, cross-year <code>&lt;5</code> protection, universe bridge, and <code>VAL_TOT</code> exploratory label.</td></tr>
        <tr><td><strong>Entry 70</strong> <em>(Approved)</em></td><td>2026-12-23 &rarr; 2026-12-26</td><td>Alternative Path — 10 Simultaneous Blind Specialist Agents on <code>0695db6</code>, exact interval-feasibility hardening (<code>hi - lo &ge; 2</code>), monthly &times; quarterly anti-differencing, 132 DBC SHA-256 manifest, <code>model.bim</code> parity, and <code>F320</code>/<code>top_category</code> closure.</td></tr>
        <tr><td><strong>Entry 71</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>Independent TabNetBD cross-check (<code>12/12/2026</code> database): Niches A &amp; B inside <code>[0–14, 0–19]</code> in 11/11 years; Niche C divergence above ceiling from 2023 onward <strong>proven</strong> to be <code>DIAG_PRINC</code> primary (<code>3,823</code>, 11/11 inside bounds) vs. <code>DIAG_PRINC &cup; DIAGSEC1..9</code> union (<code>3,992</code>, <code>+169</code> secondary-only). Verbatim original English quote preserved below in Entry 71 (EN edition only).</td></tr>
        <tr><td><strong>Entries 72–73</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>Dark-theme WCAG AAA <code>--link-accent</code> &amp; <code>a.btn-primary</code> fix, Thoth glass action bars, <code>9&rarr;10</code> diary protocol sync, mirrored PDF buttons in <code>#docs/diary</code>, and official author LinkedIn snapshot (<code>13</code> certs, <code>3</code> courses, <code>8</code> roles, <code>2</code> degrees, <code>2</code> projects, <code>25</code> skills; personal email &amp; recruiter-only fields omitted per LGPD).</td></tr>
        <tr><td><strong>Entry 74</strong> <em>(Approved)</em></td><td>2026-12-23 &rarr; 2026-12-26</td><td>External validation history (<code>docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md</code>): 3 PDFs &rarr; single branched Google Form (<code>51</code> questions, <code>0</code> responses), <code>20</code> item-by-item corrections, <code>2</code> first sends (redacted pending citation consent &amp; LGPD), ongoing organic prospection rules, and PT-BR cert date fix.</td></tr>
        <tr><td><strong>Entry 75</strong> <em>(Approved)</em></td><td>2026-12-23 &rarr; 2026-12-26</td><td>Residence &times; Occurrence correction for Studies A/B/C (external observation by Hugo Hoffmann — not peer review): shared <code>core/residence.py</code>, Bronze <code>MUNIC_RES</code> audit (<code>100.00%</code> valid 6-digit), aligned resident rates (B: <code>5,485</code> &rarr; <code>11.04/100k/yr</code>; C union: <code>3,967</code> &rarr; <code>14.64/100k/yr</code>; A: <code>715</code> vs. <code>851</code> <code>A_OCC</code>), cross-surface <code>&lt;5</code> protection, and safe multi-year tables.</td></tr>
        <tr><td><strong>Entry 76</strong> <em>(Approved)</em></td><td>2026-12-24 &rarr; 2026-12-26</td><td>External validation Google Form revision (Part 2): track <code>2B</code> expanded <code>5&rarr;10</code> mandatory items (verified live at <code>56</code> questions at that milestone), Student profile split (health/tech/other + optional course), track <code>2C</code> items <code>6–11</code>, track <code>2A</code> dedup &amp; formal PT-BR Q5 rewrite + items <code>6–8</code>, and residence &times; occurrence integration prompt.</td></tr>
        <tr><td><strong>Entry 77</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>Cover visual audit (desktop <code>1440px</code> &amp; mobile <code>375px</code>): removed hero kicker repetition, integrated single-occurrence blue subtitle (Exec/Tech PT/EN), deduplicated quick actions, fixed scroll shortcut to framed <code>.ws-niche-hub-panel</code>, added MG occurrence/resident qualifiers, synced <code>194</code> tests, cleared Ma'at's round-1 veto, and completed read-only page-by-page audit (28 findings).</td></tr>
        <tr><td><strong>Entry 78</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>Complete remediation of all 28 page-by-page audit findings (<code>P1/P2/P3</code>): fixed dead routes, separated grouped routes, consolidated duplicate B/C Q&amp;A, added explicit MG occurrence vs. resident labels &amp; <code>geography</code> A/B/C tables, fixed <code>Escape</code> seal modal &amp; mobile safe-area/horizontal scroll, added CSV <code>basis</code> &amp; wave reset notice, refreshed docs, and merged after Ma'at audit.</td></tr>
        <tr><td><strong>Entry 79</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>A/B/C parity &amp; CSS-only neon pass: mode-aware Cover Summary (Executive 3 parallel A/B/C cards vs. Technical comparative spec table + audit items), restructured <code>README.md</code> &amp; embedded <code>readmeHtml</code> (EN/PT) with TOC, dated B/C integration note (<code>2026-12-18</code>, <code>7e1b7ec</code>), verified SciELO/MS references, and CSS-only travelling neon border across all cover panels.</td></tr>
        <tr><td><strong>Entry 80</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>WP1–WP9 alignment, official Triad seal baseline, neon 1.5&times;, &amp; approved Appendix texts: archived official master seal JPG (<code>assets/brand/triad-seal-official-reference.jpg</code>, <code>331,425</code> B, SHA-256 <code>197943cc...</code>; spec in <code>docs/TRIAD_SEAL_REFERENCE_SPEC.md</code>), centered live seal band (<code>em desenvolvimento</code> in PT, Tab focus trap), scaled neon 1.5&times; strictly on the 11 cover panels, solidified topbar, and logged WP5 exact reconciliation.</td></tr>
        <tr><td><strong>Entry 81</strong> <em>(Approved)</em></td><td>2026-12-26</td><td>Internal voids &amp; orphan-card refinement pass: stacked <code>overview/stack</code> hero prose at <code>72ch</code> with aligned buttons below, enriched <code>engineering/architecture</code> 6-stage detail cards, balanced 2&times;4 <code>government-brief</code> grid, full-width 7th Journey card, <code>align-items: start</code> on <code>Sex &amp; Flow</code> / <code>.exec-sixq-grid</code>, and responsive wrapping footer grid (zero data changes).</td></tr>
        <tr><td><strong>Entry 82</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>Luminous framing, centered headers across 47 routes, continuous 360&deg; CSS-only neon borders + soft outer halo, shining A/B/C KPI anchors (<code>715</code>/<code>5,515</code>/<code>3,992</code>), derived official <code>IN DEVELOPMENT</code> seal PNG (Option A), mobile <code>320px/375px</code> topbar fix, and structurally parallel <code>README.md</code> + <code>README.pt-BR.md</code> with real neon captures. Approved <code>2026-12-29</code>.</td></tr>
        <tr><td><strong>Entry 83</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>P0 privacy blocker closure (<code>lt5_includes_zero = true</code>, full <code>[0, 4]</code> protection under <code>M1</code> + <code>M2</code>), disjoint <code>RACA_COR</code> blocks, <code>H1</code> historical exposure scope doc, cross-file closure (<code>MAAT-P0-01</code>, <code>MAAT-NEW-P0-01</code>, <code>MAAT-R3-P1-01</code>, <code>MAAT-R5-P1-01</code>), <code>DAX</code>/<code>model.bim</code> parity, and 6 blind audit rounds by <strong>Ma'at</strong> (zero raw <code>1–4</code> values; seal remains <code>IN DEVELOPMENT</code>). Approved <code>2026-12-29</code>.</td></tr>
        <tr><td><strong>Entry 84</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>Patch release <code>v5.7.1</code>: <code>?v=5.7.1</code> cache busting across all 14 CSS/JS assets + HTML revalidation meta tags, SSOT sync (<code>196</code> <code>pytest</code> checks, <code>#docs/build-journal</code> subtitle <code>1–84</code>), <code>CHANGELOG.md</code> <code>[5.7.1]</code>, and post-<code>b0706f2</code> green CI record (<code>CI #98</code>, <code>CodeQL #83</code>, <code>Pages #63</code>). Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 85</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>Unified single niche component (Stage 0 <code>bdfa01f</code> + Stage 1 <code>ab83842</code> &rarr; merged into <code>main</code>): replaced duplicate Executive/Technical summary + Personalized Niche Menu with <code>#unifiedNicheSection</code> (reused on <code>overview/executive-summary</code>), fixed <code>WCAG 1.4.3</code> light-mode hover, <code>WCAG 2.5.3</code> Label in Name, AT-safe click guards, Niche A <code>tCav</code> wording, <code>379</code> duplicate CSS lines &amp; <code>12/12</code> local cache dirs cleaned, <code>prototypes/</code> sandbox retired, READMEs/cover refreshed. Verified <code>196 passed</code>, <code>7/7 gates</code>, Ma'at R2 <code>APPROVE STAGE 1</code>. Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 86</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>Desktop asymmetric layout (<code>&ge;1025px</code> / <code>&gt;1440px</code>), 3 clickable A/B/C <code>&lt;nav&gt;</code> chips, mobile-active GPU rotating COVID-19 SVG (<code>IntersectionObserver</code> + <code>visibilitychange</code> + reduced-motion stop), <code>.badge-indigo</code> dark/light AA fix, and permanent 5-gate Ma'at protocol (<code>c47cd54</code>). Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 87</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>Triad Reform Stage 1 (<code>87879f5</code>): judge self-indictments, Permanent Rules <code>R1–R12</code>, 9 senior subagent charters, single suppression authority <code>src/suppression_authority.py</code> v1.1.0 (coupled <code>M1+M2</code> solver, <code>105</code> justified / <code>0</code> unjustified / <code>0</code> false-in-proofs / <code>17</code> omitted occurrence rates), Study A <code>0–4 = 19</code> merge, R3 upper hatch lanes, and Ma'at-1 R1&rarr;R2&rarr;R3 closure (<code>PASS WITH NON-BLOCKING CAVEATS</code>). Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 88</strong> <em>(Approved)</em></td><td>2026-12-27</td><td>Triad Reform Stage 2 (<code>d79e0ec</code>): saved Portuguese governance guide, rebuilt <code>scale='full'</code> (11/11/6 active points), unlocked verified safe monthly years (A <code>2025</code>, B all 11, C <code>2021/2022</code>) + quarterly aggregations, dynamic runtime Harness banner (<code>R9</code>), explicit escaped Not-Found route (<code>R10</code>), removed remaining <code>10%</code>/<code>14%</code> fake bars (<code>R3</code>), fixed CSV <code>basisStr</code> &amp; SSOT parity (<code>207</code> pytest / <code>241</code> artifacts). Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 89</strong> <em>(Approved)</em></td><td>2026-12-28</td><td>Triad Reform Stage 3 (<code>9e6ae56</code>): fixed <code>MAAT-TR-S2-14</code> Study A rate note (<code>97,905 / 11y</code>) &amp; B/C <code>2024</code> occurrence wording, verified Study A <code>secondary_chapter_v = 0</code> in Bronze (<code>46,134 = 715+4,792+40,627+0</code>) and aligned Card 4 prose with <code>2024 &lt;5</code> mask, closed <code>MAAT-TR-S2-08/09/11/12</code>, rebuilt Comparative <code>2015–2025</code> A/B/C chart (<code>absolute</code> + <code>indexed</code>, non-color dashes/shapes, <code>do NOT sum</code> warning, accessible table), completed PT/EN residue sweep &amp; R3 mini legends, fixed <code>security_guard.py</code> manifest scope (<code>243</code> artifacts). Ma'at R1 <code>VETO</code> fixed &rarr; R2 <code>PASS WITH NON-BLOCKING CAVEATS</code> (<code>P0=0 | P1=0 | P2=0 | P3=4</code>). Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 90</strong> <em>(Approved)</em></td><td>2026-12-28</td><td>Triad Reform Stage 4 (<code>d7ef96c</code>): enforced Permanent Rule <code>R11</code> mobile performance budget (<code>scripts/check_perf_budget.py</code> + <code>tests/test_r11_mobile_perf_budget.py</code>): <code>backdrop-filter</code> <code>4&rarr;2</code> (<code>0</code> on seal pill &amp; all selectors neutralized at <code>&le;768px</code>), active <code>will-change</code> <code>5&rarr;1</code>, <code>infinite</code> <code>17&rarr;14</code>, <code>box-shadow</code> <code>62&rarr;61</code> (ceiling <code>64</code>), <code>stroke-dashoffset</code> keyframes <code>3&rarr;1</code>, unified <code>IntersectionObserver</code> off-screen/tab-hidden pause, <code>2</code> active non-neon <code>content-visibility: auto</code> blocks, plus <code>MAAT-TR-S3-08/-10</code> cleanups (<code>219</code> pytest / <code>245</code> artifacts). Ma'at R1 <code>VETO</code> fixed &rarr; R2 <code>PASS WITH NON-BLOCKING CAVEATS</code>. Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 91</strong> <em>(Approved)</em></td><td>2026-12-28</td><td>Post-push <code>c6be38f</code> parity audit fixes &amp; new validations (<code>f1687fe</code>): replaced <code>&lt;script&gt;</code>/<code>&lt;style&gt;</code> regexes in <code>scripts/check_perf_budget.py</code> with stdlib <code>html.parser.HTMLParser</code> (closing CodeQL alert <code>#5</code> High), relabeled Comparative 2015–2025 meta bar from <code>Denominator:</code> to <code>Total AIHs (never summed):</code> / <code>Index bases (=100):</code>, closed <code>MAAT-TR-S4-07</code>, <code>-09(c)</code>, and <code>-10</code>, and added <code>4</code> regression tests (<code>223</code> pytest / <code>245</code> artifacts / <code>91</code> entries). Ma'at delta audit: <code>PASS WITH NON-BLOCKING CAVEATS</code> (<code>P0=0 | P1=0 | P2=0 | P3=6</code>). Approved <code>2026-12-29</code>; seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 92</strong> <em>(Approved)</em></td><td>2026-12-28 &rarr; 2026-12-29</td><td>Live mobile test fixes across 50 routes (<code>424b0c1</code> &rarr; <code>b8d238e</code> &rarr; <code>99b8163</code>, <code>CI #109</code> / <code>CodeQL #94</code> / <code>Pages #74</code> green, <code>0 Open</code> alerts): Dark mode preserved inside <code>@media print</code> + <code>color-scheme</code> + separated <code>exportBackupBtn</code>; compacted Coverage Matrix badge (<code>2015-01 &rarr; 2025-12</code> + <code>&lt;details&gt;</code>); safe mobile <code>.badge</code> wrap, <code>.hist-year-grid</code>, <code>table-wrap hscroll-scroller</code> + <code>num-nowrap</code>, and <code>320px</code> grids; extracted <code>assets/js/epi-safe-search.js</code> (within R11 budget); closed <code>MAAT-MOB-01..08</code> (<code>227</code> pytest / <code>247</code> artifacts / <code>92</code> entries). <strong>Direct author recheck (<code>2026-12-29</code>):</strong> confirmed active-theme print/download on <strong>iPhone 15 Pro Max</strong> &amp; <strong>PC</strong>. <strong>Authorized technical credit (<code>2026-12-29</code>, live re-verified):</strong> Alexandre da Silva Macedo (Stringhini Varejo Inteligente) reported the two <code>v5.7.1</code> dark-print &amp; CID-10 search issues (&ne; peer review / &ne; endorsement). Android &amp; real screen readers remain unverified. Approved <code>2026-12-29</code>; global seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 93</strong> <em>(Approved)</em></td><td>2026-12-29</td><td>External validation sync from Google Forms (read-only extraction, <code>docs/EXTERNAL_VALIDATION_RESULTS_2026_12_29.md</code>): <strong><code>N = 11</code></strong> responses (<code>2026-12-23 &rarr; 2026-12-28</code>, exact Form==Sheet parity; <code>5</code> sections, <code>73</code> question cards [<code>66</code> core + <code>7</code> optional], <code>74</code> inputs incl. auto email, <code>132</code> columns). Tracks: <strong><code>2A: 9 &middot; 2B: 2 &middot; 2C: 0</code></strong> (critical data-science gap; prospection ongoing). Devices: Mobile <code>7</code>, Both <code>3</code>, Computer <code>1</code>. Open flag: <code>1</code> Track <code>2B</code> response marked Privacy <code>2/5</code> and <code>&lt;5</code> derivability <code>Yes</code> without naming a cell (kept open for follow-up). <strong>Live Form hygiene done (<code>2026-12-29</code>):</strong> Item #8 deduplicated (<code>5</code> options), example <code>v5.7.0 &rarr; v5.7.1</code>, Q20 conditional wording (<code>2B Q10</code> untouched). Anonymization retained (author R12 decision). Approved <code>2026-12-29</code>; global seal stays <code>IN DEVELOPMENT</code>.</td></tr>
        <tr><td><strong>Entry 94</strong> <em>(Pending review)</em></td><td>2026-12-29</td><td>Added bilingual architecture map PDF byte-for-byte (<code>docs/architecture/project-tree-bilingual.pdf</code>, <code>33</code> pp., <code>1,597,487</code> B, SHA-256 <code>f878c1f5...</code>; snapshot <code>v5.7.1</code> / <code>main</code> <code>6f605af</code>, <code>256</code> files, <code>193</code> commits, <code>46</code> merges, Entries <code>1–92</code>). README Option D applied: one top line (map + diary) between badges and cover + short Section 9 subitem (methodology kept out of README body; each README in its own language). Documented known visual/snapshot defects found in the copied PDF without silently altering it, plus snapshot vs. <code>787b6dd</code> lag and <code>UNVERIFIED</code> push times / deleted-branch lifetimes. Pending author review; global seal stays <code>IN DEVELOPMENT</code>.</td></tr>
      </tbody>
    </table>
    <p><strong>Bilingual Glossary:</strong> <em>Entrada</em> = Entry &middot; <em>Registro original do autor</em> = Author's original log &middot; <em>Registro t&eacute;cnico verificado</em> = Verified technical record &middot; <em>Reconstru&ccedil;&atilde;o retrospectiva</em> = Retrospective reconstruction &middot; <em>Limita&ccedil;&atilde;o documental</em> = Documentary limitation &middot; <em>Interna&ccedil;&otilde;es</em> = Hospitalizations (AIH billing records, not unique patients) &middot; <em>Supress&atilde;o complementar (<code>supr.</code>)</em> = Complementary suppression preventing reconstruction of <code>&lt;5</code> cells.</p>
  </div>
  <hr />
  <h2>Complete Record (Entries 1–{entry_count} · Verbatim Entry 71 EN Quote Restored Below)</h2>
"""


def md_to_html(md: str, sha256_src: str, lang: str = "pt") -> str:
    is_en = lang == "en"
    # In the English edition ONLY, restore the verbatim English Entry 71 blockquote.
    if is_en and ENTRY_71_PT_QUOTE in md:
        md = md.replace(ENTRY_71_PT_QUOTE, ENTRY_71_ORIGINAL_EN_QUOTE, 1)

    lines = md.splitlines()
    entries = re.findall(r"^### (Entrada \d+.*)$", md, re.M)
    entry_total = len(entries)
    toc_items = "".join(
        f'<li><a href="#e-{i}">{html.escape(e)}</a></li>'
        for i, e in enumerate(entries, 1)
    )

    out: list[str] = []
    in_code = False
    in_ul = False
    in_table = False
    entry_idx = 0

    def close_lists_and_table() -> None:
        nonlocal in_ul, in_table
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_table:
            out.append("</tbody></table>")
            in_table = False

    for line in lines:
        if line.strip().startswith("```"):
            close_lists_and_table()
            if not in_code:
                out.append("<pre><code>")
                in_code = True
            else:
                out.append("</code></pre>")
                in_code = False
            continue
        if in_code:
            out.append(html.escape(line))
            continue

        stripped = line.strip()
        if not stripped:
            close_lists_and_table()
            continue

        # Replace Markdown Triad seal stamp line with SVG seal pill; render pending bar for unapproved entries (>92)
        if (
            stripped.startswith("> **Selo da Tríade (`IN DEVELOPMENT`)**")
            or re.match(r"^>\s*\*\*Entrada `\d+/\d+`\s*·\s*Pendente de revisão do autor", stripped)
        ) and entry_idx >= 1:
            close_lists_and_table()
            out.append(_render_entry_seal_pill(entry_idx, entry_total, is_en=is_en))
            continue

        if stripped == "---":
            close_lists_and_table()
            out.append("<hr />")
            continue

        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                continue
            if not in_table:
                if in_ul:
                    out.append("</ul>")
                    in_ul = False
                out.append("<table><thead><tr>" + "".join(f"<th>{_inline_md(c)}</th>" for c in cells) + "</tr></thead><tbody>")
                in_table = True
            else:
                out.append("<tr>" + "".join(f"<td>{_inline_md(c)}</td>" for c in cells) + "</tr>")
            continue

        if in_table:
            out.append("</tbody></table>")
            in_table = False

        if stripped.startswith("# "):
            close_lists_and_table()
            out.append(f"<h1>{_inline_md(stripped[2:])}</h1>")
        elif stripped.startswith("## "):
            close_lists_and_table()
            out.append(f"<h2>{_inline_md(stripped[3:])}</h2>")
        elif stripped.startswith("### "):
            close_lists_and_table()
            title = stripped[4:]
            if title.startswith("Entrada "):
                entry_idx += 1
                out.append(f'<h3 id="e-{entry_idx}" class="entry-head">{_inline_md(title)}</h3>')
            else:
                out.append(f"<h3>{_inline_md(title)}</h3>")
        elif stripped.startswith("> "):
            close_lists_and_table()
            out.append(f"<blockquote>{_inline_md(stripped[2:])}</blockquote>")
        elif re.match(r"^[-*]\s+", stripped) or re.match(r"^\d+\.\s+", stripped):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            item = re.sub(r"^(?:[-*]|\d+\.)\s+", "", stripped)
            out.append(f"<li>{_inline_md(item)}</li>")
        else:
            close_lists_and_table()
            out.append(f"<p>{_inline_md(stripped)}</p>")

    close_lists_and_table()

    body = "\n".join(out)
    html_lang = "en" if is_en else "pt-BR"
    page_title = (
        "Chronological Engineering & Audit Diary (EN Companion + Record) — SIH/SUS Pediatric Observatory (v5.7.1)"
        if is_en
        else "Diário de Desenvolvimento Cronológico (PT-BR) — SIH/SUS Pediatric Observatory (v5.7.1)"
    )
    banner_seal = _render_triad_seal_svg("banner", size_px=58)
    banner_html = (
        f"""<div class="cover-banner">
    <div class="banner-top">
      {banner_seal}
      <div>
        <span class="tag">SEAL: IN DEVELOPMENT · ENTRIES 1–{APPROVED_THROUGH_ENTRY} APPROVED · INTERNAL AUDIT — NOT PEER REVIEW</span>
        <h1>SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)</h1>
      </div>
    </div>
    <p><strong>Chronological Development &amp; Audit Diary — English Companion (Entries 1–{entry_total})</strong> · Author: Gabriel Gomes da Silva (<code>GOMESAI</code>) · Version: <code>v5.7.1</code></p>
    <p><strong>Guardrails:</strong> AIH &ne; patient · Hospitalization &ne; incidence · LGPD Art. 14 / ECA privacy (&lt;5 suppressed; zero PII/CNES/N_AIH/oracle equations) · Entries <strong>1–{APPROVED_THROUGH_ENTRY}</strong> reviewed &amp; approved (<code>1–81</code>: {APPROVED_DATE_EN}; <code>82–93</code>: {APPROVED_DATE_BATCH2_EN}); future entries (&gt;{APPROVED_THROUGH_ENTRY}) remain unsealed until reviewed.</p>
    <p><strong>Markdown Source SHA-256:</strong> <code>{sha256_src}</code> · <strong>Other Edition:</strong> <code>AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf</code></p>
  </div>"""
        if is_en
        else f"""<div class="cover-banner">
    <div class="banner-top">
      {banner_seal}
      <div>
        <span class="tag">SELO: IN DEVELOPMENT · ENTRADAS 1–{APPROVED_THROUGH_ENTRY} APROVADAS · AUDITORIA INTERNA — NÃO É REVISÃO POR PARES</span>
        <h1>SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)</h1>
      </div>
    </div>
    <p><strong>Diário Cronológico de Desenvolvimento &amp; Auditoria — Edição PT-BR (Entradas 1–{entry_total})</strong> · Autor: Gabriel Gomes da Silva (<code>GOMESAI</code>) · Versão: <code>v5.7.1</code></p>
    <p><strong>Guardrails:</strong> AIH &ne; paciente · Hospitalização &ne; incidência · Privacidade LGPD Art. 14 / ECA (&lt;5 suprimido; zero PII/CNES/N_AIH/equações-oráculo) · Entradas <strong>1–{APPROVED_THROUGH_ENTRY}</strong> revisadas e aprovadas por mim (<code>1–81</code>: {APPROVED_DATE_PT}; <code>82–93</code>: {APPROVED_DATE_BATCH2_PT}); futuras entradas (&gt;{APPROVED_THROUGH_ENTRY}) ficam sem selo até minha revisão.</p>
    <p><strong>Fonte Markdown SHA-256:</strong> <code>{sha256_src}</code> · <strong>Outra Edição:</strong> <code>AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf</code></p>
  </div>"""
    )
    toc_title = f"Chronological Table of Contents ({entry_total} entries)" if is_en else f"Sumário Cronológico ({entry_total} entradas)"
    en_guide = _en_companion_block(entry_total) if is_en else ""

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8" />
<title>{page_title}</title>
<style>
  @page {{ size: A4; margin: 15mm 13mm 16mm 13mm; }}
  * {{ -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; color: #0f172a; font-size: 9.2pt; line-height: 1.45; }}
  .cover-banner {{
    border: 2px solid #0284c7;
    border-left: 8px solid #061830;
    background: linear-gradient(135deg, #07192f 0%, #0b2442 60%, #061428 100%);
    color: #e0f2fe;
    padding: 13px 15px;
    border-radius: 8px;
    margin-bottom: 14px;
  }}
  .banner-top {{ display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }}
  .cover-banner .tag {{ display:inline-block; background: rgba(14,165,233,0.22); border:1px solid #38bdf8; color:#bae6fd; font-weight:700; font-size:7.3pt; padding:2px 8px; border-radius:999px; margin-bottom:4px; letter-spacing:0.03em; }}
  .cover-banner h1 {{ margin: 2px 0 2px; font-size: 13.4pt; color: #f0f9ff; border: none; padding: 0; }}
  .cover-banner p {{ margin: 2px 0; font-size: 8.0pt; color: #cbd5e1; }}
  .cover-banner code {{ background: rgba(15,23,42,0.72); color: #67e8f9; border: 1px solid rgba(56,189,248,0.28); font-size: 7.4pt; }}
  .en-companion {{ background: #f8fafc; border: 1.5px solid #0284c7; border-left: 6px solid #0284c7; border-radius: 6px; padding: 10px 12px; margin-bottom: 14px; page-break-after: always; }}
  .en-companion h2 {{ margin: 0 0 6px; color: #075985; border-bottom: 1px solid #bae6fd; font-size: 11.2pt; }}
  .toc {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px 14px; margin-bottom: 16px; page-break-after: always; }}
  .toc h2 {{ margin: 0 0 6px; font-size: 11pt; color: #0f172a; }}
  .toc ol {{ margin: 0; padding-left: 18px; font-size: 7.3pt; line-height: 1.38; }}
  .toc a {{ color: #1e3a8a; text-decoration: none; }}
  h1 {{ font-size: 14.5pt; border-bottom: 2px solid #0284c7; padding-bottom: 4px; color: #0c4a6e; }}
  h2 {{ font-size: 11.6pt; color: #075985; border-bottom: 1px solid #cbd5e1; padding-bottom: 2px; margin-top: 14px; page-break-after: avoid; }}
  h3.entry-head {{ font-size: 9.8pt; color: #0f172a; background: #f1f5f9; border-left: 4px solid #0284c7; padding: 4px 8px; margin-top: 11px; page-break-after: avoid; }}
  h3 {{ font-size: 9.8pt; page-break-after: avoid; }}
  p, ul {{ margin: 4px 0 6px; }}
  ul {{ padding-left: 16px; }}
  li {{ margin-bottom: 2px; }}
  blockquote {{ margin: 6px 0; padding: 6px 10px; border-left: 3px solid #ca8a04; background: #fefce8; font-size: 8.6pt; color: #1e293b; }}
  code {{ font-family: Consolas, monospace; font-size: 8.0pt; background: #f1f5f9; padding: 1px 3px; border-radius: 3px; }}
  pre {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 8px; border-radius: 4px; overflow-x: auto; font-size: 7.7pt; white-space: pre-wrap; }}
  table {{ width: 100%; border-collapse: collapse; margin: 8px 0; font-size: 7.6pt; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 4px 5px; text-align: left; vertical-align: top; }}
  th {{ background: #e2e8f0; font-weight: 700; }}
  hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 9px 0; }}
  .triad-seal-pill {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    margin: 4px 0 3px;
    padding: 3px 10px 3px 5px;
    border-radius: 999px;
    border: 1px solid rgba(56, 189, 248, 0.72);
    background: linear-gradient(135deg, #07192f 0%, #0b2442 100%);
    color: #e0f2fe;
    page-break-inside: avoid;
    break-inside: avoid;
    box-shadow: 0 0 5px rgba(14, 165, 233, 0.16);
  }}
  .triad-seal-svg {{ flex-shrink: 0; display: block; }}
  .triad-seal-meta {{ display: flex; flex-direction: column; gap: 0.5px; line-height: 1.2; }}
  .triad-seal-meta strong {{ font-size: 6.7pt; color: #38bdf8; letter-spacing: 0.02em; }}
  .triad-seal-meta span {{ font-size: 5.9pt; color: #cbd5e1; }}
  .triad-pending-bar {{
    display: inline-block;
    margin: 6px 0 4px;
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px dashed #94a3b8;
    background: #f8fafc;
    color: #475569;
    font-size: 7.4pt;
    page-break-inside: avoid;
  }}
</style>
</head>
<body>
  {banner_html}
  {en_guide}
  <div class="toc">
    <h2>{toc_title}</h2>
    <ol>{toc_items}</ol>
  </div>
  {body}
</body>
</html>
"""


def _find_browser() -> Path | None:
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
    ):
        cand = Path(p)
        if cand.exists():
            return cand
    return None


def export_diary_pdfs(lang: str = "both") -> dict[str, str]:
    md_bytes = DIARY_MD.read_bytes()
    md_text = md_bytes.decode("utf-8")
    findings = audit_diary_safety(md_text)
    if findings:
        raise RuntimeError("DIARY_SAFETY_FAIL: " + ", ".join(findings))

    browser = _find_browser()
    if browser is None:
        raise RuntimeError("No headless Chrome/Edge binary found.")

    src_sha = hashlib.sha256(md_bytes).hexdigest()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = []
    if lang in ("pt", "both"):
        targets.append(("pt", OUT_PDF_PT))
    if lang in ("en", "both"):
        targets.append(("en", OUT_PDF_EN))

    outputs: dict[str, str] = {}
    with tempfile.TemporaryDirectory() as td:
        for code, out_pdf in targets:
            hp = Path(td) / f"diary_{code}.html"
            hp.write_text(md_to_html(md_text, src_sha, lang=code), encoding="utf-8")
            prof_dir = Path(td) / f"prof_{code}"
            prof_dir.mkdir(parents=True, exist_ok=True)
            cmd = [
                str(browser),
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                f"--user-data-dir={prof_dir}",
                "--no-pdf-header-footer",
                f"--print-to-pdf={out_pdf}",
                hp.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=180)
            if res.returncode != 0 or not out_pdf.exists():
                raise RuntimeError(f"PDF_EXPORT_FAIL ({code}) rc={res.returncode}: {res.stderr}")
            pdf_sha = hashlib.sha256(out_pdf.read_bytes()).hexdigest()
            outputs[code] = f"{out_pdf.relative_to(ROOT).as_posix()} ({out_pdf.stat().st_size} bytes, SHA-256={pdf_sha})"
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Run fail-closed safety audit only.")
    parser.add_argument("--lang", choices=("pt", "en", "both"), default="both", help="PDF language edition to generate.")
    args = parser.parse_args()

    md_text = DIARY_MD.read_bytes().decode("utf-8")
    findings = audit_diary_safety(md_text)
    if findings:
        print("DIARY_SAFETY_FAIL:", ", ".join(findings), file=sys.stderr)
        return 1
    print(f"DIARY_SAFETY_OK: 0 findings ({len(md_text.splitlines())} lines)")
    if args.check:
        return 0

    try:
        outputs = export_diary_pdfs(lang=args.lang)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    for code, info in outputs.items():
        print(f"WROTE_PDF_{code.upper()}: {info}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
