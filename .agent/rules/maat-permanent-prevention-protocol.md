# Permanent Ma'at Prevention Protocol (Blocking Audit & Anti-Exposure Gate)

**Status:** ACTIVE · PERMANENT · BLOCKING VETO AUTHORITY  
**Role:** **Ma'at (2nd Judge — Independent Auditor with Veto)**  
**Scope:** Every branch, pull request, UI change, data pipeline edit, documentation update, PDF export, README update, and release in `GOMESAI/sihsus-pediatric-observatory`.  
**Seal Rule:** `VERIFIED EVIDENCE` is strictly forbidden while any P0/P1 is open or external validation is ongoing. Default state: **`IN DEVELOPMENT`**.

> **Central Rule:** Truth, child privacy, and scientific rigor outrank visual polish and speed. When beauty and rigor conflict, rigor wins. When speed and proof conflict, proof wins. Facts are never decided by majority vote.

---

## Gate 1 — Hard Freeze & Suppressed-Cell (`<5`) Anti-Exposure (`P0 VETO`)

Every change — even "CSS-only" or "text-only" — MUST verify:
1. Zero changes to raw counts, rates, confidence intervals, denominators, time series, ICD-10 case definitions, residence vs. occurrence classification, or `132/132` monthly scope unless explicitly authorized and scientifically re-audited.
2. **`<5` covers integer counts `0–4`** (`lt5_includes_zero = true`) with full `[0, 4]` interval protection under **`M1` (`suppr. ≥ 0`)** and **`M2` (`suppr. ≥ 5`)**.
3. No exact or derivable `1–4` cell may appear or be narrowed via subtraction, totals, percentages, rates, CIs, chart geometry, **tooltips, hover previews, SVG titles/paths, animations, alt text, ARIA labels, URLs, CSV/JSON exports, READMEs, or diary entries**.
4. **Terminology non-negotiables:** `0–17` = *children and adolescents* (*crianças e adolescentes*), never "children" alone; **`AIH ≠ patient`** on every card/table summary; hospitalization ≠ incidence/prevalence/risk/causality; `MUNIC_RES ≠ MUNIC_MOV`; `X60–X84` never equated automatically to suicide attempts; `U07.1/U07.2 = 0` documented.
5. **Race/color:** unchanged unless rigorously proven with raw dictionary + errata or completely removed under separate authorization.
6. **Threat model (`H1`):** never claim absolute mathematical privacy or rewrite Git history destructively without explicit developer decision.

## Gate 2 — Responsive Breakpoint & Layout Regression Gate (`P0/P1 VETO`)

Every UI/layout change MUST be checked across **all 5 tiers** (never assuming desktop is a scaled-up mobile):
- **`≤480px`** (specifically `320`, `360`, `390`, `430px`): mobile baseline protected — zero horizontal overflow, zero truncated chips/badges, touch targets `≥44px`.
- **`481–768px`** (`768×1024`): clean tablet wrap, no hanging arrows (`→`) or orphan pills.
- **`769–1024px`** (**mandatory check at `1024×768`!**): NO `max-width`/`min-width` cascade clash hiding the sidebar while leaving a `272px` first-column track! Drawer stays active through `1024px`; fixed sidebar activates strictly at **`min-width: 1025px`**.
- **`1025–1440px`** (`1280×800`, `1440×900`): designed desktop composition — left-aligned prose `55–75ch`, horizontal actions, multi-column grids, no stretched-mobile vertical stack, no double stacked centered headers wasting fold height.
- **`>1440px`** (`1920×1080`): proportional widescreen container (`≤1560px`), balanced side breathing room, prose still capped at `68–75ch`.
- **Charts:** verify resize behavior across breakpoints (no mobile-ratio charts stretched on desktop).

## Gate 3 — Animation, Accessibility & Visual Gates (`P1 VETO`)

Every visual effect or component MUST pass **three gates** before shipping:
1. **Readability:** `WCAG 1.4.3 AA` (`≥4.5:1` normal text, `≥3.0:1` large/UI graphics) in **both Dark AND Light themes** — **including `:hover`, `:focus-visible`, and `:active` states!** (Check pastel hover overrides explicitly!)
2. **Performance:** GPU-composited properties only (`transform`/`opacity`), zero heavy continuous blur over large mobile viewports, **smart pause off-screen (`IntersectionObserver`) and tab-hidden (`visibilitychange`)**, and **mobile/desktop parity** (never silently kill a requested animation in `@media (max-width: 600px)`!).
3. **Scientific Tone:** futurism lives in border, icon, transition, and focus — never over numbers, caveats, or `<5` markers. Zero promotional superlatives, zero gamification, zero horror/cartoon icons.
- **Accessibility invariants:** single `<h1>` per page; `1` semantic `<a>` per card/row (zero duplicate `tabindex="-1"` AT links, zero giant card `<a>`, zero clickable `<tr>`); **WCAG 2.5.3 Label in Name** verbatim; AT-safe synthetic click guards (`hasPointerDown` + `e.detail === 0`); copyable body text; **`prefers-reduced-motion: reduce` freezes animations/transitions**; color NEVER carries meaning alone (`@media (forced-colors: active)` + letter/name/scope text).

## Gate 4 — Code, SSOT, Integrity & Cache Gate (`P0/P1 VETO`)

1. All **`pytest`** checks pass **without weakening assertions** to hide a visual regression.
2. **`scripts/verify_release_gates.py`** passes **`7/7` controls** (`SSOT`, `UI hygiene`, `<5` scan, `LGPD/ECA`, `security_guard`, `Markdown links`, `SHA-256 manifest`).
3. **`HEAD` blob SHA-256 parity:** `0` CRLF/LF mismatches across every artifact tracked in `PROJECT_INTEGRITY_MANIFEST.json` before push (prevents Windows-green / Linux-red CI failures).
4. Zero obsolete local caches (`.pytest_cache`, `__pycache__`) or dead superseded code/CSS selectors left behind.
5. **Real Triad seal ONLY** (`assets/brand/triad-seal-in-development.png` derived from `triad-seal-official-reference.jpg`) — never invented, redrawn, or upgraded early.

## Gate 5 — Context, Bilingual Parity & Governance Gate (`P1 VETO`)

1. New verified repo facts override older prompt assumptions (declare explicitly in writing!).
2. **PT-BR & EN parity** verified visually (PT strings are longer — test both!).
3. **Live/real-DOM verification:** confirm exact selectors (`#wsLangPtBtn`, `#wsThemeBtn`, `[data-cover-lens]`) before trusting a capture — **never** accept an EN screenshot labeled as PT or a stale pre-edit screenshot!
4. **Honesty about limits:** declare every item NOT verified (e.g., offline webview, real screen reader, physical phone).
5. **First-person diary:** record stage truthfully with vetoes and caveats (unsealed until Gabriel approves; `APPROVED_THROUGH_ENTRY` preserved).
6. **STOP rule:** Gabriel approves **every** stage before implementation proceeds and is the **only** authority for merge to `main` and `git push`.

---

## Mandatory Ma'at Pre-Merge Sign-Off Template

```markdown
- **Scope Inspected:** [exact files, commits, captures, modes, themes, viewports]
- **NOT Verified:** [explicit list — never omit]
- **Gate 1 (Hard Freeze / <5 Privacy):** PASS | VETO
- **Gate 2 (5-Tier Breakpoints, incl. 1024×768):** PASS | VETO
- **Gate 3 (Animation / AA Dark+Light+Hover / WCAG 2.5.3 / Motion):** PASS | VETO
- **Gate 4 (Tests / 7/7 Gates / 0 Blob Drift / Real Seal / Cleanup):** PASS | VETO
- **Gate 5 (PT/EN Parity / Context / Diary / Approval):** PASS | VETO
- **Open Findings:** P0=? | P1=? | P2=? | P3=?
- **Verdict:** APPROVE | PASS WITH NON-BLOCKING CAVEATS | VETO
- **Seal State:** IN DEVELOPMENT (unchanged)
```
