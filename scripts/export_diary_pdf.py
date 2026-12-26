"""Fail-closed generator for the sanitized, chronological PDF of docs/AUTHOR_DEVELOPMENT_DIARY.md.

Uses Python stdlib + local headless Chromium (Chrome or Edge) so zero extra Python
packages are added to requirements.lock. Refuses to generate the PDF if any PII,
local filesystem path, secret token, or anti-oracle <5 leak pattern is detected.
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
OUT_PDF = ROOT / "docs" / "exports" / "AUTHOR_DEVELOPMENT_DIARY_CHRONOLOGICAL.pdf"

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


def md_to_html(md: str, sha256_src: str) -> str:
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
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<title>Diário de Desenvolvimento Cronológico — SIH/SUS Pediatric Observatory (v5.7.0)</title>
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
  .cover-banner .tag {{ display:inline-block; background:#fef08a; color:#713f12; font-weight:700; font-size:7.8pt; padding:2px 7px; border-radius:4px; margin-bottom:6px; }}
  .cover-banner h1 {{ margin: 2px 0 4px; font-size: 14pt; color: #14532d; border: none; }}
  .cover-banner p {{ margin: 2px 0; font-size: 8.4pt; color: #1e293b; }}
  .toc {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px 14px; margin-bottom: 16px; page-break-after: always; }}
  .toc h2 {{ margin: 0 0 6px; font-size: 11pt; color: #0f172a; }}
  .toc ol {{ margin: 0; padding-left: 18px; columns: 1; font-size: 7.4pt; line-height: 1.38; }}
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
  <div class="cover-banner">
    <span class="tag">SEAL: IN DEVELOPMENT · INTERNAL AUDIT DIARY — NOT PEER REVIEW</span>
    <h1>SIH/SUS Pediatric Hospitalization Observatory (0–17y, 2015–2025)</h1>
    <p><strong>Diário Cronológico de Desenvolvimento &amp; Auditoria (Entradas 1–{len(entries)})</strong> · Autor: Gabriel Gomes da Silva (<code>GOMESAI</code>) · Versão: <code>v5.7.0</code></p>
    <p><strong>Guardrails:</strong> AIH ≠ paciente · Hospitalização ≠ incidência · Privacidade LGPD Art. 14 / ECA (&lt;5 suprimido; zero PII/CNES/N_AIH/equações-oráculo) · Entradas 63–71 marcadas <code>DRAFT — NOT YET DEVELOPER-APPROVED</code>.</p>
    <p><strong>Fonte Markdown SHA-256:</strong> <code>{sha256_src}</code></p>
  </div>
  <div class="toc">
    <h2>Sumário Cronológico ({len(entries)} entradas)</h2>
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Run fail-closed safety audit only.")
    args = parser.parse_args()

    md_bytes = DIARY_MD.read_bytes()
    md_text = md_bytes.decode("utf-8")
    findings = audit_diary_safety(md_text)
    if findings:
        print("DIARY_SAFETY_FAIL:", ", ".join(findings), file=sys.stderr)
        return 1
    print(f"DIARY_SAFETY_OK: 0 findings ({len(md_text.splitlines())} lines)")
    if args.check:
        return 0

    browser = _find_browser()
    if browser is None:
        print("ERROR: No headless Chrome/Edge binary found.", file=sys.stderr)
        return 2

    src_sha = hashlib.sha256(md_bytes).hexdigest()
    html_doc = md_to_html(md_text, src_sha)
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / "diary.html"
        hp.write_text(html_doc, encoding="utf-8")
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            hp.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        if res.returncode != 0 or not OUT_PDF.exists():
            print(f"PDF_EXPORT_FAIL rc={res.returncode}: {res.stderr}", file=sys.stderr)
            return 3
    pdf_sha = hashlib.sha256(OUT_PDF.read_bytes()).hexdigest()
    print(f"WROTE_PDF: {OUT_PDF.relative_to(ROOT)} ({OUT_PDF.stat().st_size} bytes, SHA-256={pdf_sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
