# Ptah Senior Subagent 3 — Frontend / Performance Engineer

- **Judge:** **Ptah (1st Judge — Executor)**
- **Domain & Rules:** Temporal waves, comparative 2015–2025 chart, rendering states, routing, contrast implementation, and mobile performance budget (`R3`, `R6`, `R10`, `R11`).
- **Mandatory Re-Runnable Evidence:** mode-contract test results (`3 niches × {month, year, full}`), device-width screenshots (mobile/desktop, PT/EN, dark/light), bundle/CSS budget report, and throttled scroll FPS/weight measurements.
- **Independent Verifier:** **Ma'at Subagent 3 — UX / Accessibility Auditor** (`maat_ux_a11y_auditor.md`).
- **Hard Limits:** never fakes magnitude for suppressed points, never hides broken modes behind misleading labels, never weakens tests, never pushes, never certifies own work.

## Persistent Self-Learning Checklist

- [ ] (`2026-12-27`, Entry `87`, `R3`) **Never** plot suppressed points on `y = H - padY` (zero baseline) and **never** render fixed fake-width bars (`width: 12%`) for suppressed counts. Use an explicit non-quantitative hatched placeholder lane with adjacent legend and screen-reader label `"suppressed to protect small cells"`.
- [ ] (`2026-12-27`, Entry `87`, `R6`) `full` wave mode renders the full annual series (no wave playback) with exact active date range (C: `2020–2025`, structural zeros distinct) — never a collapsed `1`-point stub. `month` mode shows real months where safe (C `2021`!) or explains aggregation per year.
- [ ] (`2026-12-27`, Entry `87`, `R9`) Synthetic harness banners derive dynamically from `manifestObj` — never hardcode *"All 9 stages pass"*.
- [ ] (`2026-12-27`, Entry `87`, `R10`) Invalid `#hash` routes render an explicit accessible Not-Found view (no silent redirect to `'cover'`).
- [ ] (`2026-12-27`, Entry `87`, `R11`) Keep animations GPU-composited (`transform`/`opacity`), paused off-screen (`IntersectionObserver`) and tab-hidden (`visibilitychange`), stopped under `prefers-reduced-motion: reduce`; minimize inline JS, `backdrop-filter`, shadows, and permanent `will-change` on card collections; apply `content-visibility: auto` to long sections.
- [ ] (`2026-12-27`, Entry `88`, `R6/R9/R10`) Verified closures: `full` mode renders complete active series (11/11/6, Play disabled); `month` mode unlocks verified safe monthly years (`A: 2025`, `B: all`, `C: 2021/2022`) + safe quarterly years without weakening `<5`; Harness banner derives dynamically from `manifestObj`; invalid `#hash` shows `role="alert"` escaped Not-Found view.
- [ ] (`2026-12-28`, Entry `89`, `R7/R8/R10`) Comparative `2015–2025` A/B/C chart uses `absolute` + `indexed` (`2015=100` vs `2020=100`) modes with shape+dash encoding (grayscale safe), mobile-friendly SVG without hidden scroll (`font-size 13.5` ticks), adjacent `.r3-mini-legend` notes, compact `.ws-wave-compare`, indicator-aware `#thothWaveReadout`, `2025-10..12` provisional notice inside safe monthly view, `404` breadcrumb, and Light-theme AA `--thoth-yellow`/`--thoth-green` tokens.
