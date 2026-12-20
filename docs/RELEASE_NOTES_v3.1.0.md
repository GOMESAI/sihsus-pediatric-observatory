# Release Notes — `v3.1.0`

**Date:** `2026-12-13`  
**Owner:** Gabriel Gomes da Silva (`GOMESAI`)

## English (EN)

### Highlights
- **Fixed Navigation Shortcuts:** Updated `#harnessOpenAnalyticsBtn`, `#harnessOpenAnalyticsTopBtn`, and overview stage shortcuts so every button navigates through `WS_NAV.navigateTo('research/epidemiology')`, keeping sidebar, breadcrumbs, URL `#hash`, and interactive tabs synchronized.
- **Clinical-Age Plausibility Audit & Hybrid Evidence Trail:** Added `evaluate_clinical_plausibility`, `analyze_clinical_plausibility`, and `export_plausibility_audit_artifacts` in `src/epidemiological_analytics.py` plus CLI command `python -m acquisition.cli audit-plausibility`. Without deleting any SIH/SUS records, the engine transparently separates:
  - `ALERT-01` (`AGE_REVIEW_REQUIRED`, `5–9y` external-cause review flag — *individual code/month omitted under LGPD Art. 14 / ECA*)
  - `ALERT-02` (`AGE_CLINICAL_ANOMALY`, `<1y` depressive-episode coding anomaly — *individual subcode/month omitted; explains `115` raw → `supr.` plausible sensitivity*)
  - `ALERT-03` (`AGE_CLINICAL_ANOMALY`, `<5y` external-cause coding anomaly — *individual code/month omitted under LGPD Art. 14 / ECA*)
- **LGPD-Safe Sanitized Evidence:** Public web modal (`#epiAuditModal`) and versioned [`docs/clinical_plausibility_audit_2024.md`](./clinical_plausibility_audit_2024.md) omit `N_AIH`, full birth day (`NASC`), `CEP`, and `CPF_AUT`, while full local CSV audits remain strictly inside gitignored `data/validated/RDMG2024_plausibility_audit.csv`.
- **Reorganized Secondary Diagnoses & Surveillance Layers:** Added `DIAGSEC1..9` completeness scorecard (`467/5,281 = 8.8%`; `0%` in `DIAGSEC2..9`), bidirectional `X60–X84 × F00–F99` cross-checking (`Via 1` + `Via 2`), and independent surveillance layers for Undetermined Intent (`Y10–Y34` = `<5` AIHs) and Drug Poisoning (`T36–T50` = `14` AIHs, excluding `53` `T63` animal venom records).
- **Interactive Research Filter & 6th Chart:** Added `#epiResearchFilterBar` inside `Epidemiological Analysis` and Chart 6 inside `Charts and Indicators` (`workspace-shell.js`), expanded `sql/epidemiological_queries.sql` (Queries 6–9), and added unit/integration tests in `tests/test_plausibility_and_surveillance.py`.

---

## Português (PT-BR)

### Destaques
- **Correção dos Atalhos de Navegação:** Botões `"Abrir Análises Epidemiológicas →"`, `"Abrir Cruzamento (Cap. V × Idade)"` e cartões da visão geral agora navegam via `WS_NAV.navigateTo('research/epidemiology')`, mantendo menu lateral, breadcrumb e URL `#hash` sincronizados.
- **Auditoria de Plausibilidade Clínico-Etária & Trilha Híbrida de Evidência:** Sem remover nenhum registro aceito do DATASUS, a coorte passa a distinguir `115` AIHs brutas vs. `supr.` clinicamente plausíveis no Cap. V *(subcódigos/meses/idades raros `<5` omitidos na camada pública sob LGPD Art. 14 / ECA — nota de privacidade aplicada na Parte 1)*.
- **Conformidade LGPD:** Ficha de inspeção na web (`#epiAuditModal`) e relatório [`docs/clinical_plausibility_audit_2024.md`](./clinical_plausibility_audit_2024.md) omitem `N_AIH`, dia completo de `NASC`, `CEP` e `CPF_AUT`; a exportação local completa fica protegida em `data/validated/RDMG2024_plausibility_audit.csv` (`.gitignore`).
- **Diagnósticos Secundários Reorganizados & Vigilância:** Scorecard de completude `DIAGSEC1..9`, checagem/rechecagem bidirecional `X60–X84 × F00–F99`, camadas autônomas de Intenção Indeterminada (`Y10–Y34` = `<5`) e Intoxicações Medicamentosas (`T36–T50` = `14`, separadas de `T63` peçonha = `53`), novo filtro interativo de pesquisa e 6º gráfico colorido.
