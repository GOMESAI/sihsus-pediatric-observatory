# Relatório de Expansão Semântica CID-10 (Cap. V) & Auditoria Forense `F01` (`v4.1.0`)

**Escopo Validado:** `2015–2025` (`132/132` competências, `46.134` AIHs aceitas de residentes `0–17` anos em Montes Claros/MG, `MUNIC_RES = 314330`) e Coorte Anual `2024` (`5.281` AIHs).  
**Módulo Executor:** `src/cid10_semantic.py` (`v1.0.0`) com camada de supressão `<5` (`src/privacy_filter.py`).

---

## 1. Inventário Completo dos 11 Blocos Oficiais OMS (`F00–F99`)

Entre as `46.134` AIHs pediátricas validadas (`2015–2025`), **`715` AIHs** têm diagnóstico principal no Capítulo V (`DIAG_PRINC`), com **`0` códigos F inválidos**. Em respeito às normas de privacidade infantil (**LGPD Art. 14 / ECA Digital**), subtotais ou células por faixa com frequência entre `1` e `4` na camada pública recebem supressão `<5`:

| Bloco OMS | Descrição Oficial | Total AIHs (`2015–2025`) | `% Cap. V` | Observação Metodológica / Plausibilidade |
| :--- | :--- | :---: | :---: | :--- |
| **`F00–F09`** | Transtornos mentais orgânicos, inclusive os sintomáticos | **107** | `15,0%` | Inclui `17` casos `F012` (faixa agregada `10–17a`), `<5` `F00/F03` (`11–17a`) e `48` `F068` (`2015–2016`) pareados a SIGTAP odontológico (`0414020413`). |
| **`F10–F19`** | Transtornos devidos ao uso de substância psicoativa | **61** | `8,5%` | Predomínio em adolescentes (`15–17a`); ocorrências em `0–4a` sinalizadas como `INCONSISTENCIA_PROVAVEL` (`SEM_UNDER5_002`). |
| **`F20–F29`** | Esquizofrenia, transtornos esquizotípicos e delirantes | **147** | `20,6%` | Concentrado em `10–17a`; casos em `0–4a` sinalizados (`SEM_UNDER5_002`) e `5–9a` marcados para revisão (`SEM_EARLY_MOOD_SH_005`). |
| **`F30–F39`** | Transtornos do humor [afetivos] | **314** | `43,9%` | Maior bloco da série (liderado por episódios depressivos `F32–F33`). Casos `<5a` sinalizados (`SEM_UNDER5_002`). |
| **`F40–F48`** | Transtornos neuróticos, relacionados com o estresse e somatoformes | **21** | `2,9%` | Compatível em adolescentes; casos em `0–4a` sinalizados para auditoria de codificação. |
| **`F50–F59`** | Síndromes comportamentais associadas a disfunções fisiológicas | `<5` | `—` | Suprimido como `<5` na camada pública para prevenir reidentificação indireta (percentual omitido). |
| **`F60–F69`** | Transtornos da personalidade e do comportamento do adulto | **21** | `2,9%` | Por definição diagnóstica adulta da OMS, registros em `10–17a` recebem classe `ATIPICO` (`SEM_PERS_ADOL_004`) e em `<10a` `INCONSISTENCIA_PROVAVEL`. |
| **`F70–F79`** | Retardo mental *(preservando taxonomia CID-10 histórica DATASUS)* | `<5` | `—` | Suprimido como `<5` na camada pública (percentual omitido); preserva nomenclatura DATASUS com nota contemporânea de deficiência intelectual. |
| **`F80–F89`** | Transtornos do desenvolvimento psicológico | **16** | `2,2%` | Inclui TEA (`F84`); compatível com faixa pediátrica. |
| **`F90–F98`** | Transtornos com início habitual na infância e adolescência | **22** | `3,1%` | Grupo próprio pediátrico (`TDAH`, conduta, emocionais da infância); `100%` `COMPATIVEL`. |
| **`F99`** | Transtorno mental não especificado | `<5` | `—` | Categoria residual de baixa especificidade; suprimida como `<5` na camada pública (percentual omitido). |

---

## 2. Matriz de Plausibilidade Clínico-Etária (`4` Faixas Pediátricas)

As regras (`SEMANTIC_PLAUSIBILITY_RULES v1.0.0`) utilizam as 4 faixas etárias padronizadas (**`0–4`**, **`5–9`**, **`10–14`**, **`15–17`** anos) derivadas de `COD_IDADE` + `IDADE` (sem inferir idade pelo diagnóstico e sem exclusão automática de registros):

| Classe Semântica | Critério / Regras Versionadas | Comportamento do Pipeline |
| :--- | :--- | :--- |
| **`COMPATIVEL`** | `SEM_COMPAT_000` — Nenhuma incompatibilidade etária detectada frente ao bloco CID-10 OMS. | Contagem regular nas métricas principais. |
| **`ATIPICO`** | `SEM_PERS_ADOL_004`, `SEM_EARLY_MOOD_SH_005`, `SEM_F068_ODONTO_006`. | Mantida na série com alerta de revisão humana. |
| **`INCONSISTENCIA_PROVAVEL`** | `SEM_DEM_001` (`F00–F03`), `SEM_UNDER5_002` (`<5a` em blocos incompatíveis), `SEM_PERS_CHILD_003` (`F60–F69 <10a`). | Mantida no Parquet e exposta separadamente em análise de sensibilidade. |

---

## 3. Investigação Forense `F01` (Demência Vascular) e Demais Anomalias

* **Achado em `2024` (`n = 9`) e na série `2015–2025` (`n = 17` entre `2023–2025`):**
  1. **Subcategoria exclusiva:** `100%` (`17/17`) estão codificados como **`F012`** (*Demência vascular subcortical*).
  2. **Faixa etária:** Todos pertencem à faixa etária agregada **`10 a 17 anos`** (`COD_IDADE = 4`, zero erros de conversão de idade; subfaixa estreita omitida por mitigação de quase-identificador).
  3. **Concentração institucional:** `100%` (`17/17`) ocorrem em **grupo de estabelecimento anonimizado** *(contagem exata de CNES e código identificador omitidos da camada pública por mitigação `P1-3`)*, todos com especialidade **`ESPEC = 87`**, caráter de urgência **`CAR_INT = 02`**, **`IDENT = 1`**, **`SEQ_AIH5 = 000`**, **`0` diagnósticos secundários (`DIAGSEC1`)** e **`VAL_TOT = 0,0`** em todas as 17 AIHs.
  4. **Faturamento SIGTAP associado (agregado):** `supr.` AIHs faturaram **`0303170131`** (*Tratamento clínico em saúde mental em situação de risco elevado de suicídio*) e `<5` AIHs faturaram **`0303170140`** (*Contenção de comportamento desorganizado e/ou disruptivo*) *(supressão complementar aplicada para impedir reconstrução `17 − n`)*.
  5. **Conclusão Técnica (`INCONSISTENCIA_PROVAVEL`):** Não há bug de ETL no Python (`0` erros de leitura ou `COD_IDADE`). A evidência aponta para **seleção administrativa recorrente ou inconsistência de codificação CID-10 × procedimento psiquiátrico** na origem hospitalar, justificando sinalização sem remoção silenciosa.

* **Outras anomalias agregadas auditadas:**
  * **`F00 / F03` (`<5` AIHs, `11–17` anos):** Mesmo padrão administrativo associado aos procedimentos psiquiátricos `0303170131` / `0303170140`.
  * **`F068` (`48` AIHs em `2015–2016`):** `100%` concentradas em **`1` estabelecimento** pareado ao procedimento odontológico **`0414020413`** (*Tratamento odontológico para pacientes com necessidades especiais*).
  * **`VAL_TOT = 0` (`474/715` AIHs Cap. V entre `2018–2025`):** Reflete regra administrativa de faturamento SIH/SUS em leitos/AIHs específicas, não falha de leitura.

---

## 4. Coexistência Diagnóstica & Separação da Unidade de Análise (`IDENT`)

* **Coexistência (`DIAG_PRINC` × `DIAGSEC1..9`):** Entre as `715` AIHs com `DIAG_PRINC` no Capítulo V, menos de 5 AIHs (`<5`) apresentaram diagnóstico secundário preenchido (nenhum secundário no Capítulo V entre demais AIHs aceitas). Os códigos de autolesão **`X60–X84` (`28` AIHs em `DIAGSEC1`)** permanecem em camada epidemiológica autônoma (Capítulo XX), jamais somados ao volume de AIHs do Capítulo V nem classificados como tentativa de suicídio confirmada.
* **Unidade de Análise Explícita:** Das `46.134` AIHs validadas (`2015–2025`), `100%` possuem **`IDENT = '1'`** (AIH inicial), **`0`** AIHs de continuação (`IDENT = '5'`), **`0`** `SEQ_AIH5 != '000'`, e `46.134` `N_AIH` distintos. Por ausência de identificador longitudinal público de usuário no `RD*.dbc`, **`unique_patients_identifiable = False`** e **taxas individuais de reinternação permanecem metodologicamente bloqueadas**.
