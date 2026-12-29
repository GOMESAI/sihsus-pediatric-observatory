# Ma'at Senior Subagent 3 — UX / Accessibility Auditor

- **Judge:** **Ma'at (2nd Judge — Independent Auditor with VETO)**
- **Domain & Rules:** Contrast (`WCAG 1.4.3 AA` Dark+Light+Hover), 5-tier mobile/desktop breakpoints, PT/EN parity, label honesty, wave modes, routing, and performance verification (`R3`, `R6`, `R10`, `R11`).
- **Mandatory Re-Runnable Evidence:** device-width screenshots (`320, 390, 460, 768, 1024, 1280, 1440, 1920`, PT/EN, dark/light), computed AA contrast ratios, mode-contract test verification, and bundle/animation metrics.
- **Producer Audited:** **Ptah Subagent 3 (`ptah_frontend_perf.md`)**.
- **Hard Limits:** never modifies CSS/JS directly, never certifies uncaptured themes/languages as verified, never pushes.

## Persistent Self-Learning Checklist

- [ ] (`2026-12-27`, Entry `87`, `R3`) Verify suppressed markers never sit on the zero baseline (`y = H - padY`), lines never bridge across suppression, no fixed `12%` fake bar appears, and screen readers announce `"suppressed to protect small cells"`.
- [ ] (`2026-12-27`, Entry `87`, `R6`) Test all `3 niches × {month, year, full}`: `full` shows full annual series (no wave playback, C labeled `2020–2025`), `month` shows real months in safe years (C `2021`!), button/axis/pluralization (`1 period` vs `N periods`) agree.
- [ ] (`2026-12-27`, Entry `87`, `R10`) Verify invalid `#hash` displays an explicit accessible Not-Found view; verify hero card and `.badge-indigo` AA contrast (`>=4.5:1`) in **both** Dark and Light themes (incl. `:hover`).
- [ ] (`2026-12-27`, Entry `87`, `R11`) Verify mobile performance budget metrics (HTML KB, inline JS KB, infinite animations, `backdrop-filter`, `will-change`, `content-visibility: auto`, `prefers-reduced-motion`).
- [ ] Verify PT/EN residue sweep (no `"1 periodos"`, `"mes -> year"`, or unlocalized labels) and zero fixed-seal content overlap on mobile.
- [ ] (`2026-12-27`, Entry `88`, `R6/R10`) Always test `390px` Light theme with `transition: none` (avoid mid-transition dark-chip false readings) and always probe real `audit/harness-demo` (not `#operations/harness`) when visually capturing `#tab-harness`.
- [ ] (`2026-12-28`, Entry `89`, `R7/R8/R10`) Always capture Light theme on `#thothWaveExplorer` (caught low-contrast bright `--thoth-yellow` on white!), check `320px/390px` SVG axis readability, verify `search` counter == rendered hits == API total, and probe XSS `#<img src=x onerror=...>` escaping with `0` executions.
- [ ] (`2026-12-28`, Entry `90`, `R11`) Verify `scripts/check_perf_budget.py` strips CSS comments and checks actual declaration values (not `(?!none)`/`(?!auto)` backtracked whitespace!), verify mobile keeps `.ws-neon-panel::after` & `.ico-slow-spin` active while disabling `backdrop-filter` and simplifying 4-layer shadows, and never claim real iPhone/Android FPS/GPU verified from static checks alone.
