# Inventário Final de Auditoria — Etapas 1 a 6 (`2026-12-22`)

> **Veredito Honesto Atual:** Observatório exploratório auditável com blindagem estática e contratual concluída nas **Etapas 1–6** (`153` testes `pytest` + `7/7` release gates).  
> **Selo `VERIFIED EVIDENCE`, `push`, `merge`, `tag` e `release`:** permanecem **bloqueados** até autorização expressa de Gabriel e fechamento dos itens marcados como **`NÃO VERIFICADO`** ao vivo (navegador completo, leitor de tela, mobile real, Lighthouse).

---

## 1. Inventário Item a Item (`P0`, `P1`, `P2`)

| ID | Item / Risco | Status | Evidência / Motivo |
| :--- | :--- | :--- | :--- |
| **P0-1** | Células `1–4` exatas/deriváveis em múltiplas superfícies | **FECHADO (código/gate)** | Etapas 1–2 (`fix/etapa1-p0-privacy-exact`, `fix/etapa2-allowlist-global-f01`); `find_global_snapshot_leaks()` + `7/7` gates + `153` pytest |
| **P0-2** | Teste adversarial codificando valores pequenos exatos | **FECHADO** | `tests/test_adversarial_privacy_audit.py` usa fixtures sintéticas e varre o repo inteiro |
| **P0-3** | Gate oráculo + autoexclusão | **FECHADO** | `scripts/verify_release_gates.py` sem autoexclusões silenciosas e com teste do termômetro (`7–10`) |
| **P0-4** | `DIAGSEC` derivável por subtração de totais | **FECHADO** | Supressão complementar em `DIAGSEC` e snapshot (`src/privacy_filter.py`, `index.html`) |
| **P0-5** | Importação sem remáscara + XSS + exportação integral | **FECHADO (código) / PARCIAL (runtime ao vivo)** | `assets/js/security-sanitize.js` (`sanitizeImportedPublicSnapshot`, `buildPublicSanitizedExport` vs `buildPrivateWorkbenchBackup`); runtime `node`/cliques de upload **`NÃO VERIFICADO`** |
| **P1-1** | Filtro não allowlist / meses não-`VALIDATED` / `highlights` | **FECHADO** | `PUBLIC_*_ALLOWED_KEYS`, `_sanitize_monthly_series` e `_sanitize_highlights_block` em `src/privacy_filter.py` |
| **P1-2** | Rankings/plausibilidade/piloto estreitando `<5` | **FECHADO** | Supressão complementar em rankings, `peak_month_chapter_v` e docs |
| **P1-3** | `F01` quasi-identificador | **FECHADO** | `f01_age_band_public="10–17y (aggregated)"`, extremos suprimidos sob unidade única/`n<30` |
| **P1-4** | Importação mistura DEMO/REAL + `reconciliation_balanced` cego | **FECHADO (código)** | Removido `...base` em `harnessSnapshotInput`; `verifyReconciliationArithmetic` obrigatório |
| **P1-5** | XSS local via importação + CSP `unsafe-inline` | **PARCIAL** | Sinks auditados escapados/coagidos; `script-src 'unsafe-inline'` mantido enquanto `index.html` tiver `<script>` inline em GitHub Pages estático |
| **P1-6** | Exportação sanitizada exportando estado privado + PIN | **FECHADO (código)** | `exportJsonBtn` (público) separado de `exportBackupBtn` (privado); zero PIN ativo |
| **P1-7** | Gate superdeclara cobertura / manifesto incompleto | **FECHADO** | `scripts/verify_release_gates.py` declara `.yml/.yaml`; `PROJECT_INTEGRITY_MANIFEST.json` inclui gate, `requirements.lock`, `CITATION.cff`, `CHANGELOG.md` |
| **P1-8** | Fallbacks SSOT obsoletos (`118/162/161/38`) + `monthly_series_132` | **FECHADO** | `assets/js/workspace-shell.js` usa `'N/A'` sem SSOT; campo morto `monthly_series_132` removido |
| **P1-9** | Contradições numéricas públicas | **FECHADO** | `8` pilares, `153` testes, `49` entradas, `179` artefatos, `d-1..d-7` marcados e `Mode 3` dinâmico |
| **P1-10** | Filtros parciais / Reset incompleto / busca sem debounce | **FECHADO (código)** | `epiFilterResetBtn` restaura escopo/métrica/modo/modal/filtros; debounce `180ms` |
| **P1-11** | Lente perde contexto / checkboxes somente leitura mutáveis | **FECHADO** | Lente preserva `nav.activeRoute`; checkboxes/inputs de checklist, rigor, repro e fields travados em `!localWorkbenchEdit` (provado no DOM ao vivo!) |
| **P1-12** | Busca duplicada / conteúdo genérico | **FECHADO (código)** | `seenRoutes` deduplica por `routeId` em `assets/js/search-index.js` |
| **P1-13** | Monólito `index.html` (~18.600 linhas) | **PARCIAL (aceito por estabilidade)** | Snapshot inline mantido para compatibilidade direta com `dashboard_sync.py` e `verify_release_gates.py` no Pages estático |
| **P1-14** | Acessibilidade (contraste, `aria-live`, modais, `combobox`, `noscript`) | **PARCIAL (código fechado / prova ao vivo pendente)** | `--primary: #1d4ed8` (`6.70:1` vs `#fff`), `--border-strong` definido, `:focus-visible`, `<noscript>`, `role="combobox"`/`listbox`/`option`, `aria-labelledby` em `epiAuditModal`, removido `aria-live` de `wsCustomStage` |
| **P1-15** | Dependências & CI (`pip`, hashes, `actions`, Dependabot/CodeQL) | **PARCIAL** | `pip==24.3.1` fixado em `.github/workflows/ci.yml`; hashes SHA-256 de pacotes e ativação de Dependabot/CodeQL permanecem decisões de repositório para Gabriel |
| **P2** | `--border-strong`, i18n pontual, ciência prototipada B/C, Pages antigo | **PARCIAL** | `--border-strong` fechado; protótipos B/C mantidos honestos; Pages antigo aguarda decisão de Gabriel |

---

## 2. Limites que Permanecem `NÃO VERIFICADO` ao Vivo (e Solução Concreta)

1. **Cliques completos no shell + runtime JS (`WS_SECURITY`, upload hostil, exportação, filtros, busca):** bloqueados neste ambiente por `ERR_CONNECTION_RESET` em loopback da sandbox e ausência de `node`/`page.evaluate`. *Solução:* executar servidor local externo (`python -m http.server`) fora da sandbox ou instalar `node` para rodar os testes JS sem fallback.
2. **Leitor de tela (NVDA / VoiceOver), zoom `200%/400%`, mobile real (`360/390/768px`) e Lighthouse (LCP/INP/CLS):** não executados ao vivo. *Solução:* rodar auditoria presencial com NVDA/VoiceOver, DevTools mobile/zoom e Lighthouse antes de qualquer afirmação `WCAG AA`.
3. **Verificação externa DATASUS & histórico Git anterior:** redigir o `HEAD` não apaga histórico já publicado em forks/caches; reescrita de histórico só com autorização expressa de Gabriel.
