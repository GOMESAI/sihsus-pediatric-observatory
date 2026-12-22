# Inventário Final de Auditoria — SIH/SUS Pediatric Observatory (`2026-12-21`)

> **Escopo:** Auditoria de fechamento item a item contra todos os **23 itens** do inventário do Prompt Mestre (`A1–A8`, `B1–B10`, `C1–C5`), partindo da baseline `v5.7.0` (`main` `018b063` / PR #28) até a branch local `fix/part5-text-science-final-audit`.
> **Conformidade de privacidade:** Nenhum valor bruto `1–4` nem equação derivável é reproduzido neste documento.

---

## Resumo Executivo
- **Total de itens:** `23` (`8` P0 · `10` P1 · `5` P2)
- **Status consolidado:** **`22` FECHADOS · `1` PARCIAL INTENCIONAL — ACEITO PELO AUTOR (`B9` — `'unsafe-inline'` mantido temporariamente no bootstrap `<script>` legado com roadmap documentado; aceito formalmente por Gabriel Gomes da Silva em `2026-12-21`) · `0` NÃO VERIFICADOS**
- **Testes & Gates:** `7/7` release gates (`scripts/verify_release_gates.py`), `135/135` `pytest`, `47/47` rotas PT/EN auditadas ao vivo em Edge headless CDP (`0` erros JS, `0` overflow mobile).

---

## Tabela Completa Item a Item (`A1–A8`, `B1–B10`, `C1–C5`)

### P0 — Privacidade, Dado e Legibilidade (`A1–A8`)

| ID | Descrição Original | Status | Parte / Branch | Evidência Principal (Arquivo / Teste) |
| :--- | :--- | :---: | :--- | :--- |
| **A1** | Supressão `<5` reversível no painel (drill-downs, `2025-12`, gráfico mensal `2024`, sandbox) | **FECHADO** | Parte 1 (`746cb8b`) | `src/privacy_filter.py` `v2.0.0` (`find_interval_leaks`, `drilldown_rows` derivado da matriz suprimida, sync cruzado `ms2024`/`ms132`), `tests/test_privacy_filter.py`, `tests/test_adversarial_privacy_audit.py`. |
| **A2** | Tabela etária Epi impossível (`<5` aplicado a células grandes, totais não fechavam) | **FECHADO** | Partes 1–2 (`746cb8b`, `36f6083`) | Separação estrita `"<5"` (primária `1–4`) vs `"suppr."`/`"supr."` (complementar `>= 5`), passo 3 anti-marginal órfã em `_apply_matrix_suppression()`, `pctOfChapterV = None` em blocos suprimidos. |
| **A3** | Docs/testes vazavam derivação (`PROVENANCE_MATRIX_ABC`, `PART5`, `DIARY`, `test_adversarial`) | **FECHADO** | Partes 1–2 (`746cb8b`, `36f6083`) | Redação rastreável + regra `R-PRIV-10` replicada em `README.md`, `index.html` embutido e `CHANGELOG.md`; varredura dinâmica no repo inteiro via `verify_release_gates.py` (Controle 3). |
| **A4** | `src/privacy_filter.py` mantinha contagem bruta `1–4` no payload | **FECHADO** | Parte 1 (`746cb8b`) | Remoção completa de inteiros brutos `1–4` em `monthly_series`, `highlights`, `cid10_semantic`, `length_of_stay`, `factorial_profile` e `icd10_groups`; idempotência `p1 == p2` verificada. |
| **A5** | Sandbox exibia reconciliação falsa (`46.134 − 0 = 504`) | **FECHADO** | Parte 2 (`36f6083`) | `buildScopeRec()` em `index.html` eliminou spread contaminado entre escopos (`132/132` vs `12/12` vs mês único); `tests/test_part2_numbers_scope_audit.py`. |
| **A6** | Mancha decorativa ciano/roxa cobria títulos/texto do herói em todas as páginas, temas e idiomas | **FECHADO** | Parte 5 (`fix/part5-text-science-final-audit`) | `.ws-cover-aurora`, `.pub-hero::before`, `.pub-card::after` e `.q-card.glow::after` desativados em `assets/css/workspace.css` e `assets/css/design-system.css`; fundos sólidos `--surface`; comprovado via `part5_perf_after.json` (`heroOverlaysActive: false`) e 4 screenshots (`dark/light × PT/EN`). |
| **A7** | Escopo trocado (Epi rotulada `MG` com retenção `Montes Claros 314330`) | **FECHADO** | Parte 2 (`36f6083`) | Rótulos explícitos `Montes Claros/MG (MUNIC_RES 314330)` em `scopeTag`, `scopeBadgeLbl`, cabeçalhos e `chartMetaBarHtml`. |
| **A8** | Nichos mudavam com lente/idioma (Executiva EN B/C diferentes de Técnica/PT) | **FECHADO** | Parte 2 (`36f6083`) | Paridade exata dos Nichos A/B/C (`715`, `416`, `150`, `T63.2`, `B34.2`) em todos os 4 modos (`Executivo/Técnico × EN/PT`) com aviso explícito. |

### P1 — Função e Consistência (`B1–B10`)

| ID | Descrição Original | Status | Parte / Branch | Evidência Principal (Arquivo / Teste) |
| :--- | :--- | :---: | :--- | :--- |
| **B1** | Botões mortos no Sandbox (`Simular+1`, `Revisar/Prosseguir`, `Abortar`, `Zerar`, `Executar`, `Avançar`, `Rodar todos`) | **FECHADO** | Parte 3 (`3de95b6`) | Inicializadores `3/9` e `2/5`, feedback `role="status"`, wrap de ciclo, `opRunCount` e `1/6` imediato no Replay; **`3/3 PASS`** em PT e EN (`part3_func_matrix_report.json`). |
| **B2** | Filtros Epi parciais (KPIs/LOS/fatorial/drill-down `F32`/Reset/`%Share`) | **FECHADO** | Parte 3 (`3de95b6`) | Filtragem real em `drilldown_rows`, `1.1`, `1.6`, `2. DIAS_PERM` e KPIs anuais; badges de escopo explícito; Reset completo (`all`/`count`); `% Share` consistente; `activeSubDenom` protegido com `fmtNum()`. |
| **B3** | Downloads bloqueados por PIN sem explicação em observatório público | **FECHADO** | Parte 3 (`3de95b6`) | Removidos `copyLockBtn`, `pinModalOverlay`, `SECURITY_PIN_SHA256`, `requireCopyUnlock` e bloqueio de cópia; agregados públicos Apache-2.0 abertos (`docs/SECURITY_AUDIT.md`). |
| **B4** | Números contraditórios (`SHA`, `testes`, `DIAGSEC`, retenção, `%`, denominadores, `null%`, `ESPEC`, `/10k` vs `/100k`, `F01`) | **FECHADO** | Parte 2 (`36f6083`) | Bug newest-first corrigido (`P2-1`: `14.430.324 / 298.329 / 46.134`), `>99%` retenção, `ESPEC` 100%, Chart 1 `F32–F33` dinâmico, alerta `INCONSISTENCIA_PROVAVEL` em `F01`/`F012`, nota `DIAGSEC` (`4.792` AIHs únicas; total de linhas `supr.` — redigido na Etapa 1A), `/100k` equivalentes (`117,46` / `436,68`), SSOT dinâmico (`project-profile.js`). |
| **B5** | Páginas duplicadas/fora de lugar, Semana 1 mostrando Semana 2, lente Executiva com `Technical Architecture`, formulário semanal editável público | **FECHADO** | Parte 3 (`3de95b6`) | Views dedicadas distintas (`annual-cohort`, `age-distribution`, `charts`); sync estrito `docs/weeks/w1..w4` + `#quickLogCard` oculto; modo **Somente Leitura público** padrão com toggle *Rascunho Local*; ordem crescente `1.0/1.0b → 3.`; Cover Executiva separada de `Technical Architecture`. |
| **B6** | Busca incompleta (`CID-10 J18`, `pneumonia`), vazamento de keywords/PT no EN, consulta persistindo ao trocar idioma | **FECHADO** | Parte 3 (`3de95b6`) | `assets/js/search-index.js` separa `displayText` (idioma puro) de `keywords`, busca multi-token, entrada honesta de escopo para `CID-10 J18`/`pneumonia` (sem inventar contagens), `depressão` com/sem acento e limpeza automática em EN↔PT. |
| **B7** | Gate fraco (`verify_release_gates.py` prometia 7, executava 6; lista fixa) | **FECHADO** | Parte 4 (`6a1b548`) | `7/7` controles reais executados dinamicamente em todo o repositório (`_iter_repo_files()` + `find_interval_leaks()` + `artifact_count == len(artifacts)`). |
| **B8** | CI sem lockfile (`requirements.txt` em vez de `requirements.lock`) | **FECHADO** | Parte 4 (`6a1b548`) | `.github/workflows/ci.yml` usa `cache-dependency-path: requirements.lock`, `pip install --no-cache-dir -r requirements.lock` e `pip check`; paridade `10/10` documentada em `docs/GOVERNANCE_AND_SECURITY_ROUTINE.md`. |
| **B9** | Monólito/CSP (`index.html` ~18,8k linhas, `unsafe-inline`, `innerHTML` + import JSON) | **PARCIAL INTENCIONAL — ACEITO PELO AUTOR** | Parte 4 (`6a1b548`) | **Concluído:** `<style>` extraído para `assets/css/index-core.css` (~816 linhas), `assets/js/security-sanitize.js` (`stripDangerousKeys`, `sanitizeImportedState`, `sanitizeUrl`) conectado a `V3`/`V2`/`V1`/import/links, CSP endurecida com `connect-src 'none'; font-src 'self' data:;`. **Residual transparente (aceito formalmente por Gabriel Gomes da Silva em `2026-12-21`):** `'unsafe-inline'` mantido temporariamente para o bootstrap `<script>` legado (preserva compatibilidade com 18 suítes que inspecionam `index.html`); remoção total planejada em refatoração futura dedicada (`docs/SECURITY_AUDIT.md` Seção 6). |
| **B10** | A11y parcial (`article role="button"`, modal/contraste/teclado, busca, `h1`, tabelas) | **FECHADO** | Parte 4 (`6a1b548`) | Zero `<article role="button">`, 3 botões nativos `.ws-niche-cta-btn`, `1` `<h1>` visível por rota, `skip-to-content`, `aria-label` na busca, focus trap + retorno de foco no `Escape`/Close, contraste AA `>= 4,5:1` inclusive em badges translúcidos (`--warning: #92400e`), `.table-wrap` com `tabindex="0"`, `role="region"` e `aria-label` dinâmico. |

### P2 — Texto, Método e Evolução (`C1–C5`)

| ID | Descrição Original | Status | Parte / Branch | Evidência Principal (Arquivo / Teste) |
| :--- | :--- | :---: | :--- | :--- |
| **C1** | Vazamento PT↔EN, formatos mistos, concordância (`0–17 Anos Estrito`, `132 DBCs únicos`), `Menu Especial` em EN, `supr.`, título sem espaço, emoji | **FECHADO** | Parte 5 (`fix/part5-text-science-final-audit`) | Concordância revisada (`Faixa Estrita de 0 a 17 Anos`, `132 arquivos DBC`, `Em preparação`, `pendente`, `em desenvolvimento`), `'Protocol Review Gate'` na UI EN, `'Barrier 1'` em EN, `132` chamadas `.toLocaleString()` localizadas (`en-US`/`pt-BR`), `0` mojibake (`tests/test_part5_text_science_and_final_audit.py`). |
| **C2** | `'Prevalência'` em `CID10_SEMANTIC_AND_F01_REPORT.md:58`; `'Quantum'` apenas visual | **FECHADO** | Partes 1 e 5 | `CID10_SEMANTIC_AND_F01_REPORT.md:58` usa `"volume de AIHs do Capítulo V"`; `'Quantum UI / BI'` substituído por `'Web Observatory & BI'` e comentários explicitam que `.q-*` é apenas token visual de layout. |
| **C3** | Científicos não executados (`B/C 132m`, intercensais, padronização, validação externa, `ICSAP`) | **FECHADO (ROTULADO)** | Parte 5 (verificado) | Mantidos honestamente como protótipo exploratório / bloqueio pendente de autorização ou validação externa em `src/scientific_increments.py`, `docs/PART5_SCIENTIFIC_INCREMENTS_AND_BLOCKERS.md`, `README.md` e UI. |
| **C4** | Pages antigo (`docs/legacy_pages_bridge/` não implantada; decisão explícita) | **FECHADO** | Parte 5 (`fix/part5-text-science-final-audit`) | Decisão formal de Gabriel registrada em `docs/legacy_pages_bridge/README.md`: **Opção A escolhida** (repositório canônico único, `NOT DEPLOYED`, sem repositório stub extra). |
| **C5** | Performance mobile (medir antes de otimizar) | **FECHADO** | Parte 5 (`fix/part5-text-science-final-audit`) | Medição Edge Headless CDP (`390×844@2x`, 3 execuções medianas) **ANTES** (`part5_perf_before.json`) e **DEPOIS** (`part5_perf_after.json`) após remoção de camadas radiais/aurora e adição de `content-visibility: auto` + desativação de animações decorativas contínuas em `<= 600px`. |

---

## Decisão de Publicação
`PR #29` (`b751e23`), `PR #30` (`8092792`) e `PR #31` (`3e37025`) foram mesclados à `main` com `3/3` workflows verdes (`CI`, `CodeQL` e `Pages`) e validados criptograficamente pelos Juízes Gêmeos (`local == origin/main == GitHub == Pages`). A criação de tag/GitHub Release permanece pausada localmente em [`docs/RELEASE_NOTES_v5.7.0.md`](./RELEASE_NOTES_v5.7.0.md) até autorização explícita de Gabriel Gomes da Silva.

> **Nota aditiva de reabertura (`2026-12-22` — Auditoria Externa Guiada Muse):** A passada cega de **`Ma'at (Auditor)`** reabriu achados P0/P1 (ver **Seção 5** de [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./AUTHOR_DEVELOPMENT_DIARY.md) e **Entrada `10`** de [`docs/TWIN_JUDGES_LEARNING_LOG.md`](./TWIN_JUDGES_LEARNING_LOG.md)) e mantém **`VETO ABSOLUTO`** ativo (`D1=0`, `D5=0`, `D7=0`) — portanto **nenhum** status histórico acima autoriza divulgação ampla ou selo `VERIFIED EVIDENCE`. Identidades oficiais vigentes: **`Ptah (Executor)`**, **`Ma'at (Auditor)`** e **`Thoth (Assinatura/Expansão/Evidência Pública)`**.
