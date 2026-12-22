# Registro de Aprendizado dos Agentes Gêmeos — Juiz Executor & Juiz Auditor

> **Propósito:** Memória técnica versionada, consultável e livre de dados sensíveis, segredos, PINs ou células `1–4` deriváveis. Cada entrada liga erro/acerto → causa raiz → decisão → alternativa rejeitada → evidência → teste que captura o erro → nova regra futura. Nunca reescrevemos o passado para esconder erro: correções referenciam entradas anteriores.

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
