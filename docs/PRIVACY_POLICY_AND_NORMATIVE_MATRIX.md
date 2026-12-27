# Política de Privacidade Infantojuvenil, Matriz Normativa & Supressão `<5` (`v4.1.0`)

**Escopo:** Proteção integral de dados de saúde de crianças e adolescentes (`0–17` anos) nas camadas pública e local do projeto **Observatório Pediátrico de Internações SIH/SUS (0–17 anos, 2015–2025)** *(anteriormente `Health Data Science & Engineering — SIH/SUS`)*.  
**Módulo Central:** `src/privacy_filter.py` (`v1.0.0`, `SMALL_CELL_THRESHOLD = 5`).

---

## 1. Matriz Normativa Aplicada

| Diploma / Referência Legal | Artigo / Regra-Chave | Aplicação Concreta no Projeto |
| :--- | :--- | :--- |
| **LGPD (`Lei 13.709/2018`)** | **Arts. 7º, 11, 12 e 14** | Dados de saúde são dados pessoais sensíveis (Art. 5º II); tratamento envolvendo crianças e adolescentes exige observância estrita do **melhor interesse** (Art. 14). |
| **Enunciado CD/ANPD nº 1/2023** | **22/05/2023** | Reafirma que hipóteses dos Arts. 7º e 11 podem fundamentar o tratamento envolvendo menores, sempre condicionadas ao melhor interesse no caso concreto e sem exposição pública indevida. |
| **ECA (`Lei 8.069/1990`)** | **Proteção integral & sigilo infantojuvenil** | Proíbe exposição capaz de identificar ou estigmatizar criança ou adolescente em situação de vulnerabilidade ou atenção psicossocial. |
| **ECA Digital (`Lei 15.211/2025`)** | **17/09/2025 · Privacy by Design** | Impõe proteção por padrão em ambientes digitais públicos e veda exposição ou perfilamento de menores em plataformas abertas. |
| **Lei 15.352/2026** | **25/02/2026 · Agência ANPD** | Converte a ANPD em agência reguladora autônoma com competência expressa de fiscalização para proteção de menores em ambientes digitais. |
| **DATASUS / SIH-SUS `RD*.dbc`** | **Microdados públicos sem nome/CPF civil** | Embora `N_AIH` não traga nome civil na base `RD`, a combinação de município único (`314330`), mês exato, nascimento, estabelecimento, procedimento e CID raro gera **risco real de reidentificação indireta** (`Art. 12 §2º LGPD`). |

---

## 2. Arquitetura em Dois Ambientes Estritos

1. **Ambiente Interno Restrito (Local Autorizado — `data/validated/`, `data/warehouse/`, `logs/`):**
   * Mantém registros completos no ambiente local (ignorados pelo `.gitignore`) apenas para verificação determinística, reconciliação SQLite (`sihsus_analytics.db`), auditoria clínica (`audit-plausibility`) e geração dos CSVs locais.
   * **Nunca** é versionado no Git público ou embarcado em `index.html`.
2. **Ambiente Público Agregado (`index.html`, `docs/*.md`, GitHub Pages):**
   * Passa obrigatoriamente por `apply_public_privacy_filter()` em `acquisition/services/dashboard_sync.py`.
   * **Remoção total de registros por linha:** Zera `research_explorer_records`, `flagged_records` e `detail_rows` (`Y10–Y34`, `T36–T50`, `X60–X84`, `secondary_chapter_v`).
   * **Remoção de quase-identificadores:** Bloqueia `N_AIH`, `NASC`, `nascYm`, `CEP`, `CPF_AUT`, `CNES`, `cnes`, `PROC_REA` e `procRea` de qualquer payload ou relatório Markdown público.
   * **Supressão primária, complementar e por viabilidade de intervalo (`lt5_includes_zero = true`):** Sempre que houver qualquer célula suprimida em um recorte, contagens inteiras **`0 <= n < 5` (zero incluído)** são mascaradas como **`<5`** (`[0..4]`) e os valores numéricos originais são substituídos por `None`; células complementares são mascaradas como **`supr.` / `suppr.`**. O solver garante o **intervalo viável completo `[0, 4]`** (`lo = 0` e `hi ≥ 4`) sob os modelos de atacante **`M1`** (`supr. ≥ 0`) e **`M2`** (`supr. ≥ 5`) em tabelas 1D/2D, séries ano×mês×trimestre e percentuais/taxas derivados, proibindo limites percentuais aproximados (como `>96%`) que estreitem o complemento. O valor `0` isolado só aparece em limites estruturais pré-pandêmicos (`Study C 2015–2019`), contagens técnicas de QA ou recortes sem nenhum vizinho suprimido. Ver [HISTORICAL_EXPOSURE_SCOPE.md](./HISTORICAL_EXPOSURE_SCOPE.md).

---

## 3. Verificação Automatizada (`audit_public_artifact_privacy`)

A função `audit_public_artifact_privacy(text)` e a suíte `tests/test_privacy_filter.py` falham o build caso encontrem em `index.html` ou nos relatórios públicos `docs/*.md`:
* Padrão `nascYm` (`YYYY-MM`) (`PRIV_QUASI_NASC_YM`)
* Código `CNES` de estabelecimento vinculado a payload de registro (`PRIV_QUASI_CNES`)
* Registros individuais `EX-###` no explorador (`PRIV_ROW_EXPLORER`)
* Padrão `N_AIH` de 13 dígitos (`PRIV_DIRECT_NAIH`)
* Tabelas Markdown individuais de estabelecimento/cobrança (`PRIV_MD_CNES_ROW`)
