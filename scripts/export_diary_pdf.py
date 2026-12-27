"""Fail-closed bilingual generator for the chronological PDFs of docs/AUTHOR_DEVELOPMENT_DIARY.md.

Generates two sanitized editions with zero extra Python packages (uses stdlib + local Chromium):
  - docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf (Full Portuguese edition)
  - docs/exports/AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf (English executive & navigation
    companion + bilingual headers + verbatim original PT-BR record for strict fidelity)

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
    "raw_k5_sum5": r"somando\s+`?5`?\s+no\s+total",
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


def _en_companion_block(entry_count: int) -> str:
    return f"""
  <div class="en-companion">
    <h2>English Executive Guide &amp; Chronological Milestones (Companion Overview)</h2>
    <p><strong>Why this edition includes the verbatim Portuguese record:</strong> Per the project's Narrative Integrity Rule (never inventing or paraphrasing author statements as original quotes), this English edition pairs a complete <strong>English executive timeline, governance guide, and bilingual terminology glossary</strong> with the <strong>verbatim original Portuguese diary ({entry_count} entries)</strong> below.</p>
    <table>
      <thead><tr><th>Phase / Entries</th><th>Date Range</th><th>Key Engineering, Epidemiological &amp; Audit Milestones</th></tr></thead>
      <tbody>
        <tr><td><strong>Entries 01–10</strong></td><td>2026-11-28 &rarr; 2026-12-14</td><td>Initial spreadsheet concept replaced by Python/Pandas Extraction Harness (<code>RDMG2401.dbc</code>), stage reconciliation, bilingual EN/PT workspace, SQLite Star Schema, and LGPD/ECA 2-environment <code>&lt;5</code> privacy isolation.</td></tr>
        <tr><td><strong>Entries 11–20</strong></td><td>2026-12-18 &rarr; 2026-12-19</td><td>Full 2015–2025 MG extraction (132/132 DBCs, 14.43M raw rows &rarr; 1.98M pediatric 0–17y), Neutral Bronze layer (<code>DuckDB</code> + <code>Pandera</code>), symmetric A/B/C Niche Hub (Mental Health, Scorpionism, COVID-19), and IBGE Censo 2022 rates.</td></tr>
        <tr><td><strong>Entries 21–42</strong></td><td>2026-12-19 &rarr; 2026-12-21</td><td>Security hardening, <code>requirements.lock</code>, CI gates, removal of client-side PIN copy lock, public-privacy anti-differencing (<code>v2.0.0</code>), Twin Judges protocol, and permanent first-person diary rule (<code>R-DIARY-01</code>).</td></tr>
        <tr><td><strong>Entries 43–62</strong></td><td>2026-12-21 &rarr; 2026-12-23</td><td>Triad of Judges identity (<strong>Ptah</strong> Executor &middot; <strong>Ma'at</strong> Auditor w/ Veto &middot; <strong>Thoth</strong> Signature/Expansion/Public Evidence), <code>0–17</code> ECA terminology harmonization, Neo-Blue <code>IN DEVELOPMENT</code> seal, temporal wave explorer, and Study C <code>2020–2025</code> active window.</td></tr>
        <tr><td><strong>Entries 63–69</strong> <em>(DRAFT)</em></td><td>2026-12-23</td><td>External Manager Audit (<code>P0-1</code>..<code>P0-6</code>, <code>P1-1</code>..<code>P1-10</code>): official <code>RACACOR.CNV</code> dictionary proof (<code>03=Brown/Parda</code>, <code>04=Yellow</code>), filter contract, annual vs. cumulative rates, cross-year <code>&lt;5</code> protection, universe bridge, and <code>VAL_TOT</code> exploratory label.</td></tr>
        <tr><td><strong>Entry 70</strong> <em>(DRAFT)</em></td><td>2026-12-23 &rarr; 2026-12-26</td><td>Alternative Path — 10 Simultaneous Blind Specialist Agents on <code>0695db6</code>, exact interval-feasibility hardening (<code>hi - lo &ge; 2</code>), monthly &times; quarterly anti-differencing, 132 DBC SHA-256 manifest, <code>model.bim</code> parity, and <code>F320</code>/<code>top_category</code> closure.</td></tr>
        <tr><td><strong>Entry 71</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>Independent TabNetBD cross-check (<code>12/12/2026</code> database): Niches A &amp; B inside <code>[0–14, 0–19]</code> in 11/11 years; Niche C divergence above ceiling from 2023 onward <strong>proven</strong> to be <code>DIAG_PRINC</code> primary (<code>3,823</code>, 11/11 inside bounds) vs. <code>DIAG_PRINC &cup; DIAGSEC1..9</code> union (<code>3,992</code>, <code>+169</code> secondary-only). Ma'at recommendation: <code>publish after correction</code>.</td></tr>
        <tr><td><strong>Entries 72–73</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>Dark-theme WCAG AAA <code>--link-accent</code> &amp; <code>a.btn-primary</code> fix, Thoth glass action bars, <code>9&rarr;10</code> diary protocol sync, mirrored PDF buttons in <code>#docs/diary</code>, and official author LinkedIn snapshot (<code>13</code> certs, <code>3</code> courses, <code>8</code> roles, <code>2</code> degrees, <code>2</code> projects, <code>25</code> skills; personal email &amp; recruiter-only fields omitted per LGPD).</td></tr>
        <tr><td><strong>Entry 74</strong> <em>(DRAFT)</em></td><td>2026-12-23 &rarr; 2026-12-26</td><td>External validation history (<code>docs/EXTERNAL_VALIDATION_HISTORY_2026_12_23.md</code>): 3 PDFs &rarr; single branched Google Form (<code>51</code> questions, <code>0</code> responses), <code>20</code> item-by-item corrections (<code>[FACT]</code> vs. <code>[INFERENCE]</code>), <code>2</code> first sends (redacted pending citation consent &amp; LGPD), ongoing organic prospection rules, and PT-BR cert date fix.</td></tr>
        <tr><td><strong>Entry 75</strong> <em>(DRAFT)</em></td><td>2026-12-23 &rarr; 2026-12-26</td><td>Residence &times; Occurrence correction for Studies A/B/C (external observation by Hugo Hoffmann — not peer review): shared <code>core/residence.py</code>, Bronze <code>MUNIC_RES</code> audit (<code>100.00%</code> valid 6-digit), aligned resident rates (B: <code>5,485</code> &rarr; <code>11.04/100k/yr</code>; C union: <code>3,967</code> &rarr; <code>14.64/100k/yr</code>; A: <code>715</code> vs. <code>851</code> <code>A_OCC</code>), cross-surface <code>&lt;5</code> protection, and safe multi-year tables.</td></tr>
        <tr><td><strong>Entry 76</strong> <em>(DRAFT)</em></td><td>2026-12-24 &rarr; 2026-12-26</td><td>External validation Google Form revision (Part 2): track <code>2B</code> expanded <code>5&rarr;10</code> mandatory items (verified live at <code>56</code> questions at that milestone), Student profile split (health/tech/other + optional course), track <code>2C</code> items <code>6–11</code>, track <code>2A</code> dedup &amp; formal PT-BR Q5 rewrite + items <code>6–8</code>, and residence &times; occurrence integration prompt (code later tracked in Entry 75 / <code>01faa3e</code> + UI hotfix <code>8e2027b</code>).</td></tr>
        <tr><td><strong>Entry 77</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>Cover visual audit (desktop <code>1440px</code> &amp; mobile <code>375px</code>, branch <code>feat/cover-menu-ux-audit-thoth</code>, no push): removed hero kicker repetition, integrated single-occurrence blue subtitle (Exec/Tech PT/EN), deduplicated quick actions, fixed scroll shortcut to framed <code>.ws-niche-hub-panel</code>, added MG occurrence/resident qualifiers, synced <code>194</code> tests, cleared Ma'at's round-1 veto, and completed read-only page-by-page audit (28 findings awaiting developer approval).</td></tr>
        <tr><td><strong>Entry 78</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>Complete remediation of all 28 page-by-page audit findings (<code>P1/P2/P3</code>): fixed dead routes (<code>research/methodology</code>, <code>audit/validation-reports</code>), separated grouped routes, consolidated duplicate B/C Q&amp;A, added explicit MG occurrence vs. resident labels &amp; <code>geography</code> A/B/C tables, fixed <code>Escape</code> seal modal &amp; mobile safe-area/horizontal scroll, added CSV <code>basis</code> &amp; wave reset notice, refreshed stale copy/docs, regenerated bilingual PDFs (<code>1–78</code>), and proceeded to merge &amp; push after Ma'at audit.</td></tr>
        <tr><td><strong>Entry 79</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>A/B/C parity &amp; CSS-only neon pass (branch <code>feat/cover-summaries-readme-neon-thoth</code>, no push): added mode-aware Cover Summary (Executive 3 parallel A/B/C cards vs. Technical comparative spec table + audit items), restructured <code>README.md</code> &amp; embedded <code>readmeHtml</code> (EN/PT) with TOC, dated B/C integration note (<code>2026-12-18</code>, <code>7e1b7ec</code>) and verified SciELO/MS references, updated stale premises (<code>core/residence.py</code>, TabNetBD Entry 71, <code>RACACOR.CNV</code>), and added CSS-only travelling neon border across all cover panels (<code>9s</code>, <code>prefers-reduced-motion</code> static fallback).</td></tr>
        <tr><td><strong>Entry 80</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>WP1–WP9 alignment, official Triad seal baseline, neon 1.5&times;, &amp; approved Appendix texts (branch <code>feat/wp2-wp9-seal-neon-align</code>, no push): archived official master seal JPG (<code>assets/brand/triad-seal-official-reference.jpg</code>, <code>331,425</code> B, SHA-256 <code>197943cc...</code>; spec in <code>docs/TRIAD_SEAL_REFERENCE_SPEC.md</code>), centered live seal band (<code>em desenvolvimento</code> in PT, modal Tab focus trap, zero overlap), scaled CSS neon 1.5&times; strictly on the 11 cover panels (<code>2.25px</code>/<code>1.875px</code>, <code>inset -2px</code>, amber balance), solidified topbar, aligned <code>72ch</code> measure &amp; legacy <code>1460px</code> container, applied exact Appendix PT/EN summary texts, and logged WP5 exact reconciliation (zero data changes).</td></tr>
        <tr><td><strong>Entry 81</strong> <em>(DRAFT)</em></td><td>2026-12-26</td><td>Internal voids &amp; orphan-card refinement pass (local branch <code>feat/wp2-wp9-seal-neon-align</code>, no push): stacked <code>overview/stack</code> hero prose at <code>72ch</code> with aligned buttons below, enriched <code>engineering/architecture</code> 6-stage detail cards (Input/Output/Modules/Gate), switched <code>government-brief</code> 8Q grid to balanced 2&times;4 (<code>is-cols-2</code>), spanned orphaned 7th Journey card across full row, added <code>align-items: start</code> to <code>Sex &amp; Flow</code> / <code>.exec-sixq-grid</code> with factual reading note, and converted <code>.site-footer</code> to responsive wrapping grid (zero data changes).</td></tr>
      </tbody>
    </table>
    <p><strong>Bilingual Glossary:</strong> <em>Entrada</em> = Entry &middot; <em>Registro original do autor</em> = Author's original log &middot; <em>Registro t&eacute;cnico verificado</em> = Verified technical record &middot; <em>Reconstru&ccedil;&atilde;o retrospectiva</em> = Retrospective reconstruction &middot; <em>Limita&ccedil;&atilde;o documental</em> = Documentary limitation &middot; <em>Interna&ccedil;&otilde;es</em> = Hospitalizations (AIH billing records, not unique patients) &middot; <em>Supress&atilde;o complementar (<code>supr.</code>)</em> = Complementary suppression preventing reconstruction of <code>&lt;5</code> cells.</p>
  </div>
  <hr />
  <h2>Complete Verbatim Original Record (PT-BR · Entries 1–{entry_count})</h2>
"""


def md_to_html(md: str, sha256_src: str, lang: str = "pt") -> str:
    is_en = lang == "en"
    lines = md.splitlines()
    entries = re.findall(r"^### (Entrada \d+.*)$", md, re.M)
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
        "Chronological Engineering & Audit Diary (EN Companion + PT-BR Record) — SIH/SUS Pediatric Observatory (v5.7.0)"
        if is_en
        else "Diário de Desenvolvimento Cronológico (PT-BR) — SIH/SUS Pediatric Observatory (v5.7.0)"
    )
    banner_html = (
        f"""<div class="cover-banner">
    <span class="tag">SEAL: IN DEVELOPMENT · INTERNAL AUDIT DIARY — NOT PEER REVIEW · EN COMPANION</span>
    <h1>SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)</h1>
    <p><strong>Chronological Development &amp; Audit Diary — English Companion + Verbatim Record (Entries 1–{len(entries)})</strong> · Author: Gabriel Gomes da Silva (<code>GOMESAI</code>) · Version: <code>v5.7.0</code></p>
    <p><strong>Guardrails:</strong> AIH &ne; patient · Hospitalization &ne; incidence · LGPD Art. 14 / ECA privacy (&lt;5 suppressed; zero PII/CNES/N_AIH/oracle equations) · Entries 63–{len(entries)} marked <code>DRAFT — NOT YET DEVELOPER-APPROVED</code>.</p>
    <p><strong>Markdown Source SHA-256:</strong> <code>{sha256_src}</code> · <strong>Other Edition:</strong> <code>AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_PT.pdf</code></p>
  </div>"""
        if is_en
        else f"""<div class="cover-banner">
    <span class="tag">SEAL: IN DEVELOPMENT · DIÁRIO INTERNO DE AUDITORIA — NÃO É REVISÃO POR PARES · PT-BR</span>
    <h1>SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)</h1>
    <p><strong>Diário Cronológico de Desenvolvimento &amp; Auditoria (Entradas 1–{len(entries)})</strong> · Autor: Gabriel Gomes da Silva (<code>GOMESAI</code>) · Versão: <code>v5.7.0</code></p>
    <p><strong>Guardrails:</strong> AIH &ne; paciente · Hospitalização &ne; incidência · Privacidade LGPD Art. 14 / ECA (&lt;5 suprimido; zero PII/CNES/N_AIH/equações-oráculo) · Entradas 63–{len(entries)} marcadas <code>DRAFT — NOT YET DEVELOPER-APPROVED</code>.</p>
    <p><strong>Fonte Markdown SHA-256:</strong> <code>{sha256_src}</code> · <strong>Outra Edição:</strong> <code>AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL_EN.pdf</code></p>
  </div>"""
    )
    toc_title = f"Chronological Table of Contents ({len(entries)} entries)" if is_en else f"Sumário Cronológico ({len(entries)} entradas)"
    en_guide = _en_companion_block(len(entries)) if is_en else ""

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8" />
<title>{page_title}</title>
<style>
  @page {{ size: A4; margin: 16mm 14mm 18mm 14mm; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; color: #0f172a; font-size: 9.5pt; line-height: 1.45; }}
  .cover-banner {{
    border: 2px solid #166534;
    border-left: 8px solid #166534;
    background: #f0fdf4;
    padding: 12px 14px;
    border-radius: 6px;
    margin-bottom: 14px;
  }}
  .cover-banner .tag {{ display:inline-block; background:#fef08a; color:#713f12; font-weight:700; font-size:7.6pt; padding:2px 7px; border-radius:4px; margin-bottom:6px; }}
  .cover-banner h1 {{ margin: 2px 0 4px; font-size: 13.8pt; color: #14532d; border: none; }}
  .cover-banner p {{ margin: 2px 0; font-size: 8.2pt; color: #1e293b; }}
  .en-companion {{ background: #f8fafc; border: 1.5px solid #0284c7; border-left: 6px solid #0284c7; border-radius: 6px; padding: 10px 12px; margin-bottom: 14px; page-break-after: always; }}
  .en-companion h2 {{ margin: 0 0 6px; color: #075985; border-bottom: 1px solid #bae6fd; font-size: 11.5pt; }}
  .toc {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px 14px; margin-bottom: 16px; page-break-after: always; }}
  .toc h2 {{ margin: 0 0 6px; font-size: 11pt; color: #0f172a; }}
  .toc ol {{ margin: 0; padding-left: 18px; font-size: 7.4pt; line-height: 1.38; }}
  .toc a {{ color: #1e3a8a; text-decoration: none; }}
  h1 {{ font-size: 15pt; border-bottom: 2px solid #166534; padding-bottom: 4px; color: #14532d; }}
  h2 {{ font-size: 12pt; color: #166534; border-bottom: 1px solid #cbd5e1; padding-bottom: 2px; margin-top: 14px; page-break-after: avoid; }}
  h3.entry-head {{ font-size: 10pt; color: #0f172a; background: #f1f5f9; border-left: 4px solid #166534; padding: 4px 8px; margin-top: 12px; page-break-after: avoid; }}
  h3 {{ font-size: 10pt; page-break-after: avoid; }}
  p, ul {{ margin: 4px 0 6px; }}
  ul {{ padding-left: 16px; }}
  li {{ margin-bottom: 2px; }}
  blockquote {{ margin: 6px 0; padding: 6px 10px; border-left: 3px solid #ca8a04; background: #fefce8; font-size: 8.8pt; color: #1e293b; }}
  code {{ font-family: Consolas, monospace; font-size: 8.2pt; background: #f1f5f9; padding: 1px 3px; border-radius: 3px; }}
  pre {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 8px; border-radius: 4px; overflow-x: auto; font-size: 7.8pt; white-space: pre-wrap; }}
  table {{ width: 100%; border-collapse: collapse; margin: 8px 0; font-size: 7.8pt; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 4px 5px; text-align: left; vertical-align: top; }}
  th {{ background: #e2e8f0; font-weight: 700; }}
  hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 10px 0; }}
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
            cmd = [
                str(browser),
                "--headless=new",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={out_pdf}",
                hp.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=90)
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
