# Fundações Científicas e Tecnológicas da Tríade de Juízes (`Ptah · Ma'at · Thoth`)

> **Propósito:** Referencial versionado e rastreável das **publicações científicas revisadas por pares**, **padrões institucionais** e **repositórios open-source de especialistas sêniores** integrados à **Tríade Permanente de Juízes** (**`Ptah (Executor)`**, **`Ma'at (Auditor)`** e **`Thoth (Assinatura/Expansão/Evidência Pública)`**). Nome egípcio é identidade simbólica; **sempre** acompanhado da função técnica.
> **Inspirações de prática (não endosso):** *system/model/data cards*, *evals/red teaming*, *C2PA/proveniência*, *lineage/audit trail*, *artifact badging com critério* e *human-in-the-loop*.
> **Escopo de dependências:** Nenhuma nova biblioteca pesada foi adicionada ao `requirements.lock` (`duckdb` e `pandera` já estão fixados no projeto) e o GitHub Pages permanece 100% estático (`connect-src 'none'`, zero CDN externo).

---

## 1. Publicações Científicas & Padrões Institucionais Incorporados

| Domínio | Publicação / Padrão | Aplicação Direta na Tríade | Regras Vinculadas |
| :--- | :--- | :--- | :--- |
| **Relato Científico (Bases Administrativas)** | **The RECORD Statement** — Benchimol et al. (*PLOS Medicine*, 2015), extensão de 13 itens do STROBE | Documentar códigos de seleção, algoritmos de filtragem, versão de tabelas e limites em estudos com SIH/SUS (`Juiz 3` produz; `Juiz 2` audita). | `R-DATA-02` |
| **Transparência de Datasets** | **Datasheets for Datasets** — Gebru et al. (*Communications of the ACM*, 2021) | Padronizar motivação, composição, coleta, pré-processamento, usos recomendados e limites éticos para cada novo nicho/dataset (`Juiz 1` + `Juiz 3`). | `R-DATA-02` |
| **Qualidade de Dados em Saúde** | **Harmonized Data Quality Assessment Framework** — Kahn et al. (*eGEMs*, 2016) | Estruturar testes e relatórios em **Conformance**, **Completeness** e **Plausibility** para toda extração micro/macro (`Juiz 1` + `Juiz 3`; `Juiz 2` audita). | `R-DATA-01` |
| **Gestão Científica Aberta** | **FAIR Guiding Principles** — Wilkinson et al. (*Nature Scientific Data*, 2016) | Garantir ativos *Findable, Accessible, Interoperable, Reusable* com metadados claros e licenciamento Apache-2.0 (`Juiz 3`). | `R-DATA-02`, `R-FUNC-03` |
| **Privacidade & SDC Tabular** | **CDC/NCHS** (Lawrence H. Cox) & **Eurostat Handbook on SDC** *(manuais metodológicos)* | Base matemática de supressão primária (`<5`) e secundária/complementar (`suppr.`/`supr.`) contra ataques de diferenciação em registros administrativos de cobertura quase censitária (`Juiz 2` audita + `Juiz 3` aplica). | `R-PRIV-01..10`, `R-DATA-03` |
| **Design de Saúde Pública** | **WHO Data Design Language** (`data.who.int`, OMS / Moritz Stefaner) | Hierarquia modular por público, design responsivo, clareza multilíngue (`PT-BR`/`EN`) e comunicação equitativa de saúde pública (`Juiz 3`). | `R-VIZ-02`, `R-VIZ-03` |
| **Acessibilidade em Gráficos** | **Chartability** — Elavsky, Bennett & Moritz (*IEEE VIS* / *Computer Graphics Forum*) | Heurísticas testáveis para gráficos acessíveis: navegação por teclado, alternativa tabular/textual, zoom `400%` e foco visível (`Juiz 3` projeta; `Juiz 2` audita). | `R-VIZ-01`, `R-ENG-02..03` |
| **Cores Seguras (Daltonismo)** | **Points of View: Color blindness** — Bang Wong (*Nature Methods*, 2011 — paleta **Okabe-Ito**) | Nunca depender apenas de cor para codificar significado; adotar paletas distinguíveis para daltonismo e alto contraste (`Juiz 3` + `Juiz 2`). | `R-VIZ-01` |
| **Rigor Visual Científico** | **Fundamentals of Data Visualization** — Claus O. Wilke (O'Reilly) | Evitar *chart junk*, manter escalas honestas, denominadores explícitos e representar incerteza (IC 95%) com clareza (`Juiz 3`). | `R-VIZ-02` |
| **Governança de Agentes de IA em Saúde** | **NIST AI RMF 1.0** (*Govern, Map, Measure, Manage*) · ***NEJM AI*** · ***Nature Medicine*** | Identidade e escopo mínimo por agente, supervisão humana, prevenção de *shadow AI*, trilhas auditáveis por ação e fronteira explícita contra aconselhamento clínico (`Juiz 1`, `Juiz 2` e `Juiz 3`). | `R-TRIAD-01`, `R-DIARY-01` |

---

## 2. Repositórios & Tecnologias de Especialistas Sêniores (Referências Técnicas)

| Repositório / Instituição | Especialidade | Como Orienta o Observatório (Sem Inchar o Lockfile) |
| :--- | :--- | :--- |
| **[AlertaDengue/PySUS](https://github.com/AlertaDengue/PySUS)** (Fiocruz / InfoDengue) | Extração e estruturação de bases DATASUS (`SIH`, `SIM`, `SINAN`, `CNES`) | Referência para lidar com `latin-1`, drift anual de layout `.dbc` e cache em Parquet. |
| **Fiocruz / CIDACS** (*Centro de Integração de Dados e Conhecimentos para Saúde*) | Governança LGPD e arquitetura de dados administrativos em saúde no Brasil | Modelo de separação rígida entre ingestão segura local (microdados) e camada pública desidentificada/agregada. |
| **[OHDSI/DataQualityDashboard](https://github.com/OHDSI/DataQualityDashboard)** | Auditoria automatizada de dados observacionais (*OMOP CDM*) | Inspiração para organizar checagens de *Conformance / Completeness / Plausibility* com saída JSON auditável. |
| **[unionai-oss/pandera](https://github.com/unionai-oss/pandera)** + **[duckdb/duckdb](https://github.com/duckdb/duckdb)** *(já no projeto)* | Contratos declarativos de schema (`lazy=True`) e SQL analítico vetorizado sobre Parquet | Base já disponível em `requirements.lock` para evoluir validações do Harness e reconciliação `SQL == Python`. |
| **[sdcTools/sdcTable](https://github.com/sdcTools/sdcTable)** | Supressão primária e secundária de células sensíveis em tabelas hierárquicas | Referência metodológica para validar o verificador linear de viabilidade de intervalos em `src/privacy_filter.py`. |
| **[vega/vega-lite](https://github.com/vega/vega-lite)** | Gramática declarativa de visualizações interativas | Inspiração arquitetural para desacoplar especificações de escalas/eixos/legendas dos agregados numéricos públicos. |

---

## 3. Mapa de Evolução por Juiz (`Ptah · Ma'at · Thoth`)

- **`Ptah (Executor)` — 1º Juiz:** incorpora contratos `Pandera` + taxonomia **Kahn**, **Datasheets for Datasets** e controles operacionais **NIST AI RMF 1.0** nas entregas de código, dados, testes e CI. Autoavaliação teto `2/3`.
- **`Ma'at (Auditor)` — 2º Juiz (estritamente independente):** audita **tanto `Ptah` quanto `Thoth`** com poder de veto/bloqueio, passada cega, autoridade de reabertura, rubrica `D1–D12` e 3 lentes adicionais: **(a) Chartability + Okabe-Ito**, **(b) Kahn + RECORD** e **(c) CDC/Eurostat SDC hierárquico**. Nenhum selo `VERIFIED EVIDENCE`, card ou afirmação pública sem evidência passa por `Ma'at`.
- **`Thoth (Assinatura/Expansão/Evidência Pública)` — 3º Juiz:** definido em [`.agent/rules/triad-harness-designer-judge.md`](../.agent/rules/triad-harness-designer-judge.md), focado em diário em 1ª pessoa, selo circular translúcido (`TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT • VERIFIED EVIDENCE` / `PTAH • MA'AT • THOTH`), manifesto de proveniência por gráfico, system/data cards, prova em 60s, micro/macro dados públicos determinísticos e visualização científica iluminada e acessível.

---

## 4. Limite Honesto Atual
- Este documento registra **fundações metodológicas, regras de governança e referências abertas verificadas**. Ele **não** acopla LLM externa ao site publicado, **não** altera microdados existentes e **não** adiciona novas dependências ao `requirements.lock`. Qualquer implementação técnica futura (ex.: novos contratos `Pandera`, novas bases `SIM`/`SINAN` ou novo componente visual) exige validação independente do `Juiz Auditor`, `7/7` release gates, `pytest` e registro em 1ª pessoa no diário (`R-DIARY-01`).
