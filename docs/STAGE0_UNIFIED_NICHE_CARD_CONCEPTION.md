# Stage 0 — Conception Simulation: Unified Niche Card (Executive & Technical)

**Status:** `STAGE 0 — CONCEPTION ONLY (STOPPED FOR GABRIEL'S CONFIRMATION)`  
**Branch:** `design/stage0-unified-niche-card` (branched from `main` @ `3a4c44e`, **local only — NOT merged, NOT pushed**)  
**Seal State:** **`IN DEVELOPMENT`** *(unchanged)*  
**Governance:** Guided external review revised by the developer (Gabriel Gomes Da Silva). Triad roles: **Thoth** (conception, modeling, texts, visual language) · **Ma'at** (independent blind audit with veto) · **Ptah** (future Stage 1 execution after Gabriel's confirmation).  
**Prototype:** `prototypes/stage0-unified-niche-card/index.html` (standalone, zero production files modified)

> **Hard Freeze confirmation:** Zero data, numbers, rates, CIs, denominators, `<5` suppression logic, `core/`, `studies/`, `src/`, `index.html`, `assets/*`, `PROJECT_INTEGRITY_MANIFEST.json`, or `docs/AUTHOR_DEVELOPMENT_DIARY.md` files were modified in Stage 0.

---

## 1. Declared Scope & Verified Facts vs. Prompt Premises

### Files Opened (Read-Only Inspection)
- `assets/js/workspace-shell.js` (lines `831–1265`, `1917`, `3070–3120`)
- `assets/css/workspace.css` (lines `1–120`, `670–795`, `1935–2852`)
- `assets/css/design-system.css` (token extraction via script)
- `assets/js/niche-icons.js` (lines `1–100`)
- `scripts/verify_release_gates.py` (lines `1–200`, `260–345`)
- `tests/test_part5_text_science_and_final_audit.py` (search hits `93–108`)

### Verified Factual Corrections & Latent Production Drifts Found
1. **Test count truth (`196` vs `194` cited in prompt):** Current `main` (`3a4c44e`, `v5.7.1`) collects and passes **`196` automated `pytest` tests** (2 tests were added after the prompt draft). Stage 1 will target **`196` passed** (never downgrade to 194).
2. **Duplicate caller discovered (`workspace-shell.js:1917`):** `renderModeSummaryPanel()` is invoked on **two** routes — the Cover (`idAttr: 'coverModeSummary'`) **and** `overview/executive-summary` (`idAttr: 'execSummaryModePanel'`). Stage 1 must reuse the exact same unified component on both routes so zero duplicate surfaces survive.
3. **Fallback artifact drift (`workspace-shell.js:839`):** Hardcoded fallback `shaTotal` is `219`, while `PROJECT_PROFILE_CONFIG.manifestArtifactCount` is **`222`**. Stage 1 should sync/remove the stale fallback literal.
4. **CTA label/casing drifts in current production:**
   - EN Technical menu uses `Inspect Niche A/B/C →` (`workspace-shell.js:1144,1164,1184`), while PT Technical uses `Auditar Nicho A/B/C →`. Unified spec adopts **`Open Niche A/B/C audit →`** (`EN`) / **`Abrir auditoria do Nicho A/B/C →`** (`PT`) on Technical table rows, and **`Explore Niche A/B/C →`** / **`Explorar Nicho A/B/C →`** on Executive cards (fixing lowercase `Explorar nicho A` in the old summary).
5. **Contrast defects caught on existing tokens (fixed in Stage 0 CSS overrides):**
   - Light mode `--niche-b` (`#d97706`) on `#ffffff` = **`3.19:1`** (fails AA normal text) → Stage 0 text uses **`#92400e`** (`6.84:1` on `#fffbeb` / `#b45309` `5.02:1` on `#ffffff`).
   - Light mode `--niche-c` (`#059669`) on `#ffffff` = **`3.77:1`** (fails AA normal text) → Stage 0 text uses **`#065f46`** / **`#047857`** (`5.48:1`).
   - Dark mode `--viz-indigo` (`#6366f1`) on `#0e1729` = **`4.01:1`** (fails AA normal text) → Stage 0 text uses **`#818cf8`** (`6.00:1`).
   - Dark mode `--niche-a` (`#a855f7`) on `#0e1729` = **`4.52:1`** (borderline) → Stage 0 text uses **`#c084fc`** (`6.77:1`).
   - Neon **borders** keep the original identity tokens (`--niche-a/b/c`, `--viz-indigo`, `--viz-cyan`) — futurism lives strictly in border, icon, transition, and focus, never over readable text/numbers/caveats.
6. **Existing test coupling for Stage 1:** `tests/test_part5_text_science_and_final_audit.py` lines **`93–112`** assert `coverNicheHub`, `ws-niche-hub-panel`, `coverModeSummary`, `"Resumo executivo integrado: três nichos, de 0 a 17 anos"`, `"Resumo Técnico & Auditoria · Pipeline, Definições e Pendências"`, and `"MODO TÉCNICO ATIVO EM TODO O PAINEL"`. Stage 0 preserves `"MODO TÉCNICO ATIVO EM TODO O PAINEL"` verbatim (`workspace-shell.js:852`); Stage 1 will deliberately update the structural and title assertions to verify the **single unified component** (`unifiedNicheSection`, using `<h2>` on the real Cover since Cover already renders `<h1>`) and add negative assertions proving the duplicate menu is gone in both modes.

---

## 2. Before vs. After Architecture

```mermaid
flowchart LR
  subgraph BEFORE["Before (v5.7.1 Live — Duplicate Surfaces)"]
    direction TB
    B1["Cover Summary Panel (coverModeSummary)<br/>Exec: button-only CTA | Tech: non-clickable table"]
    B2["Personalized Niche Menu (coverNicheHub)<br/>Whole-card click + Inspect/Explore CTA"]
    B1 -->|same 3 routes| R1["#research/niche-mental-health<br/>#research/niche-scorpionism<br/>#research/niche-covid19"]
    B2 -->|same 3 routes| R1
  end

  subgraph AFTER["After (Stage 0 Unified Conception — 1 Source)"]
    direction TB
    A1["Single Unified Component (unifiedNicheSection)<br/>Exec: 3 clickable cards A/B/C<br/>Tech: 1 audit table w/ explicit 1st-cell links"]
    A1 -->|1 entry point per niche per mode| R2["#research/niche-mental-health<br/>#research/niche-scorpionism<br/>#research/niche-covid19"]
  end
```

---

## 3. Complete Content Inventory Matrix (Zero Silent Loss)

Every single element from **all three** current surfaces (`Old Exec Summary` `workspace-shell.js:918–1029`, `Old Tech Summary` `844–917`, and `Old Personalized Niche Menu` `1117–1187`) is accounted for below:

| Current Source Element | Old Surface(s) | New Slot in Unified Component | Disposition |
|---|---|---|---|
| Section eyebrow, title, `IN DEVELOPMENT`, `v5.7.1` badge | Exec Summary, Tech Summary, Menu | Unified `.uc-section-head` | **CONSOLIDATED** (1 header instead of 2) |
| Intro lead (SIH/SUS, 0–17y, AIH ≠ patient, readmissions, no incidence/causality) | Exec Summary | Unified `.uc-lead` (Exec) | **PRESERVED** |
| Source & Pipeline (`RDMG1501..2512.dbc`, `132/132`, run IDs, `14,430,324 → 1,982,744`, `DuckDB 1.5.6 + Pandera 0.37.1`, `core/residence.py`, Star Schema) | Tech Summary | Unified `.uc-lead` (Tech) | **PRESERVED** |
| Cover quick-pill `Explore Niches A · B · C ↓` | Cover Hero | Points to `#unifiedNicheSection` (Stage 1) | **RETARGETED** (scrolls to unified section) |
| Niche icon (`mentalHealth`, `scorpionism`, `covid19`) + color token (A violet, B amber, C emerald) | Menu only | `.uc-orb` (Exec) / `.uc-row-icon` (Tech) | **PRESERVED & UPGRADED** (now in both modes) |
| ICD-10 badge (`Niche A · F00–F99`, `B · T63.2 · X22`, `C · B34.2`) | Exec Summary + Menu | `.uc-badges` (Exec) / Col 1–2 (Tech) | **CONSOLIDATED** |
| `em desenvolvimento` / `IN DEVELOPMENT` status badge per niche | Exec Summary | `.uc-badges` (Exec) / `.uc-row-meta` (Tech) | **PRESERVED** |
| Niche Title (A/B/C) | Both | `<h2>` selectable text (Exec, pure copy-safe) / Col 1 title (Tech); PT Niche C preserves ICD-10-precise `Infecções por coronavírus (B34.2)` | **CONSOLIDATED** |
| Menu right-side subtitle (`data/raw/sihsus/ · isolated namespaces` / `zero mixed populations`) | Menu only (`workspace-shell.js:1123`) | `.uc-state-row` badge 4 in unified header (Exec & Tech) | **PRESERVED** |
| Tech mode badge (`MODO TÉCNICO ATIVO EM TODO O PAINEL` / `TECHNICAL MODE ACROSS PANEL`) | Tech Summary (`workspace-shell.js:852`) | `.uc-state-row` badge 3 (Tech) — kept verbatim | **PRESERVED** |
| Niche A `F012` raw code vs `F01.2` formatted code | Tech Summary + Menu (`workspace-shell.js:899,1138`) | Dual notation `F01.2 (DIAG_PRINC: F012)` in Tech mode | **PRESERVED & CLARIFIED** |
| Headline KPI (`715`, `5.515`, `3.992`), unit (`AIHs (res.)` / `(ocorr.)`), sub-line (rate/100k/yr + res. count), basis | Exec Summary | `.uc-kpi` (Exec) / Col 4–5 (Tech) | **PRESERVED** |
| `Question` (`Pergunta`) | Exec Summary | `.uc-dl` row 1 (Exec) | **PRESERVED** |
| `Territory and definition` (`Território e escopo`) | Exec Summary + Menu | `.uc-dl` row 2 (Exec) / Col 3 (Tech) | **CONSOLIDATED** |
| **B detail:** `416 AIHs in 2024; 3,209 paired with X22` | Menu only | `.uc-dl` Territory (Exec) + Col 2 ICD-10 (Tech) | **PRESERVED** (no loss from menu!) |
| **C detail:** `150 AIHs in 2024` | Menu only | `.uc-dl` Territory (Exec) + Col 2 ICD-10 (Tech) | **PRESERVED** (no loss from menu!) |
| **A detail:** `851 A_OCC` (`MUNIC_MOV=314330`) & `11-block ICD-10 matrix, F01.2 SIGTAP` | Tech Summary + Menu | `.uc-dl` Finding (Exec) + Col 2/4 (Tech) | **CONSOLIDATED** |
| `Main finding` (rate, cum. rate, 95% CI, residence vs. occurrence split, C `3,823 prim. + 169 sec.`) | Exec Summary | `.uc-dl` row 3 (Exec) / Col 4–5 (Tech) | **PRESERVED** |
| `Caveats` (`2025-10..12` provisional, `F01.2`, `X60–X84` isolated, MG outside MG, SINAN, TabNetBD primary-only, `U07.1/U07.2=0`) | Exec Summary | Prominent `.uc-caveat-box` (Exec) + `.uc-cell-caveat` (Tech Col 3) | **PRESERVED & ELEVATED** |
| `AIH ≠ patient` invariant | Exec Summary | `.uc-footer` `.uc-unit-note` (Exec) + `.uc-row-meta` (Tech) | **PRESERVED** |
| `132/132 internal check` / `2015–2025` badge | Menu only | `.uc-check-note` (Exec footer) + Col 3 sub-line (Tech) | **PRESERVED** |
| Explicit CTA button (`Explore Niche A/B/C →` / `Open Niche A/B/C audit →`) | Exec Summary + Menu | `.uc-cta` (Exec) / `.uc-row-link` Col 1 (Tech) | **CONSOLIDATED** (1 action per niche) |
| Tech table columns (`Niche`, `ICD-10`, `Territory & Period`, `Res. × Occ.`, `Denominator`) | Tech Summary | All 5 columns retained verbatim (`data-label` stacked blocks `≤900px`) | **PRESERVED & LINKED** |
| Tech box 1 (`Privacy, Suppression & Reproducibility`: `<5 = 0–4`, `M1+M2`, `196 pytest`, `7/7 gates`, `222 SHA-256`) | Tech Summary | `.uc-tech-box` 1 | **PRESERVED** |
| Tech box 2 (`Audit Findings & Open Limits`: TabNetBD C root cause, F01.2, `RACA_COR`, provisional lag, MG outside MG) | Tech Summary | `.uc-tech-box` 2 | **PRESERVED** |
| Common limits / Triad governance closing paragraph | Exec + Tech Summary | `.uc-closing` | **PRESERVED** |
| Duplicate `coverNicheHub` header ("Choose a Pediatric Research Path") + duplicate 3 cards | Menu only | **REMOVED** (zero coexistence) | **REMOVED_DUPLICATE** |

---

## 4. Exact Proposed Copy & Terminology (PT-BR & EN)

The **exact verbatim strings** for both languages and both modes live in `COPY.pt` and `COPY.en` inside `prototypes/stage0-unified-niche-card/index.html`. Key terminology checks:
- `0–17` always described as **`crianças e adolescentes de 0 a 17 anos`** / **`children and adolescents aged 0–17`**.
- **`AIH ≠ paciente`** / **`AIH ≠ patient`** visible inside every Executive card footer AND every Technical row first cell.
- **No incidence, prevalence, risk, unique patient, or causality claims** anywhere.
- **Zero superlatives / sales wording** (*revolutionary, best, guaranteed, cutting-edge* = 0 occurrences).
- **Exact safe numbers** preserved byte-for-byte from `workspace-shell.js` (`3a4c44e`): `A: 715` (`66.39`, `730.30`, `677.74–785.85`, `851 A_OCC`, `97,905`, `89.51%`); `B: 5,515` (`5,485` res., `30` other UF, `11.04`, `121.42`, `118.23–124.68`, `3,209` X22, `416` in 2024, `4,517,400`, `81.58%`); `C: 3,992` (`3,823` prim., `169` sec., `3,967` res., `25` other UF, `14.64`, `87.82`, `85.10–90.59`, `150` in 2024, `4,517,400`, `81.94%`, `154/123/84` vs `155/125/86`, `177/150/95` = `+23/27/11`).
- **Zero raw `1–4` protected counts** anywhere.

---

## 5. Interaction, Accessibility & Responsive Engineering

- **Executive Card DOM:** `<article class="uc-card">` (NOT wrapped in a giant `<a>`).
  - **EXACTLY ONE semantic link per niche (1 Tab stop, 1 NVDA/VoiceOver Rotor entry):** `<a class="uc-cta" href="#research/...">` inside `<footer>`, with **WCAG 2.5.3 Label in Name** satisfied verbatim (e.g., visible `Explore Niche C` is the exact prefix of `aria-label="Explore Niche C — COVID-19 / Coronavirus (B34.2), Minas Gerais"`). `<h2>` stays pure selectable text (zero duplicate `<a>`!).
  - **Enlarged hit zones (`header`, `.uc-kpi`, non-link `footer`):** delegated click ONLY when `!e.target.closest('a,button,input,select,textarea')`, `window.getSelection().toString().trim().length === 0`, and (for non-synthetic pointer clicks) drag `≤ 6px` and press duration `≤ 600ms`. Synthetic AT/keyboard clicks (`e.detail === 0 || !hasPointerDown`) are **never** falsely blocked by the drag guard! Explicit `<a>` clicks are blocked only on real drag-selection intersecting that anchor. Body `<dl>` (Question, Territory, Finding, Caveats) is **pure copy-safe text** and never navigates on click.
  - **Focus & Touch:** single card-level focus outline via `.uc-card:has(.uc-cta:focus-visible)` (+ JS fallback `.is-focus-visible`); immediate `.is-pressed` and `:active` feedback on touch (both card zones and anchor buttons); hover elevation gated under `@media (hover: hover) and (pointer: fine)`.
- **Technical Table DOM:** all 5 columns preserved, NO clickable `<tr>`, explicit `<a class="uc-row-link">` in cell 1 (`Open Niche A/B/C audit →`), rounded row focus highlight via `box-shadow` on `tr:has(.uc-row-link:focus-visible) td` (+ JS `.is-row-focus` fallback + direct `.uc-row-link:focus-visible` outline), copyable cells everywhere; at `≤900px`, rows reflow into stacked audit blocks with `data-label` headings and full-width `44px` link buttons.
- **Heading Semantics Note (Stage 1):** standalone prototype uses `<h1>` for the single demo section; in Stage 1 inside the real Cover (which already has `<h1>`), `#unifiedNicheSection` **must** render `<h2>`.
- **Reduced Motion:** both `@media (prefers-reduced-motion: reduce)` and simulator toggle freeze neon orbit (`135deg`), SVG micro-animations, card elevation, and arrow slide.
- **Neon Discipline:** CSS-only conic-gradient border orbit (`2px` desktop / `1.75px` mobile), `pointer-events: none`, muted outer shell (`0.56` dark / `0.44` mobile), amber B equalized (`0.80`), never placed behind text/numbers/caveats.

---

## 6. Computed WCAG 2.1/2.2 Contrast Ratios (Dark & Light)

| Token / Pairing | Ratio | WCAG AA Normal Text (`≥4.5:1`) | Role in Stage 0 |
|---|---|---|---|
| Dark `#f8fafc` on `#0e1729` | `17.11:1` | **PASS** | Body & titles |
| Dark `#cbd5e1` on `#0e1729` / `#0b1222` | `12.06–12.59:1` | **PASS** | Caveats & muted labels |
| Dark `#c084fc` on `#0e1729` | `6.77:1` | **PASS** *(upgraded from `#a855f7` `4.52:1`)* | Niche A text/KPI |
| Dark `#fbbf24` on `#0e1729` | `10.72:1` | **PASS** | Niche B text/KPI |
| Dark `#34d399` on `#0e1729` | `9.31:1` | **PASS** | Niche C text/KPI |
| Dark `#818cf8` on `#0e1729` | `6.00:1` | **PASS** *(upgraded from `#6366f1` `4.01:1`)* | Technical accent text |
| Dark `#22d3ee` on `#0e1729` | `9.90:1` | **PASS** | Executive cyan text |
| Light `#0f172a` on `#ffffff` | `17.85:1` | **PASS** | Body & titles |
| Light `#475569` on `#f8fafc` / `#f1f5fb` | `7.30:1+` | **PASS** | Caveats (`.uc-caveat-box dd`) & muted labels |
| Light `.uc-badge.is-cyan` (`#0e7490` on `#f1f5fb`) | `4.90:1` | **PASS** *(lowest rendered ratio — verified by Ma'at)* | Badge accent |
| Light `#6b21a8` (A CTA solid white text) | `8.72:1` | **PASS** | Niche A text/CTA |
| Light `#92400e` (B CTA solid white text) | `7.09:1` | **PASS** *(replaces `#d97706` `3.19:1`)* | Niche B text/CTA |
| Light `.uc-row-link` (A/B/C light, B hover) | `5.24–6.35:1` | **PASS** *(independently verified by Ma'at)* | Tech row explicit links |
| Light `#065f46` (C CTA solid white text) | `7.68:1` | **PASS** *(replaces `#059669` `3.77:1`)* | Niche C text/CTA |
| Light `#4338ca` / `#4f46e5` on `#ffffff` | `6.29+:1` | **PASS** | Technical accent text |

---

## 7. Compliance Check vs. Mandatory Conditions `1–8` & Hard Freeze

| Requirement | Stage 0 Status | Proof |
|---|---|---|
| Hard Freeze (no data/suppression/seal/manifest change) | **PASS** | `git diff main` touches only `prototypes/stage0-unified-niche-card/index.html` and this doc |
| Cond. 1 — One component, two modes, old duplicates gone | **PASS** | `#unifiedNicheSection` swaps Exec cards ↔ Tech table; zero duplicate menu |
| Cond. 2 — Caveats readable without clicking + Inventory Matrix | **PASS** | Prominent `.uc-caveat-box` + `.uc-cell-caveat` + Section 3 matrix |
| Cond. 3 — Explicit CTA always visible | **PASS** | `Explore Niche A/B/C →` (Exec) / `Open Niche A/B/C audit →` (Tech) |
| Cond. 4 — Selectable body, 1 semantic link/niche, WCAG 2.5.3, AT-safe guards | **PASS** *(post-Ma'at R1 patch)* | Single `.uc-cta` `<a>` per niche (0 duplicate links), exact visible prefix in `aria-label`, `hasPointerDown` + `e.detail === 0` AT-safe guards |
| Cond. 5 — 1 Tab stop/niche, card/row focus ring, `:active` touch press, reduced motion | **PASS** *(post-Ma'at R1 patch)* | `:has(:focus-visible)` + rounded Tech `td` `box-shadow` + JS fallbacks + `:active` & `.is-pressed` |
| Cond. 6 — Tech table keeps 5 cols, explicit 1st-cell `<a>`, no clickable `<tr>` | **PASS** | `<a class="uc-row-link">` in cell 1, stacked blocks `≤900px` |
| Cond. 7 — Hierarchy, readable caveats, AA dark/light, PT/EN parity | **PASS** | Identity → KPI → Q → Terr → Finding → Caveats → CTA; Section 6 ratios |
| Cond. 8 — Mobile baseline preserved, real desktop layout | **PASS** | Verified via headless captures (`390×844`, `1280×800`, `1920×1080`) |

---

## 8. Stage 1 Implementation Plan *(WAIT — Only After Gabriel's Confirmation)*

1. Implement unified `renderUnifiedNicheSection()` in `assets/js/workspace-shell.js` and styles in `assets/css/workspace.css`, removing `coverNicheHub` and keeping **one** component across **both** Cover and `overview/executive-summary` (`line 1917`).
2. Fix latent `shaTotal` fallback (`219 → 222` / read strictly from `PROJECT_PROFILE_CONFIG`).
3. Update `data-scroll-target` hero quick pill to `#unifiedNicheSection`.
4. Update `tests/test_part5_text_science_and_final_audit.py` (`93–112`) + add new negative/interaction regression tests (zero duplicate menu, copy-safe body, explicit Tech row `<a>`, `0` numeric drift).
5. Run all **`196+` `pytest`** checks + **`7/7` release gates**, capture before/after at `390×844`, `1280×800`, `1920×1080`, PT/EN, dark/light, test scroll/long-press/selection/zoom/keyboard/screen-reader, obtain **Ma'at** Stage 1 audit.
6. **End-of-check README & Obsolete-Cache Cleanup (added per Gabriel, `2026-12-27`):**
   - Update **`README.md`** and **`README.pt-BR.md`** (including recaptured `assets/brand/panel-cover-v2-neon.png` and accurate layout descriptions/alt texts) ONLY after Stage 1 passes verification, so README stays 100% faithful to the live layout.
   - Bump browser cache-busting query strings (`?v=...` on CSS/JS assets) if version changes, and prune **obsolete caches / superseded Stage 1 artifacts** after explicit reference audit:
     - **Untracked local caches (`2,195,895` bytes across `12` dirs found read-only on `2026-12-27`):** `.pytest_cache` (`5` files) and `11` `__pycache__` folders (`104` files; safe to remove after tests finish; ignored by Git).
     - **Dead CSS/JS selectors & event bindings freed once `coverNicheHub` is removed:** `ws-niche-hub-panel`, `ws-niche-card`, `data-niche-card-route` handler (`workspace-shell.js:3079`), `ws-summary-abc-*`, and superseded `ws-mode-summary` duplicate blocks (verify zero remaining callers across all 47 routes first!).
     - **Temporary/Stage 0 prototype:** remove or archive `prototypes/stage0-unified-niche-card/index.html` once superseded by live production code (only after Gabriel confirms).
     - **Browser `localStorage` keys:** audit the `11` `localStorage` references in `index.html` + `1` in `assets/js/security-sanitize.js` for any orphaned keys from retired UI states (migrate/clear stale keys cleanly without breaking user theme/lang/saved views). *(Zero service workers or `CacheStorage` APIs exist in the repo.)*
     - **Verified clean:** `assets/brand/` (`6/6` files actively referenced — do NOT delete any!), zero tracked `.pyc`/`.bak`/`.tmp`/`.log` files (`COPYRIGHT.md` matched regex only on `"copy"` — false positive, keep!).
7. **STOP** for Gabriel's explicit approval before merge to `main` or push.

---

## 9. First-Person Stage 0 Diary Draft *(NOT yet inserted in `docs/AUTHOR_DEVELOPMENT_DIARY.md`)*

> **Entrada 85 (rascunho Etapa 0 — pendente de aprovação):** Na revisão externa guiada e revisada por mim em `27/12/2026`, identifiquei que a capa do observatório exibia duas superfícies concorrentes levando aos mesmos destinos dos nichos A, B e C — no modo Executivo, o resumo integrado com botão e o menu personalizado clicável inteiro; no modo Técnico, a tabela de auditoria não clicável seguida do mesmo menu repetido. Em vez de alterar produção ou dados diretamente, abri a branch local isolada `design/stage0-unified-niche-card` e solicitei a **Thoth (Juiz 3 — Evidência Pública e Design)** uma simulação de Etapa 0 (`prototypes/stage0-unified-niche-card/index.html`) e uma matriz completa de inventário de conteúdo, com congelamento rígido dos números, supressão `<5`, `AIH ≠ paciente`, escopos geográficos e selo `IN DEVELOPMENT`. Corrigimos também contrastes limítrofes de texto no modo claro (âmbar B e esmeralda C) e no modo escuro (índigo técnico e violeta A), preservando integralmente detalhes que antes só existiam no menu (`416 AIHs` em 2024 e `3.209 pareadas com X22` em B; `150 AIHs` em 2024 em C), além de registrar `196` testes reais (em vez de `194` citados no rascunho do prompt) e o segundo chamador de `renderModeSummaryPanel` em `overview/executive-summary`. **Ma'at (Juiz 2 — Auditoria com Veto)** auditou a concepção às cegas. Etapa 0 parada aguardando minha confirmação antes de qualquer implementação em código de produção ou push.
