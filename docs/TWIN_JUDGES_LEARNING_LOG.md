# Registro de Aprendizado da Tríade de Juízes — Ptah (Executor), Ma'at (Auditor) & Thoth (Assinatura/Expansão/Evidência Pública)

> **Propósito:** Memória técnica versionada, consultável e livre de dados sensíveis, segredos, PINs ou células `1–4` deriváveis. *(Historicamente iniciado como "Agentes Gêmeos — Juiz Executor & Juiz Auditor"; nomes egípcios oficiais adotados em `2026-12-22` na **Entrada `11`**, preservando Entradas `01–10` intactas.)* Cada entrada liga erro/acerto → causa raiz → decisão → alternativa rejeitada → evidência → teste que captura o erro → nova regra futura. Nunca reescrevemos o passado para esconder erro: correções referenciam entradas anteriores.

---

## Entrada 01 — `2026-12-21` (Baseline `018b063` / PR #28) · Revisão de Proveniência (`Entradas 01–36`) & Diagnóstico de Causa Raiz da Parte 1 (`A1–A4`)

* **Contexto e releitura do diário:** Relidas as **Entradas `01–36`** de [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./AUTHOR_DEVELOPMENT_DIARY.md). A blindagem inicial de `v5.6.0` (Entrada `27`) e a limpeza documental da Parte 1 anterior (Entrada `30`) reduziram exposições diretas, porém a auditoria de `21/12/2026` comprovou que vazamentos secundários e contradições continuavam ativos no repositório (`A1–A4`).
* **Causas raiz identificadas antes da implementação (`A1–A4`):**
  1. **`make_cell()` rotulava célula complementar `>= 5` como `"<5"`** (`src/privacy_filter.py:38-44`, falha **A2**): mascarava visualmente, mas contradizia o significado real do símbolo e induzia leitura impossível quando comparado a drill-downs.
  2. **Contagens brutas `1–4` preservadas em múltiplos pontos do payload público** (`src/privacy_filter.py:276-281` em `annual_analytics.monthly_series`, além de `cell["count"]` bruto em `chapter_v_by_age`, `length_of_stay`, `factorial_profile`, `cid10_semantic` e `secondary_chapter_v`, falha **A4** e **A1**): apenas `display` ou `publicCount` eram adicionados, deixando números brutos acessíveis ao frontend e ao JSON embutido.
  3. **`drilldown_rows` não era reconstruído a partir da matriz suprimida** (`chapter_v_by_age`, falha **A1**): permitindo derivar por subtração/cruzamento células suprimidas na tabela principal.
  4. **Supressão complementar incompleta para limites apertados** (ex.: vetores em que um par `<5` mais uma célula pequena positiva `>= 5` fechavam exatamente o total, ou tabelas `2D` onde `len(sup) == 1` era checado sem verificar viabilidade de intervalos `[1,4]` vs `[5, ∞)`).
  5. **Vazamentos narrativos/residuais em documentos e testes** (`docs/PROVENANCE_MATRIX_ABC.md:43`, `docs/PART5_SCIENTIFIC_INCREMENTS_AND_BLOCKERS.md:62`, `docs/SCIENTIFIC_REVALIDATION_P1.md:50,52`, `docs/historical_2015_2025_report.md:41`, `docs/RELEASE_NOTES_v4.0.0.md:26`, `docs/AUTHOR_DEVELOPMENT_DIARY.md:277,351,429,446`, `tests/test_adversarial_privacy_audit.py:65`, falha **A3**): notas explicativas e mensagens de assert citavam equações de subtração e percentuais exatos que permitiam reconstruir células `<5`.
  6. **Efeito colateral de razão em `DIAS_PERM` (`total_days / mean_days`):** manter `mean_days` ou `total_days` em linha/mês suprimido permitia inferir o denominador inteiro `<5` pela divisibilidade.
* **Alternativas rejeitadas:**
  - *Manter `count` bruto e esconder apenas no JS:* rejeitada (viola privacidade na origem; qualquer inspeção do HTML público expõe o valor).
  - *Usar lista fixa de arquivos em testes de privacidade:* rejeitada (permitiu que novos docs e mensagens de erro vazassem equações).
  - *Reescrever Entradas antigas do diário ocultando os erros:* rejeitada (substituída por redação pontual rastreável apenas dos valores deriváveis, com referência cruzada explícita à nova Entrada `37`).
* **Novas regras derivadas (aplicadas já na Parte 1):**
  - `R-PRIV-01`: `"<5"` é exclusivo para célula primária `1–4`; supressão complementar de célula `>= 5` usa obrigatoriamente `"suppr."` (`"supr."` na UI PT-BR).
  - `R-PRIV-02`: Toda tabela/série/drill-down pública passa por verificador linear de viabilidade de intervalos (`[1, 4]` para primárias, `[5, ∞)` para complementares), nunca apenas contagem `len(sup) == 1`.
  - `R-PRIV-03`: `drilldown_rows` é sempre derivado diretamente da matriz já suprimida (nunca do dado bruto).
  - `R-PRIV-04`: Em linha/mês/coorte com contagem suprimida, limpar `pct`, `mean_days`, `total_days`, `zero_day_los_count` e `chapter_v_share_pct` deriváveis.
  - `R-PRIV-05`: Varredura automatizada de privacidade e anti-derivação percorre **todos** os arquivos versionados de texto do repositório (`.md`, `.py`, `.js`, `.html`), nunca apenas uma lista estática.
* **Status desta entrada:** Diagnóstico concluído antes da implementação; resultados finais e parecer do `Juiz Auditor` serão anexados na **Entrada 02**.

---

## Entrada 02 — `2026-12-21` (`fix/part1-privacy-p0-complementary`) · Fechamento da Parte 1 (`A1–A4`): Ciclo Completo `Juiz Executor → Juiz Auditor (R1 BLOQUEIO → R2 APROVADO)`

* **Resultado final da Parte 1:** **`APROVADO` por consenso dos dois Agentes Gêmeos** (`0` P0 abertos, `0` P1 abertos; `6/6` portões `verify_release_gates.py`, `113/113` testes `pytest`, `161` artefatos SHA-256, Edge CDP desktop/mobile PT/EN com `0` erros JS e `0` `NaN`/`null%`). Sem `push`, merge ou release — aguardando autorização explícita de Gabriel.
* **Por que a segunda revisão independente (`Juiz Auditor`) foi decisiva (R1 `DIVERGÊNCIA / BLOQUEIO` → R2 `APROVADO`):**
  1. **P0-1 (propagação entre blocos JSON):** `pilot_2025_12.sex_distribution.depressive_f32_f33.total` permaneceu aberto enquanto `chapter_v_by_age`, `icd10_groups`, `los_subgroups` e `ms132[2025-12]` suprimiam `depressive_episodes`. *Correção:* propagação automática de `sg_total_map["depressive_episodes"]` em `src/privacy_filter.py:989-1003` + regressão em `tests/test_privacy_filter.py` e `tests/test_adversarial_privacy_audit.py`.
  2. **P0-2 (derivação cruzada Markdown ↔ JSON):** `docs/annual_2024_report.md` ainda exibia valores abertos em `2024-01`, `2024-07`, `2024-08` e em `F32` `15–17a`, além de ranking sem rótulo parcial (`Top-15`), e `docs/EPIDEMIOLOGICAL_EXPANSION.md:24` expunha contagem pequena em `TPDISEC1`. *Correção:* paridade total com `DEFAULT_HARNESS_SNAPSHOT` (`supr.`/`<5`), nota explícita **Top-15 — Partial Display** e trava de paridade Markdown ↔ JSON no teste adversarial.
  3. **P0-3 (consistência da redação histórica no diário):** embora Entradas `21, 27, 33, 34` já tivessem sido redigidas, Entradas `05, 13, 15, 19, 20` ainda continham subcódigos/valores `<5` capazes de comprometer o ciclo `2×2` da série histórica. *Correção:* varredura completa das `483` linhas de `docs/AUTHOR_DEVELOPMENT_DIARY.md` e redação pontual com referência cruzada à Entrada `37` + trava automatizada contra retorno dos tokens.
  4. **P1-1 (bug de idempotência em `public_*`):** `f01_sex_counts` e `f01_espec_counts` não restauravam `prev_pub` antes de `_suppress_dict_counts()`, convertendo `<5` em `"suppr."` na 2ª passagem e gerando inviabilidade numérica em `annual_2024`. *Correção:* restauração de `prev_pub` em `src/privacy_filter.py:958-967` + asserção de idempotência estrita (`p1 == p2`).
  5. **P1-2 (marginal `"suppr."` reconstruível):** `annual_2024.chapter_v_by_age.age_totals["5 to 9 years"]` estava `"suppr."` sem nenhuma célula suprimida dentro da coluna. *Correção:* passo `3` em `_apply_matrix_suppression()` garantindo `>= 1` célula positiva suprimida em toda marginal suprimida (`EDGE R2` confirmou `supr. supr.` na Tabela `1.1` e no drill-down).
  6. **P1-3 (checagem de inviabilidade `sum(min) > rem`):** `find_interval_leaks()` agora bloqueia atribuições impossíveis de `"suppr."` cujo piso somado exceda o residual.
  7. **P2-2 / P2-3:** `index.html:1843` (`110 → 113` em PT-BR), `docs/CID10_SEMANTIC_AND_F01_REPORT.md:58` (plural neutro `"menos de 5 AIHs (<5) apresentaram"` + `"volume de AIHs do Capítulo V"`), `docs/annual_2024_report.md:4` (`LOCKED` removido) e confirmação `ddLeaks17InAiHsCol: false` no `EDGE R2`.
* **Acerto adicional pego pela verificação visual ao vivo (Edge CDP):**
  - Substituído array legado em `Menu Especial` (`index.html`) que exibia `5 / 34 / 74` em vez de `suppr. / suppr. / 74`; corrigido `null%` no Gráfico 3 (`assets/js/workspace-shell.js`) e localização `suppr. → supr.` em PT-BR (`fmtSem`).
* **Novas regras permanentes derivadas (`R-PRIV-06` .. `R-PRIV-09`):**
  - `R-PRIV-06`: Propagar obrigatoriamente supressão de subgrupo (`depressive_episodes`, etc.) para **todos** os blocos derivados (`sex_distribution`, `los_subgroups`, `icd10_groups`, `highlights`, relatórios Markdown).
  - `R-PRIV-07`: Toda rotina que reescreve `None` mantendo `public_*` deve restaurar `prev_pub` antes de re-executar supressão (idempotência real) e passar por `sum(comp_min) + sum(prim_min) <= rem`; nenhuma marginal `"suppr."` pode ficar sem célula suprimida interna.
  - `R-PRIV-08`: Testes adversariais cruzam obrigatoriamente `JSON ↔ Markdown ↔ Diário ↔ UI` (não apenas regexes fixas).
  - `R-PRIV-09`: Plural neutro com `<5` (*"menos de 5 AIHs"*), rankings parciais rotulados (`Top-N`), e sincronização simultânea `EN` + `PT-BR` em todo bump de contagem.
* **Pendência transparente encaminhada à Parte 2 (não bloqueante para privacidade):**
  - **`P2-1`:** `ms132[2024-01]` registra `raw_rows=407, after_munic_res=407` em vez de `122.143 / 2.803` (sem impacto de privacidade `<5`; será investigado e corrigido na **Parte 2 — Verdade dos Números e Escopo**).
  - *Endurecimento opcional futuro (Parte 5):* checagem de contração forte (`hi - lo == 1`) em somas cruzadas esparsas e supressão temporal complementar quando só `1` mês do ano contém `<5`.

---

## Entrada 03 — `2026-12-21` (`fix/part2-numbers-scope-ssot`) · Fechamento da Parte 2 (`A2, A5, A7, A8, B4` + `P2-1`): Ciclo `Juiz Executor → Juiz Auditor (R1 BLOQUEIO → R2 APROVADO)`

* **Resultado final da Parte 2:** **`APROVADO` por consenso dos dois Agentes Gêmeos** (`0` P0, `0` P1, `0` P2 pendentes; rubrica `9,4–9,6/10` nas 7 dimensões; `6/6` gates `verify_release_gates.py`, `118/118` testes `pytest`, `162` artefatos SHA-256, Edge CDP desktop `1440×900` e mobile `390×844` com `final_errors: []`, `overflowX <= 0`, `0` `NaN`/`null%`). Branch mantida estritamente local — sem `push`, merge ou início da Parte 3 até autorização explícita de Gabriel.
* **Causas raiz corrigidas (`P2-1`, `A2`, `A5`, `A7`, `A8`, `B4`):**
  1. **`P2-1` (bug de ordem newest-first em `_latest_passing_runs_by_comp`):** `read_execution_history()` retorna eventos do mais recente para o mais antigo, mas o loop sobrescrevia `out[comp]` mantendo a execução inicial de `2026-12-09` (sem `reconciliation`). *Evidência da correção:* `2024-01` reconciliado (`122.143 / 2.803 / 407`), `2024` anual idêntico a `annual_analytics` (`1.558.079 / 34.454 / 5.281`), e acumulado `2015–2025` atualizado de `14.308.588 / 295.933` para **`14.430.324 / 298.329 / 46.134`** (`reconciliation_balanced = True`; zero contagens clínicas alteradas).
  2. **`pct` em células suprimidas vs. totais públicos (`src/privacy_filter.py`):** zerado `pctOfChapterV = None` em blocos suprimidos (`F50-F59`, `F70-F79`, `F99`) e `capv_primary_pct`/`diagsec2_to_9_pct = None` quando numerador suprimido; restaurado `yearly_series[*].chapter_v_share_pct` em todos os 11 anos (`2024 = 2,18%`, `2025 = 2,32%`) pois ambos os totais são públicos.
  3. **`A5` (spread contaminado no Sandbox):** `{ ...recSingle, ...historical/annual }` herdava `after_age_0_17 = 504` e categorias de `2025-12`, produzindo `46.134 − 0 = 504`. Substituído por `buildScopeRec()`, com reconciliação e SHA-256 por escopo (`132/132`, `12/12`, mês único).
  4. **`A7` e `A8` (escopo `MOC` vs `MG` e paridade de nichos):** rótulos explícitos `Montes Claros/MG (MUNIC_RES 314330)` em `scopeTag`, `scopeBadgeLbl`, cabeçalhos e `chartMetaBarHtml`; aviso explícito de paridade Executivo/Técnico e sincronização EN/PT dos Nichos A/B/C (`715`, `416`, `150`, `Scorpionism · T63.2`, `COVID-19 · B34.2`).
  5. **`B4` (consistência e SSOT):** retenção `>99% (supr.)` / `>99% (suppr.)` (zero `0%`), `ESPEC` exibindo todas as 5 especialidades (`100%` de `715`), denominador dinâmico no Gráfico 1 (`55 F32–F33 AIHs`), alerta `INCONSISTENCIA_PROVAVEL` em `F01`/`F012` nos rankings e Gráfico 3, nota `DIAGSEC` (`4.792` AIHs únicas com `DIAGSEC1`; total de linhas em `fact_secondary_diagnoses` redigido como `supr.` na Etapa 1A para impedir subtração de `<5` em `DIAGSEC2..9`), equivalências `/100k` (`117,46` e `436,68`) com nota de escalas distintas no Government Brief e `SCIENTIFIC_REVALIDATION_P1.md`, e remoção de `136 SHA-256` / `(29 entries)` fixos.
* **Por que a revisão independente do `Juiz Auditor` foi decisiva (R1 `DIVERGÊNCIA / BLOQUEIO` → R2 `APROVADO`):**
  - **P0-A:** `README.md:329` e cópias EN/PT embutidas em `index.html:1354,1701` ainda expunham `F32` em `15–17a` (`2024`) aberto — alinhados a `suppr.` / `supr.` sem `%`, espelhando `docs/annual_2024_report.md:41`.
  - **P0-B:** `CHANGELOG.md:28,53,63` ainda continha valores `<5` / equações residuais das revisões antigas — redigidos pontualmente com referência às Entradas `37` e `38`.
  - **P2-A..D:** corrigidos `PROVENANCE_MATRIX_ABC.md` (linha `50 → 52`), rótulo `DIAS_PERM` suprimido (`index.html:18548-18549`), cabeçalho `AI_DISCLOSURE_AND_PROVENANCE.md` (`4.0.1 → 5.7.0`) e descrição honesta da diferença técnica `DIAGSEC1 vs DIAGSEC1..9` na Entrada `38` *(total duplo redigido como `supr.` na Etapa 1A)*.
* **Novas regras permanentes derivadas (`R-NUM-01..05` & `R-PRIV-10`):**
  - `R-NUM-01`: Ao consumir históricos ordenados *newest-first*, nunca sobrescrever a entrada mais recente válida com entradas antigas; exigir o registro mais recente com `reconciliation.raw_rows`.
  - `R-NUM-02`: Nunca usar spread (`{ ...base, ...override }`) entre escopos distintos de reconciliação; construir cada escopo explicitamente via `buildScopeRec()`.
  - `R-NUM-03`: Todo percentual cujo numerador seja suprimido recebe `None` (`supr.`/`suppr.`); percentuais calculados apenas entre dois totais públicos `>= 5` permanecem exibidos.
  - `R-NUM-04`: Taxas em bases distintas (`/10k` vs `/100k`) sempre exibem badge de base e equivalente numérico na escala comum com aviso de não comparabilidade direta.
  - `R-NUM-05`: Toda contagem de artefatos, testes e entradas de diário na UI é lida dinamicamente de `PROJECT_PROFILE_CONFIG` (zero `136`/`29` hardcoded).
  - `R-PRIV-10`: Toda redação de valor `<5` ou equação residual aprovada em `docs/*.md` e no diário é obrigatoriamente replicada em `README.md`, nas cópias EN/PT embutidas em `index.html` e no `CHANGELOG.md`, com trava automatizada em `tests/test_adversarial_privacy_audit.py`.

---

## Entrada 04 — `2026-12-21` (`fix/part3-real-function-controls`) · Fechamento da Parte 3 (`B1, B2, B3, B5, B6`): Função Real, Open Exports Apache-2.0, Páginas Distintas & Busca Limpa

* **Resultado final da Parte 3:** **`APROVADO` por consenso dos dois Agentes Gêmeos** (`0` P0, `0` P1, `4` micro-achados P2 corrigidos imediatamente antes do commit; rubrica `9,3–9,6/10` nas 7 dimensões; `6/6` gates `verify_release_gates.py`, `124/124` testes `pytest`, `163` artefatos SHA-256, `39` entradas no diário, Edge headless CDP 3× PT/EN `47/47` rotas com `errors: []` e `mobile_cover_overflow: 0`). Branch mantida estritamente local — sem `push`, merge ou início da Parte 4 até autorização explícita de Gabriel.
* **Causas raiz corrigidas (`B1, B2, B3, B5, B6`):**
  1. **`B1` (botões silenciosamente inertes):** `opHarnessStageIdx` inicializava em `9` e `menuEspecialSimStep` em `6`, fazendo `+1` e `Run All` parecerem mortos. *Correção:* inicializadores em `3/9` e `2/5`, efeito imediato `1/6` no Replay, wrap de ciclo, `opRunCount` e banners `role="status"` em PT e EN.
  2. **`B2` (filtros parciais):** drill-down `1.1`, `1.6` e `DIAS_PERM` não seguiam busca CID-10/faixa etária, e `% Proporção` não atingia KPIs nem drill-down. *Correção:* filtragem integrada + KPIs anuais em `2015–2025`, avisos explícitos de escopo nas seções não estratificadas, restauração completa de `epiFilter` + `analyticsMode='count'` no `Reset`, e restauração de `#epiExplorerTable` preservando a mensagem LGPD/ECA em modo público.
  3. **`B3` (bloqueio de PIN em observatório público):** downloads `.json`/`.md` e cópia exigiam PIN sem documentação. *Correção:* removidos `copyLockBtn`, `pinModalOverlay`, `SECURITY_PIN_SHA256`, `requireCopyUnlock` e bloqueio global de cópia; downloads/cópia abertos sob **Apache-2.0** (apenas agregados sanitizados `<5` suprimidos), documentado em `docs/SECURITY_AUDIT.md`.
  4. **`B5` (páginas duplicadas, ordem, semana e modo público):** `annual-cohort` e `age-distribution` espelhavam `charts-indicators`; `docs/weeks/w1` abria com `quickLogCard` e estado editável público; `renderAnalytics()` estava fora de ordem numérica; Capa Executiva mostrava `Technical Architecture`. *Correção:* páginas dedicadas distintas, sincronização estrita `docs/weeks/w1..w4`, modo somente leitura público padrão com toggle *Rascunho Local*, ordem crescente `1.0/1.0b → 1.1 → 1.1b → 1.2 → 1.3 → 1.4a/b → 1.5 → 1.6 → 2. → 3.`, separação da Capa Executiva e `14.3M → 14.4M` em `navigation-schema.js`.
  5. **`B6` (busca incompleta e vazamento):** substring exata falhava em `"CID-10 J18"` / `"pneumonia"`, `doc.text` misturava `keywords` e PT+EN, e a consulta persistia ao trocar idioma. *Correção:* `displayText` separado de `keywords` (estritamente no idioma ativo), matching multi-token normalizado, entrada honesta de escopo para `CID-10 J18`/pneumonia (sem inventar contagens), `depressão` com/sem acento e limpeza automática em EN↔PT.
* **Micro-achados P2 do `Juiz Auditor` corrigidos antes do commit:**
  - `P2-1` (`index.html`): `activeSubDenom.n` trocado de `Number(...)` para `fmtNum(...)`, evitando `n=NaN` ao isolar subgrupo suprimido (`<5`/`suppr.`).
  - `P2-2` (`assets/js/navigation-schema.js`): removida keyword órfã `'pin'` em `audit/exports`.
  - `P2-3` (`docs/SECURITY_AUDIT.md`): atualizado cabeçalho para referenciar `v5.7.0 Parte 3 (2026-12-21)`.
  - `P2-4` (`tests/test_part2_ssot_and_semantics.py`): atualizado comentário `106/31 → 124/39`.
* **Novas regras permanentes derivadas (`R-FUNC-01..05`):**
  - `R-FUNC-01`: Todo simulador/step-through inicializa em estágio intermediário (nunca no máximo) e mantém feedback `role="status"` que muda visivelmente a cada clique.
  - `R-FUNC-02`: Ao formatar denominadores ou totais possivelmente suprimidos (`<5`/`suppr.`) em subtítulos ou filtros, usar sempre `fmtNum()` / `fmtPub()` — nunca `Number()` cru (evita `n=NaN`).
  - `R-FUNC-03`: Superfícies públicas de observatório Apache-2.0 com agregados sanitizados nunca aplicam bloqueio de cópia/PIN no cliente; proteção real reside na remoção de microdados e supressão `<5` na origem.
  - `R-FUNC-04`: Em busca bilíngue, `displayText` e `keywords` são sempre campos distintos: `keywords` nunca entra no `excerpt` e `displayText` contém exclusivamente o idioma ativo; trocar idioma sempre limpa a consulta.
  - `R-FUNC-05`: Toda página de catálogo (`research/*`, `docs/weeks/*`) deve ter verificação automatizada de unicidade de conteúdo e sincronização rota ↔ formulário; formulários públicos abrem em modo somente leitura por padrão.

---

## Entrada 05 — `2026-12-21` (`fix/part4-engineering-gates-a11y`) · Fechamento da Parte 4 (`B7–B10`): Gate Real `7/7`, CI Lockfile, Extração CSP/XSS & WCAG AA

* **Resultado final da Parte 4:** **`APROVADO` por consenso dos dois Agentes Gêmeos** (`0` P0, `0` P1, achados `P2-1..P2-3` corrigidos imediatamente antes do commit; rubrica **`9,0–10,0/10`** nas 7 dimensões; **`7/7` release gates PASS**, **`130/130` testes `pytest`**, **`166` artefatos SHA-256**, **`40` entradas no diário**, Edge headless CDP Parte 4 `100% PASS` e regressão Parte 3 `47/47` rotas PT/EN com `errors: []`). Branch mantida estritamente local — sem `push`, merge ou início da Parte 5 até autorização explícita de Gabriel.
* **Causas raiz corrigidas (`B7–B10`):**
  1. **`B7` (gate prometia 7, executava 6, com lista fixa):** `scripts/verify_release_gates.py` reestruturado com `7` funções explícitas (`check_ssot_version_and_lock`, `check_active_ui_hygiene`, `check_small_cell_and_derivation`, `check_privacy`, `check_security`, `check_markdown_links`, `check_manifest`), varredura dinâmica de repositório inteiro (`_iter_repo_files()`), `find_interval_leaks()` no snapshot embutido e verificação `artifact_count == len(artifacts)`.
  2. **`B8` (CI sem lockfile):** `.github/workflows/ci.yml` atualizado para `cache-dependency-path: requirements.lock`, `pip install --no-cache-dir -r requirements.lock` e `pip check`. Evidência registrada em `docs/GOVERNANCE_AND_SECURITY_ROUTINE.md` (`10/10` pacotes alinhados, `No broken requirements found`).
  3. **`B9` (superfície `unsafe-inline` / monólito):** `<style>` (~816 linhas / ~22 KB) extraído para `assets/css/index-core.css?v=5.7.0` (`index.html` reduzido para `18.388` linhas); lógica de sanitização extraída para `assets/js/security-sanitize.js?v=5.7.0` (`escapeHtml`, `stripDangerousKeys`, `safeJsonParse`, `sanitizeImportedState`, `sanitizeUrl`) conectada a `localStorage` (`V3`, `V2`, `V1`), importação JSON e links `githubAuditUrl`; CSP endurecida com `connect-src 'none'; font-src 'self' data:;`.
  4. **`B10` (WCAG AA parcial):** removidos os 3 `<article role="button">` da Capa em favor de `<button type="button" class="ws-niche-cta-btn">` nativos; hierarquia única de `<h1>` (`1` visível por rota); `skip-to-content`; `aria-label` explícito na busca; `role="dialog" aria-modal="true"` + focus trap `Tab`/`Shift+Tab` + retorno de foco no Search Modal, Drawer e Modal de Auditoria; contraste AA no tema claro (`#0e7490`, `#047857`, `#0f766e`, `#92400e`, `#7e22ce`, `#be123c`); `.table-wrap` acessível por teclado (`tabindex="0"`, `role="region"`, `aria-label` dinâmico PT/EN).
* **Micro-achados P2 do `Juiz Auditor` corrigidos antes do commit:**
  - `P2-1` (`assets/css/design-system.css`): `--warning` e `--viz-amber` escurecidos no tema claro de `#b45309` para `#92400e` (com `--warning-soft` `rgba(146,64,14,0.10)`), mantendo AA `>= 4,5:1` mesmo em badges translúcidos.
  - `P2-2` (`assets/js/workspace-shell.js`, `index.html`, `assets/js/scroll-manager.js`): retorno de foco no `Escape` para Drawer e Modal de Auditoria, `CSS.escape(retId)` no seletor de foco e `aria-label` dinâmico em `.table-wrap` ao trocar EN↔PT.
  - `P2-3` (`README.md`, `docs/RELEASE_NOTES_v5.7.0.md`): sincronizado `6/6 → 7/7` release gates; `JSON.parse` legado em `V1/V2` trocado por `safeJsonParse` em `index.html`.
* **Novas regras permanentes derivadas (`R-ENG-01..04`):**
  - `R-ENG-01`: Todo gate de release deve ter correspondência 1-para-1 entre contagem prometida na docstring e funções executadas, varrendo o repositório dinamicamente (nunca lista fixa).
  - `R-ENG-02`: Contraste WCAG AA (`>= 4,5:1`) deve ser validado sobre fundos **reais compostos** (incluindo badges translúcidos `rgba(...)`), não apenas sobre `#ffffff` puro.
  - `R-ENG-03`: Todos os caminhos de fechamento de modais/drawers (`Close`, `Backdrop`, `Escape`) devem restaurar o foco ao elemento acionador.
  - `R-ENG-04`: Contagem de release gates (`7/7`) entra no mesmo radar SSOT de `automatedTestCount`, `manifestArtifactCount` e `diaryEntryCount`.

---

## Entrada 06 — `2026-12-21` (`fix/part5-text-science-final-audit`) · Fechamento da Parte 5 (`A6, C1–C5`) & Auditoria Final do Inventário (`23/23`): Consenso `APROVADO`

* **Resultado final da Parte 5 e do ciclo completo (`Partes 1–5`):** **`APROVADO` por consenso dos dois Agentes Gêmeos** (`0` P0, `0` P1, `2` micro-achados `P2` cosméticos corrigidos imediatamente antes do commit; rubrica **`9,6–10,0/10`** nas 7 dimensões; **`7/7` release gates PASS**, **`135/135` testes `pytest`**, **`168` artefatos SHA-256**, **`41` entradas no diário**, Edge headless CDP `part3_func_matrix_report.json` `47/47` PT/EN e `part4_a11y_report.json` `100% PASS` com `errors: []`). Inventário final em [`docs/FINAL_AUDIT_INVENTORY_2026_12_21.md`](./FINAL_AUDIT_INVENTORY_2026_12_21.md): **`22` FECHADOS · `1` PARCIAL INTENCIONAL (`B9`) · `0` NÃO VERIFICADOS**. Branch mantida estritamente local — sem `push`, merge, tag ou release até autorização explícita de Gabriel.
* **Causas raiz corrigidas (`A6, C1–C5`) + fechamento dos `P2`:**
  1. **`A6` (mancha decorativa sobre o herói):** `.ws-cover-aurora`, `.pub-hero::before`, `.pub-card::after` e `.q-card.glow::after` desativados em `assets/css/workspace.css` e `assets/css/design-system.css`; gradientes radiais substituídos por `var(--surface)` sólido. Confirmado nos **4 screenshots reais** (`dark/light × PT/EN`) e em `part5_perf_after.json` (`heroOverlaysActive: true → false`).
  2. **`C1` (concordância PT-BR, vazamentos PT↔EN, locale numérico e mojibake):** corrigidos `'0–17 Anos Estrito' → 'Faixa Estrita de 0 a 17 Anos'`, `'132 DBCs Únicos' → '132 arquivos DBC'`, `'In Preparation' / 'Pending' / 'In Development'` em PT, `'Menu Especial' → 'Protocol Review Gate'` na UI EN, `'Barreira 1' → 'Barrier 1'` em EN; localizadas **`132` chamadas `.toLocaleString()`** (`38` em `assets/js/workspace-shell.js` + `94` em `index.html`) com `isEn ? 'en-US' : 'pt-BR'`; varredura mojibake: **`0` hits**.
  3. **`C2` e `C3` (semântica epidemiológica e protótipos honestos):** confirmado `docs/CID10_SEMANTIC_AND_F01_REPORT.md:58` com `"volume de AIHs do Capítulo V"` (zero `prevalência`); `'Quantum UI / BI'` substituído por `'Web Observatory & BI'` e comentários explicitam que `.q-*` é apenas token visual; itens científicos não executados permanecem rotulados honestamente como protótipo/bloqueio.
  4. **`C4` (decisão Pages antigo):** registrada em `docs/legacy_pages_bridge/README.md` (`Opção A` escolhida pelo autor, `DECISION RECORDED`, `NOT DEPLOYED`).
  5. **`C5` (performance mobile medida `BEFORE → AFTER` em `390×844@2x`, mediana de 3 execuções):** `animatedElementsCount`: **`18 → 4` (-77,8%)**, `domContentLoadedMs`: **`906,6 → 883,5 ms`**, `loadEventMs`: **`908,6 → 885,1 ms`**, `firstContentfulPaintMs`: **`952 → 940 ms`**, `routeSwitchAvgMs`: **`126,9 → 126,8 ms`**, `mobileOverflowX`: **`0`**, `heroOverlaysActive`: **`true → false`**.
  6. **Micro-achados `P2` do `Juiz Auditor` corrigidos antes do commit:** removido `@keyframes obsAuroraDrift` morto (`assets/css/workspace.css`), removido `|` excedente em `docs/BUILD_JOURNAL.md:36` e esclarecida a contagem histórica `v2.3.0` (`5`) vs `SEC-AUD-06..07` em `docs/SECURITY_AUDIT.md:16`.
* **Novas regras permanentes derivadas (`R-TXT-01..03` & `R-PERF-01`):**
  - `R-TXT-01`: Nenhum `.toLocaleString()` sem locale explícito (`isEn ? 'en-US' : 'pt-BR'`) é permitido em superfícies bilíngues.
  - `R-TXT-02`: Testes de vazamento PT↔EN devem ancorar-se no contexto do idioma alvo (ex.: bloco EN) para não disparar falso positivo em rótulos legítimos da versão PT-BR.
  - `R-TXT-03`: Um residual **PARCIAL INTENCIONAL** transparente com roadmap documentado (`B9` `'unsafe-inline'`) é sempre preferível a declarar fechamento cosmético não comprovado.
  - `R-PERF-01`: Toda otimização mobile deve registrar `runs` brutos + mediana em cenários `BEFORE`/`AFTER` comparáveis, reportando ganhos estruturais determinísticos (elementos animados, overlays, overflow) sem exagerar ruído de latência.
* **Aceite formal & autorização (`2026-12-21`):** Gabriel Gomes da Silva **aceitou formalmente o residual intencional `B9`** (`'unsafe-inline'` no `<script>` legado até refatoração modular futura) e autorizou a **Opção A** (`git push` da branch `fix/part5-text-science-final-audit` para o GitHub, sem merge, tag ou release).

---

## Entrada 07 — `2026-12-21` (`fix/part5-text-science-final-audit`) · Correção Pós-Push do YAML de CI (`.github/workflows/ci.yml:37`, Ref. Entrada `05` / `6a1b548`)

* **Causa raiz detectada na verificação remota do GitHub Actions:** os runs `50951373920` (Parte 4, `6a1b548`) e `50955159600` (Parte 5, `c3b5326`) falharam imediatamente (`jobs: []`) com erro de parse YAML porque o valor de `name:` em `.github/workflows/ci.yml:37` continha `: ` sem aspas (`controls: SSOT+Lock`), disparando `yaml.scanner.ScannerError`. O teste `test_b8_ci_installs_from_requirements_lock_and_all_deps_pinned()` checava apenas substrings de texto e não parseava o YAML.
* **Correção aplicada:**
  1. Aspas duplas adicionadas ao `name:` da linha `37` em `.github/workflows/ci.yml`.
  2. `test_b8_ci_installs_from_requirements_lock_and_all_deps_pinned()` (`tests/test_part4_engineering_gates_a11y.py`) reforçado com `yaml.safe_load()` sobre `ci.yml` (`isinstance(parsed_ci, dict) and "jobs" in parsed_ci`) e sobre todos os `*.yml`/`*.yaml` em `.github/`. Total de testes mantido em **`135`**.
* **Alternativa rejeitada:** *Remover o texto descritivo dos 7 controles do nome do step* — rejeitada por perder rastreabilidade visual no log do GitHub Actions; citar o valor entre aspas preserva clareza e validade YAML.
* **Nova regra permanente derivada:**
  - `R-ENG-05`: Todo arquivo YAML de workflow/configuração em `.github/` editado deve ser validado via `yaml.safe_load()` em `pytest` antes de qualquer `push` — checagem por substring nunca substitui parse estrutural.

---

## Entrada 08 — `2026-12-21` (`main` `3e37025` → `docs/local-release-milestone-2026-12-21`) · Fechamento Pós-Merge (`PR #29/#30/#31`), Auditoria Criptográfica & Marco Local

* **Resultado final em `main` (`3e37025`):** **`APROVADO` por consenso dos dois Agentes Gêmeos** (`0` P0, `0` P1; rubrica **`9,7–10,0/10`** nas 7 dimensões). Paridade comprovada em `final_local_vs_github_integrity_audit.json`: `local_head == origin_head == github_head == 3e37025952eecfde4426f3aa2d5298c3cb3f23a0`, `local_tree == github_tree == f88d27f7a67bdb2dd4f74fcf11b2e94f7bd66fa6` (`181/181` arquivos idênticos, zero microdados/segredos), `168/168` hashes SHA-256 válidos, `9/9` `raw.githubusercontent.com` + `5/5` `gomesai.github.io` idênticos byte a byte, e **`3/3` workflows pós-merge verdes** (`CI` `50961780060`, `CodeQL / Push on main` `50961778808`, `pages build and deployment` `50961778723`).
* **O que a verificação ao vivo pós-merge (`PR #30` → `PR #31`) ensinou:**
  1. Mesmo após `7/7` em `README.md` e `RELEASE_NOTES_v5.7.0.md`, a página `qa-testing` em `assets/js/workspace-shell.js:2055-2066` ainda exibia `6/6` / `Six deterministic release gates` — detectado na inspeção ao vivo do GitHub Pages e fechado imediatamente no **`PR #31`** (`3e37025`) com trava permanente em `test_b7_*`.
  2. Diferença `168` (manifesto) vs `181` (Git tree) verificada diretamente em `acquisition/services/security_guard.py:245-286`: os `13` arquivos fora do manifesto são legítimos (próprio manifesto, `.gitkeep` e arquivos ainda fora da allowlist — `P2-1` anotado para inclusão futura de `scripts/`, `requirements.lock`, `CHANGELOG.md`, `CITATION.cff`, `CONTRIBUTING.md`).
  3. Achado `P2-2` (`FINAL_AUDIT_INVENTORY_2026_12_21.md:58` com frase pré-merge) corrigido neste registro local; `P2-3` registrado (em scripts de auditoria futuros, ler `stdout` final de `pytest`, não `stderr` de teste negativo).
* **Marco local:** registrado sem `push`, tag ou GitHub Release na branch local `docs/local-release-milestone-2026-12-21` (`docs/RELEASE_NOTES_v5.7.0.md`, `CHANGELOG.md`, `docs/FINAL_AUDIT_INVENTORY_2026_12_21.md`).
* **Nova regra permanente derivada:**
  - `R-INT-01`: Toda conclusão de ciclo/merge exige validação criptográfica tripla (`local HEAD^{tree}` == `GitHub API commit/tree` == bytes publicados no `Pages`), além de inspeção visual ao vivo da rota de QA/SSOT e conferência explícita do escopo de `generate_project_integrity_manifest()`.
  - `R-DIARY-01`: Toda alteração verificada (código, pipeline, UI, testes, CI, privacidade, segurança, governança, merges ou marcos de release) exige registro rigoroso em primeira pessoa em `docs/AUTHOR_DEVELOPMENT_DIARY.md` (com etiquetas de proveniência, zero PII/`1–4`/caminhos locais e `diaryEntryCount` sincronizado no SSOT) — condição bloqueante para aprovação do `Juiz Auditor` (ver `.agent/rules/diary-sync-protocol.md`, `.agent/rules/twin-judges-protocol.md` e `docs/DIARY_SYNC_PROTOCOL.md`). Registrada na **Entrada `42`** (Marco Histórico do Observatório & primeiro passo estrutural para um futuro agente real de IA).

---

## Entrada 09 — `2026-12-21` (`docs/local-release-milestone-2026-12-21`) · Evolução para a Tríade Permanente (`3º Juiz — Harness & Design Científico`), Fundações Científicas Verificadas & `38` Regras Permanentes

* **Decisão do autor (`Opção A` aprovada em `2026-12-21`):** integrar os aprendizados dos dois Juízes Gêmeos (`Entradas 01–08`, `31` regras) ao Harness principal de coleta/processamento transformando-o no **3º Juiz permanente** (`JUIZ HARNESS & DESIGN CIENTÍFICO`), com foco em extração/processamento determinístico de micro e macro dados públicos e web design científico iluminado e acessível, além de atualizar os **Juízes 1 e 2** com literatura científica revisada por pares e padrões de repositórios sêniores.
* **Artefatos criados/atualizados:**
  1. [`.agent/rules/triad-harness-designer-judge.md`](../.agent/rules/triad-harness-designer-judge.md) (`trigger: always_on`): definição completa do 3º Juiz e das regras `R-DATA-01..03`, `R-VIZ-01..03` e `R-TRIAD-01`.
  2. [`docs/SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md`](./SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md): consolidação das **10 referências científicas/institucionais** (*RECORD* 2015, *Datasheets for Datasets* 2021, *Kahn DQA* 2016, *FAIR* 2016, *CDC/NCHS & Eurostat SDC*, *WHO Data Design Language*, *Chartability / IEEE VIS*, *Bang Wong / Okabe-Ito* 2011, *Claus Wilke*, *NIST AI RMF / NEJM AI / Nature Medicine*) e **6 repositórios/referências open-source sêniores** (`AlertaDengue/PySUS`, Fiocruz/`CIDACS`, `OHDSI/DataQualityDashboard`, `unionai-oss/pandera` + `duckdb/duckdb`, `sdcTools/sdcTable`, `vega/vega-lite`).
  3. [`.agent/rules/twin-judges-protocol.md`](../.agent/rules/twin-judges-protocol.md): evolução formal para a **Tríade Permanente** (upgrades no Juiz 1 e 3 novas lentes independentes no Juiz 2 sobre os Juízes 1 e 3).
  4. **Cumprimento de `R-DIARY-01`:** **Entrada `43`** registrada em ordem cronológica dentro do Marco Histórico de [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./AUTHOR_DEVELOPMENT_DIARY.md) (`diaryEntryCount: 43`).
* **Alternativa rejeitada:** *Substituir o cálculo determinístico Python/SQL do Harness por geração probabilística ou adicionar novas dependências externas ao `requirements.lock` / CDN ao GitHub Pages* — rejeitada por violar determinismo, privacidade `<5` e a arquitetura estática auditável.
* **`+7` novas regras permanentes derivadas (`31 → 38`):**
  - `R-DATA-01`: Contratos explícitos *Conformance / Completeness / Plausibility* (Kahn + `Pandera` `lazy=True`) em toda nova extração pública.
  - `R-DATA-02`: *RECORD* + *Datasheets for Datasets* + *FAIR* (fonte, versão, `latin-1`/drift DATASUS e limites explícitos).
  - `R-DATA-03`: Verificação anti-diferenciação hierárquica (CDC/Eurostat SDC) em toda nova agregação.
  - `R-VIZ-01`: *Chartability* + paleta *Okabe-Ito* (nunca depender só de cor, AA `>= 4,5:1`, teclado e alternativa tabular/textual).
  - `R-VIZ-02`: *Wilke* + *WHO Data Design Language* + iluminação segura (`A6`, zero *chart junk*, denominadores e IC 95% visíveis).
  - `R-VIZ-03`: Separação rígida entre camada Executiva/Pública e camada Técnica/Científica.
  - `R-TRIAD-01`: *NIST AI RMF* + independência estrita da Tríade (nem Juiz 1 nem Juiz 3 se autoaprovam; divergência = parada; `R-DIARY-01` obrigatória para os 3).

---

## Entrada 10 — `2026-12-22` (`main` `adc6fa8` → branch local `docs/etapa0-external-audit-diary`) · Etapa 0: Auditoria Externa Guiada (Muse 21–22/12/2026), Fortalecimento do Juiz 2 (`VETO ABSOLUTO`) & Didática no Diário

* **Origem e escopo:** recebimento do **Prompt Mestre Final (`22/12/2026`)**, consolidando as auditorias externas guiadas e revisadas pelo desenvolvedor (canal **Muse**, `21` e `22/12/2026`, comparando `018b063` → `adc6fa8`). Etapa 0 executada estritamente **somente leitura no código** (zero edição em `src/`, `assets/`, `index.html`, `scripts/`, `tests/`, `.github/`, `bi/`, `sql/`).
* **Fortalecimento do `Juiz 2` (`juiz-auditor-v2`) e veredito:** passada cega obrigatória (sem conclusões do Executor), poder de veto, autoridade de reabertura e rubrica **`D1–D12` (0–3)**. **Veredito da Etapa 0: `VETO ABSOLUTO`** contra fechamento, divulgação ampla ou release (`D1 = 0`, `D2 = 1`, `D3 = 1`, `D5 = 0`, `D7 = 0`).
* **Novos achados P0 descobertos pela passada cega (somente classe e `arquivo:linha`, zero valor protegido):**
  1. `src/population_rates.py:125`: argumento inteiro `<5` hardcoded em código de produção antes do mascaramento de saída.
  2. `index.html:5948-5986`: quebra de supressão complementar via `chapter_v_top2_cnes_share_pct` em `ward_specialty_and_network`.
  3. `index.html:5501-5515`, `src/privacy_filter.py:448-466`, `bi/dax_measures.dax:121-128`: derivação exata entre pares `raw` e `plausible_only`.
  4. `index.html:14230-14243` (e blocos análogos do snapshot): exposição de destinos IBGE específicos com `<5` e contração estreita de subcélulas `<5`.
  5. `docs/AUTHOR_DEVELOPMENT_DIARY.md:386`: classe textual não redigida na Entrada `30` (agendada para redação rastreável na **Etapa 1**).
  6. Confirmação dos P0-2/P0-3/P0-4/P0-5 reportados pelo Muse (`tests/test_adversarial_privacy_audit.py`, `scripts/verify_release_gates.py:136-151`, `tests/test_p0_ssot_and_privacy.py:51,55`, `DIAGSEC`, `handleHarnessImport` sem remáscara + spread DEMO+REAL + `innerHTML` sem escape + export `...state` rotulado `"public sanitized aggregates"`).
* **Conferência da didática no Diário (`docs/AUTHOR_DEVELOPMENT_DIARY.md`):** antes da Etapa 0, `0` presentes completos · `7` parciais · `6` ausentes. Todos os **13 itens didáticos** foram inseridos na nova **Seção 5** do Diário em 1ª pessoa (sem alterar código nem SSOT durante a Etapa 0).
* **Alternativa rejeitada:** *Deflagrar correções de código imediatamente ou manter os fechamentos anteriores como "0 P0 / 0 NÃO VERIFICADOS"* — rejeitada porque viola a parada obrigatória da Etapa 0 e a regra de nunca sustentar afirmação pública mais forte que a evidência.
* **Nova regra permanente derivada:**
  - `R-EXT-01` (**Auditoria Externa Guiada e Revisada pelo Desenvolvedor**): toda auditoria externa entra no Prompt Mestre seguindo obrigatoriamente os 7 passos (`Registrar → Confrontar em passada cega → Classificar → Aprender → Incorporar → Reportar → Fechar com nova refutação`), nunca sendo arquivada sem confronto nem obedecida sem evidência.

---

## Entrada 11 — `2026-12-22` (`docs/etapa0-external-audit-diary`) · Adoção Oficial das Identidades Egípcias (`Ptah · Ma'at · Thoth`) + Atualização do 3º Juiz (`Thoth`)

* **Decisão do autor (`2026-12-22`):** entre quatro conjuntos mitológicos avaliados e registrados em 1ª pessoa em `docs/AUTHOR_DEVELOPMENT_DIARY.md` (`L676-702` — Grego: *Hefesto/Têmis/Hermes*; Nórdico: *Brokkr/Forseti/Odin*; Egípcio: ***Ptah/Ma'at/Thoth***; Judaico-cristão: *Bezaleel/Salomão/Gabriel*), Gabriel adotou oficialmente o **conjunto egípcio**, sempre acompanhado da função técnica:
  1. **`Ptah (Executor)`** — constrói, forja e implementa com evidência, testes e contratos de dados.
  2. **`Ma'at (Auditor)`** — verdade, equilíbrio e justiça; auditor independente com poder de veto/bloqueio, passada cega, refutação adversarial e dona da rubrica `D1–D12`.
  3. **`Thoth (Assinatura/Expansão/Evidência Pública)`** — escrita, registro, ciência e comunicação; diário, selo (`TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT • VERIFIED EVIDENCE` / `PTAH • MA'AT • THOTH`), proveniência, cards, prova em 60s e expansão modular honesta (mantendo custódia determinística do Harness e design científico acessível).
* **Arquivos atualizados:** `.agent/rules/twin-judges-protocol.md`, `.agent/rules/triad-harness-designer-judge.md`, `.agent/rules/diary-sync-protocol.md`, `docs/SCIENTIFIC_AND_ENGINEERING_FOUNDATIONS_TRIAD.md`, `docs/DIARY_SYNC_PROTOCOL.md`, `docs/TWIN_JUDGES_LEARNING_LOG.md`, `docs/RELEASE_NOTES_v5.7.0.md`, `CHANGELOG.md`, `docs/FINAL_AUDIT_INVENTORY_2026_12_21.md` e `tests/test_part4_governance_and_provenance.py`. Entradas históricas `01–10` e `01–43` preservadas sem reescrita.
* **Lembrete de rigor:** nome mitológico é identidade, **não** evidência científica nem substituto da função técnica. O **`VETO ABSOLUTO` de `Ma'at` (`D1=0`, `D5=0`, `D7=0`) permanece ativo** — nenhum selo `VERIFIED EVIDENCE` está autorizado enquanto houver P0/P1 abertos.

---

## Entrada 12 — `2026-12-22` (`fix/etapa1-p0-privacy-exact`) · Etapa 1 (`1A + 1B`): Fechamento de `P0-1..P0-4`, Barreira Global Fail-Closed, Desarme de Oráculos & Teste do Termômetro

* **Contexto e autorização:** execução em dois sub-blocos locais (`1A: 6327d75` → parada curta → `1B`) com decisão explícita de Gabriel de **manter o histórico Git intacto** (zero reescrita/force-push; nota transparente registrada na **Entrada `44`** de `docs/AUTHOR_DEVELOPMENT_DIARY.md` de que redigir o `HEAD` não apaga commits antigos, forks ou caches). Protótipos SVG do selo (`Ptah · Ma'at · Thoth`) aprovados visualmente em artefato e mantidos fora do painel até o levantamento do veto de `Ma'at`.
* **Causa raiz e correções estruturais:**
  1. **Motor & superfícies (`1A`):** removido literal `<5` de `src/population_rates.py`, protegido `Dynamic Methodological Guardrail Banner` (`bi/dax_measures.dax` / `model.bim`), aplicada supressão complementar em pares `raw` vs `plausible_only`, limpo `outside_top_munics` quando total externo suprimido, zerado `chapter_v_top2_cnes_share_pct` com qualquer CNES suprimido, promovidas quebras etárias múltiplas sob total `<5` a `suppr.` com rechecagem de marginais de coluna (idempotência estrita), suprimidos totais duplos `DIAGSEC`, substituídas barras `<5` proporcionais por `14%` tracejado neutro, formatador `fmtTblCnt()` seguro sem `NaN`, e conectado `find_global_snapshot_leaks()` fail-closed a `acquisition/services/dashboard_sync.py`.
  2. **Oráculos e autoexclusões (`1B`):** removida `rule_self_files` de `scripts/verify_release_gates.py` (única exclusão explícita: `PROJECT_INTEGRITY_MANIFEST.json`, só hashes) e removidos todos os regexes/valores/CIDs reais de `verify_release_gates.py`, `tests/test_adversarial_privacy_audit.py`, `tests/test_p0_ssot_and_privacy.py` e `tests/test_p1_ibge_rates_and_pages.py`; criado **`test_thermometer_planted_synthetic_leaks_must_fail_gate_and_solver`** (7 violações sintéticas plantadas exigindo falha do solver e do gate).
* **Alternativas rejeitadas:**
  - *Criar flag de bypass em `dashboard_sync.py` para manter fixture antiga de 5 linhas em `test_dashboard_sync.py`* — rejeitada porque enfraqueceria a barreira fail-closed; atualizou-se apenas a fixture sintética (`21 / 10 / 11`).
  - *Manter regexes-oráculo reais com autoexclusão de arquivos de teste/gate* — rejeitada porque transforma teste e gate em oráculos de privacidade (`P0-2`/`P0-3`).
* **Novas regras permanentes derivadas:**
  - **`R-PRIV-11` (Anti-oráculo & Termômetro Obrigatório):** testes e gates não podem conter valores protegidos reais, equações residuais reais nem autoexclusão silenciosa; toda nova classe de proteção exige teste do termômetro com fixture sintética plantada provando que o gate falha.
  - **`R-PRIV-12` (Barreira Global Fail-Closed):** `dashboard_sync.py` e `verify_release_gates.py` executam `find_global_snapshot_leaks()` cobrindo inteiros `1–4` em chaves de contagem, vetores de intervalo, pares de sensibilidade, destinos IBGE externos `<5`, share Top-2 CNES, totais duplos `DIAGSEC` e quebras etárias sob total `<5`.
* **Passada cega de `Ma'at (Auditor)` (`c2b6e212-3dd6-4412-8b46-01df00e4034a`):** **`VETO ABSOLUTO` mantido · `D1 = 1/3`** (zero célula `1–4` exata ou oráculo real reproduzido no escopo lido; `P0-4`, `population_rates.py`, `top2_cnes_share_pct`, `territorial_flow`, `diary L386` e `N_AIH` em `test_platform_redesign.py` confirmados fechados). **5 achados estruturais impedindo `D1 >= 2`:** (1) bypasses de chaves dinâmicas, `pct`/LOS e vetores ausentes em `find_global_snapshot_leaks()` (`src/privacy_filter.py:1713-1966`); (2) extensões omitidas no gate/teste (`.bim/.sql/.yml/.py/.json`) e `META_SKIP` amplo; (3) medidas DAX cruas sem wrapper `Public <5 Safe` (`F01`, `Secondary Cap V`, `Depressive F32-F33`, `Chapter V Plausible`); (4) divergência Markdown↔JSON em `docs/EPIDEMIOLOGICAL_EXPANSION.md:15` + semântica `"suppr."` sob pai `<5`; (5) `assets/js/workspace-shell.js:505` (`Math.max` `NaN` potencial) e `index.html:17700-17702` (`fmtNum` em `crossCheck`). *Limitação:* `Ma'at` operou somente leitura sem shell/browser. **Lição confirmada:** reabertura de `Ma'at` não é derrota — é a governança impedindo fechamento prematuro.
* **Sub-bloco 1C e reauditoria cega de `Ma'at` (`956433ac-2c1c-4c5e-8825-969b5c8e5bab`):** após fechar os 5 achados estruturais (`find_global_snapshot_leaks` global + `_walk_suppressed_stats` + resíduo de mortalidade, extensões `.bim/.sql/.yml/.yaml/.py/.json` no gate/teste + termômetro `7–10`, `30` medidas DAX com `4` novos wrappers `<5` e `7` cruas com `isHidden: true`, `docs/EPIDEMIOLOGICAL_EXPANSION.md:15,18` com emenda **`R-PRIV-01`**, e guardas `Math.max`/`fmtPub`), **`D1-código` subiu para `2/3`** (`D1-execução = 1` teto sem shell na subagente; execuções de `Ptah`: `HARDENED_GLOBAL_LEAKS: 0`, `SNAPSHOT_IDEMPOTENT: True`, `170` artefatos, **`7/7` gates**, **`136/136` pytest**). **`VETO ABSOLUTO` geral mantido** pelas Etapas `2–6` (`P0-5`/`D5=0`, `D7=0`) e fila residual fina (`META_SKIP` por correspondência exata em vez de substring `"order"→"disorder"`, `stat_keys`/`uniqueAihCount`, vetores `ms24`/`yearly_series`/`ms132`/`blocks_summary`, `index.html:17662-17663`, `workspace-shell.js:444,450`, `'supr.'` em `isSupVal` e `Chapter V Primary AIHs` `isHidden`) encaminhada à **Etapa 2**.

---

## Entrada 13 — `2026-12-22` (`fix/etapa2-allowlist-global-f01`) · Etapa 2: Allowlist Fail-Closed, Prova Global Completa, Redução de Quasi-Identificador `F01` & Fila Residual de `Ma'at`

* **Escopo:** fechamento de `P1-1` (allowlist de publicação, sanitização de meses não-`VALIDATED`, supressão complementar em `highlights`/`peak_month_chapter_v`), `P1-3` (redução de quasi-identificadores em `f01_audit` sob estabelecimento único) e fila residual fina do Sub-bloco `1C` (`EXACT_META_SKIP`, `stat_keys`, `uniqueAihCount`, vetores `ms24`/`yearly_series`/`blocks_summary`/`plausibility`/`zero_day`/`ms132`, paridade cruzada, UTF-8 estrito + `.yml/.yaml` no gate, `8` medidas DAX cruas ocultas + guardas `<5` em `%`/LOS, `fmtPub`/`dispMaskedCount`/`'supr.'` na UI e drift de `BUILD_JOURNAL.md`).
* **Alternativa rejeitada:** *Manter `META_SKIP` por substring ou blacklist de campos proibidos* — rejeitada porque substring `"order"` oculta `"disorder"` e blacklist deixa qualquer bloco novo passar sem sanitização.
* **Nova regra permanente derivada:**
  - **`R-PRIV-13` (Allowlist Fail-Closed, Quasi-ID `F01` & Correspondência Exata):** toda superfície pública é construída exclusivamente por allowlist de chaves (chaves desconhecidas são descartadas e auditadas sem valor); séries mensais são mascaradas independentemente de `status`; blocos com concentração em estabelecimento único ocultam extremos individuais de idade/LOS; exceções de esquema em testes/gates usam apenas correspondência exata de chave.
* **Passada cega de `Ma'at (Auditor)`:** Concluída em modo somente leitura (`aae4f3a4-c4c7-4758-ac51-6fbab66c118c`, sem shell/browser) sobre `fix/etapa2-allowlist-global-f01`. Zero vazamentos de célula `1–4` reproduzidos nas tentativas de refutação. Notas: `D1-código = 2/3`, `D1-execução = 1/3` (teto read-only), `D2 = 2/3`, `D3 = 2/3`, `D5 = 0/3` (Etapa 3), `D7 = 0/3` (Etapa 6). Fila residual registrada (sem vazamento `1–4`): `workspace-shell.js` (`Number()` -> `"NaN"` e fallback `'14–17y'` em vez de `f01_age_band_public`), checagem direta de `PUBLIC_ANNUAL_ALLOWED_KEYS`/`PUBLIC_HISTORICAL_ALLOWED_KEYS` em `find_global_snapshot_leaks`, guarda `<5` em `DIAGSEC1 Completeness %` e `fmtPub()` em `index.html:18023`. Etapa 2 aprovada para parada e avanço à Etapa 3 (`P0-5 / D5`); **VETO GERAL** mantido até Etapas 3–6.


---

## Entrada 14 — `2026-12-22` (`fix/etapa3-import-export-xss-state`) · Etapa 3: Importação Remascarada, Aritmética Verificada, Exportação Separada, XSS & Estado Somente Leitura (`P0-5 / D5`)

* **Escopo:** fechamento de `P0-5` / `P1-4` / `P1-5` / `P1-6` (remáscara `<5` na importação, remoção do spread DEMO sob log real, verificação aritmética de `reconciliation_balanced`, escape/coerção em `section2LosHtml` e campos importados, separação entre exportação pública sanitizada e backup privado local, checkboxes de automação/rigor/repro realmente desabilitados em modo somente leitura, reinício de passo do sandbox ao trocar estudo/escopo) + fechamento dos `4` achados finos da fila residual da Etapa `2`.
* **Alternativa rejeitada:** *Manter um único botão `Export JSON` com todo `...state` e apenas adicionar aviso no texto* — rejeitada porque notas privadas (`notebooks`, `logs`, `fields`, `checks`) e snapshots brutos continuariam saindo sob cabeçalho público Apache-2.0.
* **Nova regra permanente derivada:**
  - **`R-SEC-01` (Importação Remascarada, Aritmética Verificada & Separação Exportação Pública vs. Backup Privado):** todo payload importado no cliente passa por allowlist, coerção/escape e remáscara `<5`, nunca herda campos de snapshot DEMO e tem `reconciliation_balanced` recalculado aritmeticamente; exportação pública sanitizada nunca inclui notas/checklists privados do navegador.
* **Passada cega de `Ma'at (Auditor)`:** Reauditoria cega concluída (`6c1af555-d6b5-491d-a342-49a9690a7137`, somente leitura) após fechamento dos `4` achados do VETO inicial (`maskCountsDeep` fail-closed + `sanitizeNonCountNumeric`, ausência de double-escaping em `fmtPub`, escape em `section2LosHtml`/`section3RecHtml`/`workspace-shell.js` e `fieldsTableBody` travado em `!localWorkbenchEdit`). Notas: `D1-código = 2/3`, `D1-execução = 1/3`, `D5-código = 2/3`, `D5-execução = 1/3`, `D7 = 0/3`. Fila residual fina anotada (sem vazamento/XSS): ampliar `NON_COUNT_NUMERIC_KEYS` para taxas float (`mean_los_cap_v`, `pctOfChapterV`, etc.), normalizar `public_total.display` e registrar que `node` ausente no PATH aciona fallback estático em `_run_node_security` (runtime JS/browser ao vivo `não verificado`). **VETO da Etapa 3 levantado** para avançar à Etapa 4; **VETO GERAL** mantido até Etapas 4–6.


---

## Entrada 15 — `2026-12-22` (`fix/etapa4-ssot-gate-manifest-truth`) · Etapa 4: SSOT Único, Fallbacks Honestos (`P1-8`), Reconciliação `P1-9` & Manifesto Completo (`P1-7`)

* **Escopo:** remoção de fallbacks numéricos obsoletos (`118/162/161/38`) em `assets/js/workspace-shell.js`, remoção do campo morto `monthly_series_132`, reconciliação `P1-9` (`8` pilares de reprodutibilidade, `d-1..d-7` `done: true`, `Mode 3` dinâmico, `146` testes alinhados no SSOT), inclusão de `scripts/verify_release_gates.py`, `requirements.lock`, `CITATION.cff`, `CHANGELOG.md` e `tests/test_etapa4_ssot_gate_manifest_truth.py` no `PROJECT_INTEGRITY_MANIFEST.json` (`176` artefatos), validação de `version`/`required_core` no gate e fechamento dos `3` achados finos de `security-sanitize.js` da Etapa `3`.
* **Alternativa rejeitada:** *Atualizar os números dos fallbacks (`118 -> 146`) em `workspace-shell.js`* — rejeitada porque qualquer fallback numérico hardcoded volta a ficar obsoleto e mascara falhas do `project-profile.js` (invariante da Etapa 4: falha honesta `'N/A'`, nunca número antigo).
* **Nova regra permanente derivada:**
  - **`R-SSOT-01` (Zero Fallback Numérico Obsoleto & Manifesto Completo):** componentes de UI nunca usam números históricos como fallback quando o SSOT falha (`'N/A'` explícito); o manifesto SHA-256 inclui obrigatoriamente o próprio gate de release, `requirements.lock`, `CITATION.cff`, `CHANGELOG.md` e `PROJECT_METADATA.json`.
* **Passada cega de `Ma'at (Auditor)`:** Reauditoria cega concluída (`12f8e9bf-7e45-470b-935c-acd892a0996a`, somente leitura) após correção dos `4` desvios `P1-9` do VETO inicial (`8 Pilares`, `0/8`, `146` no `I18N.en` e `BUILD_JOURNAL.md`, `47 entradas`, `readmeHtml` Sec. 2.A `132/132` CLI-gated e Gate 4 `yml/yaml`). Notas: `D3=2/3`, `D1-código=2/3`, `D2=2/3`, `D5-código=2/3`, `D6=1/3` (Etapa 5), `D7=0/3` (Etapa 6). **VETO da Etapa 4 levantado** para avançar à Etapa 5; **VETO GERAL** mantido até Etapas 5–6.


---

## Entrada 16 — `2026-12-22` (`fix/etapa5-function-filters-search-content`) · Etapa 5: Reset Completo, Lentes sem Perda de Contexto & Busca Combobox (`P1-10`–`P1-12`)

* **Escopo:** restauração completa de estado em `epiFilterResetBtn` (`epiFilter`, `analyticsMode`, `analyticsScope`, `annualChartMetric`, `epiModalAlertId`), debounce de `180ms` em `epiFilterQuery`, preservação de `nav.activeRoute` ao alternar entre **Executivo** e **Técnico**, busca global com `role="combobox"`/`listbox`/`option`/`aria-activedescendant`/`aria-live="polite"` + debounce `140ms` e deduplicação por `routeId` em `assets/js/search-index.js`.
* **Alternativa rejeitada:** *Manter navegação automática para `overview/executive-summary` ou `engineering/architecture` ao trocar de lente* — rejeitada porque fazia o usuário perder a página que estava lendo (`P1-11`).
* **Nova regra permanente derivada:**
  - **`R-UX-01` (Preservação de Contexto na Troca de Lente, Reset Integral & Combobox ARIA):** trocar lente (`Executivo`/`Técnico`) ou idioma nunca descarta a rota ativa; botões de Reset restauram escopo, métrica, período e filtros; inputs de busca global seguem padrão `combobox`/`listbox`/`option` com `aria-live` e debounce.
* **Passada cega de `Ma'at (Auditor)`:** Concluída (`0cdad970-8d08-4622-bf76-71b9f096826a`, somente leitura) sobre `fix/etapa5-function-filters-search-content`. Reset completo, preservação de rota nas lentes, busca `combobox`/`listbox`/`option`/`aria-live` com debounce e deduplicação por `routeId` confirmados em código (`D2=2/3`, `D6=2/3`, `D7=0/3` Etapa 6). Drift P2 em `docs/BUILD_JOURNAL.md:36` corrigido (`149`). **VETO da Etapa 5 levantado** para avançar à Etapa 6; **VETO GERAL** mantido até Etapa 6.


---

## Entrada 17 — `2026-12-22` (`fix/etapa6-a11y-mobile-ci-closure`) · Etapa 6: Acessibilidade, CI Pinned & Inventário Final (`P1-13`–`P1-15`)

* **Escopo:** definição de `--border-strong` (claro/escuro), ajuste de `--primary: #1d4ed8` (`6,70:1` vs `#ffffff`), `:focus-visible`, `<noscript>` fallback, remoção de `aria-live="polite"` de `#wsCustomStage`, `aria-labelledby` em `#epiAuditModal`, pin `pip==24.3.1` em `.github/workflows/ci.yml`, `tests/test_etapa6_a11y_ci_and_closure.py` e `docs/FINAL_AUDIT_INVENTORY_2026_12_22.md`.
* **Alternativa rejeitada:** *Declarar conformidade WCAG AA apenas por ajuste de CSS* — rejeitada pelo invariante 6 do Prompt Mestre (sem prova ao vivo em navegador, leitor de tela, zoom e mobile, não há afirmação WCAG AA).
* **Nova regra permanente derivada:**
  - **`R-A11Y-01` (Tokens de Contraste & Limites ao Vivo Declarados):** `aria-live` aplica-se apenas a regiões de status dedicadas (nunca ao palco inteiro); nenhuma afirmação `WCAG AA` é publicada sem prova ao vivo em navegador, teclado e leitor de tela.
* **Passada cega de `Ma'at (Auditor)`:** Concluída (`3735c1de-f253-4298-8919-2abfa69140f8`, somente leitura) sobre `fix/etapa6-a11y-mobile-ci-closure`. Tokens CSS, `<noscript>`, `aria-labelledby`, remoção de `aria-live` em `#wsCustomStage`, `pip==24.3.1` no CI e inventário final confirmados (`D7=1/3` teto sem prova ao vivo, `D12=1/3`; typo `178→179` corrigido). **Etapa 6 APROVADA**; **VETO GERAL** mantido até autorização de Gabriel e prova ao vivo.


---

## Entrada 18 — `2026-12-22` (`fix/terminologia-etaria-0-17-eca`) · Terminologia Etária ECA (`0–17`), Revistas-Parâmetro & Proveniência do Selo

* **Escopo:** substituição de `8` ocorrências em `assets/js/workspace-shell.js` (`L1069, 1330, 1398, 1401, 1416, 1432, 1433, 1458`) para `crianças e adolescentes` / `children and adolescents` segundo o ECA (`<12` criança, `12–17` adolescente), preservando `L1417` (`1 to 4`), sem alterar número, faixa, denominador ou definição; registro da regra permanente em `.agent/rules/triad-harness-designer-judge.md` e `README.md` com as `10` revistas-parâmetro e o SHA-256 `9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c` de `media_1797967364202_2fc2e0ad.jpg`.
* **Novas regras permanentes derivadas:**
  - **`R-TERM-01` (Terminologia Etária ECA `0–17`):** o recorte `0–17` nunca reduz adolescentes (`12–17`) a "crianças"; usa `crianças e adolescentes` / `infantojuvenil` (`children and adolescents aged 0–17`), reservando `Pediatric` ao nome técnico do observatório/serviço quando definido.
  - **`R-PUB-01` (Rigor de Revistas-Alvo & Bloqueio de Selo):** publicações seguem o parâmetro editorial das `10` revistas de saúde pública/pediatria listadas; risco à publicação científica ou veto de `Ma'at` bloqueia prospecção e aplicação do selo `VERIFIED EVIDENCE`.
* **Auditoria de `Ma'at (Auditor)`:** Auditoria cega concluída (`fddf1616-3822-45c0-81e6-906b15dd0197`, somente leitura) sobre `fix/terminologia-etaria-0-17-eca`. Terminologia ECA (`8` + `L1176`), Selo `IN DEVELOPMENT` discreto em todos os painéis, aviso `not peer review` e busca `"selo"` confirmados (`D1–D6,D8–D11=2/3; D7=1/3; D12=1/3`; handler `Escape` adicionado ao modal). Bloco 1 **APROVADO**; **VETO GERAL** mantido sobre `VERIFIED EVIDENCE` e `WCAG AA` até prova ao vivo.

---

## Entrada 19 — `2026-12-22` (`feat/grande-atualizacao-etapa1-coleta-bc`) · Etapa 1: Bronze `2015–2025`, Separação de Rejeições & Régua RECORD/10 Revistas

* **Escopo:** `core/contracts.py`, `core/bronze.py`, `core/protocol_gate.py`, `studies/series_2015_2025.py`, `tests/test_menu_especial_and_studies.py`, `tests/test_series_2015_2025.py`.
* **Descoberta metodológica relevante (Estudo C):** Na base SIH/SUS MG `0–17` (`2020–2025`), `100%` das `3.992` AIHs identificadas estão codificadas em `B34.2` (`U07.1 = 0`, `U07.2 = 0`), refletindo a regra de faturamento hospitalar do SUS e exigindo transparência explícita nos termos do *RECORD Statement* (não tratar `B34.2` como sinônimo de confirmação laboratorial sem vínculo SIVEP-Gripe).
* **Nova regra permanente derivada:**
  - **`R-BRONZE-02` (Partição Explícita de Rejeições Etárias):** Toda ingestão Bronze separa `rejected_adults_18_plus`, `rejected_invalid_age` e `rejected_unknown_age`, mantendo a soma exata `rejected_adults_or_invalid_age` sem misturar adultos com registros ignorados ou inválidos.

---

## Entrada 20 — `2026-12-22` (`feat/grande-atualizacao-etapa2-faixas-etarias`) · Etapa 2: Supressão 2D, Ataque de Derivação `k/4k` & Fechamento das Ressalvas P1

* **Escopo:** `studies/series_2015_2025.py`, `studies/etapa2_age_matrix.py`, `tests/test_etapa2_age_matrix.py`.
* **Causa raiz capturada pelo próprio solver:** em matrizes esparsas (Estudo A, `<1 ano` em Montes Claros), `k` células `<5` cuja soma iguala `k` ou `4k` em um total marginal aberto (`5 = 5×1`) permitem reconstrução exata mesmo quando `k >= 2`.
* **Nova regra permanente derivada:**
  - **`R-PRIV-03` (Supressão 2D Iterativa & Guarda de Limite `k/4k`):** Toda matriz 2D executa supressão complementar iterativa em linhas, colunas e marginais, bloqueando totais onde `residual == k` ou `residual == 4k`, com verificação automática via `run_derivation_attack`.

---

## Entrada 21 — `2026-12-22` (`feat/grande-atualizacao-etapa3-perguntas-bc`) · Etapa 3: Catálogo de Respondibilidade B/C & Fronteira SIH/SUS vs SINAN/SIVEP-Gripe

* **Escopo:** `studies/etapa3_questions_bc.py`, `tests/test_etapa3_questions_bc.py`.
* **Nova regra permanente derivada:**
  - **`R-SCI-01` (Fronteira Explícita de Respondibilidade):** Perguntas sobre incidência populacional, letalidade geral, efetividade vacinal, variantes, soroterapia pré-hospitalar ou óbitos fora do hospital são marcadas `not_answerable` no SIH/SUS isolado, declarando os sistemas externos necessários (`SINAN`, `SIM`, `SIVEP-Gripe`, `e-SUS Notifica`, `SI-PNI`).

---

## Entrada 22 — `2026-12-22` (`feat/grande-atualizacao-etapa4-paineis-bc`) · Etapa 4: Payload B/C `2015–2025` Sem Hardcode & Exportação Segura

* **Escopo:** `scripts/sync_bc_2015_2025_payload.py`, `assets/js/bc-series-data.js`, `assets/js/workspace-shell.js`, `index.html`, `tests/test_etapa4_bc_panels.py`.
* **Nova regra permanente derivada:**
  - **`R-UI-02` (Payload Estático Derivado & Exportação Agregada):** Todo payload JS de painel nasce exclusivamente de gerador determinístico sobre JSONs já auditados (`scripts/sync_bc_2015_2025_payload.py`), e botões de exportação pública emitem somente as linhas agregadas já suprimidas exibidas na tela.

---

## Entrada 23 — `2026-12-22` (`feat/grande-atualizacao-etapa5-design-thoth`) · Etapa 5: Design `Thoth`, Paridade de Locale PT↔EN & Movimento Reduzido

* **Escopo:** `assets/css/workspace.css`, `assets/js/workspace-shell.js`, `assets/js/triad-seal.js`, `scripts/sync_bc_2015_2025_payload.py`, `assets/js/bc-series-data.js`, `tests/test_etapa4_bc_panels.py`.
* **Nova regra permanente derivada:**
  - **`R-THOTH-01` (Paridade de Locale & Salvaguarda Científica Transversal):** Todo indicador numérico e célula suprimida respeita o locale ativo (`95% CI` / ponto / `suppr.` em EN; `IC 95%` / vírgula / `supr.` / `/100 mil` em PT), acompanhado da salvaguarda `AIH ≠ paciente` e suporte CSS a `:focus-visible` e `prefers-reduced-motion`.

---

## Entrada 24 — `2026-12-22` (`feat/grande-atualizacao-etapa6-auditoria-final`) · Etapa 6: Reconciliação SQL Independente & Prova Ao Vivo em Navegador

* **Escopo:** Reconciliação DuckDB SQL vs Python/JSON, prova ao vivo em navegador (Capa, Nichos B/C, filtros, PT/EN, busca `Ctrl+K`, Selo `IN DEVELOPMENT`, temas Claro/Escuro, mobile `375×812`), `scripts/verify_release_gates.py`, `pytest`.
* **Nova regra permanente derivada:**
  - **`R-LIVE-01` (Servidor Local em Memória para Prova Estática em Windows/OneDrive):** Em auditorias ao vivo locais sob diretórios sincronizados pelo OneDrive, servir assets estáticos via `ThreadingHTTPServer` pré-carregado em RAM elimina `ERR_CONNECTION_RESET` em arquivos JS maiores (`workspace-shell.js`) e permite verificação determinística sem alterar o repositório.

---

## Entrada 25 — `2026-12-23` (`feat/thoth-wave-green-yellow-expansion`) · Sistema de Ondas `Thoth`, Tema Verde-e-Amarelo & Agregação Pré-Declarada

* **Escopo:** `studies/thoth_wave_engine.py`, `scripts/sync_thoth_wave_payload.py`, `assets/js/thoth-wave-data.js`, `assets/js/thoth-wave-ui.js`, `assets/css/design-system.css`, `assets/css/index-core.css`, `assets/css/workspace.css`, `assets/js/navigation-schema.js`, `assets/js/workspace-shell.js`, `index.html`, `tests/test_thoth_wave_engine.py`.
* **Nova regra permanente derivada:**
  - **`R-WAVE-01` (Agregação Temporal Pré-Declarada & Tema Verde-e-Amarelo Acessível):** Quando a escala mensal gera células `<5`, o sistema declara na tela a agregação `mês → trimestre → ano` sem mudar escala silenciosamente; verde (`#166534`/`#22c55e`) marca estrutura/série principal e amarelo (`#facc15`) marca destaque/ressalva sem texto amarelo sobre fundo claro.
