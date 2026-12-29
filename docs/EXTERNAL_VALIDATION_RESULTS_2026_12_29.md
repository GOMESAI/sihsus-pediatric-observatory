# Validação Externa via Google Forms — Síntese Anonimizada (`2026-12-29`)

**Repositório:** `GOMESAI/sihsus-pediatric-observatory` · **Painel ao vivo:** https://gomesai.github.io/sihsus-pediatric-observatory/  
**Período coberto pelas respostas:** `23/12/2026` → `28/12/2026` (`America/Sao_Paulo`, `BRT`, `UTC-03`)  
**Data da extração somente leitura:** `29/12/2026` (paridade exata verificada: `11` respostas no Google Forms == `11` linhas de dados na planilha `Respostas ao formulário 1`)  
**Status do Selo Global:** **`IN DEVELOPMENT`** (`em desenvolvimento` — travado por `Ma'at`; validação externa **em progresso**, **não concluída**).  
**Documentos relacionados:** [EXTERNAL_VALIDATION_HISTORY_2026_12_23.md](./EXTERNAL_VALIDATION_HISTORY_2026_12_23.md) · [AUTHOR_DEVELOPMENT_DIARY.md](./AUTHOR_DEVELOPMENT_DIARY.md) (*Entrada `93` aprovada pelo autor em `29/12/2026`; selo global permanece `IN DEVELOPMENT`*) · [BUILD_JOURNAL.md](./BUILD_JOURNAL.md).

> **Aviso Científico e de Governança (`R8` / `R9`):** Este documento apresenta uma **amostra de conveniência não representativa** (`N = 11` respostas recebidas via convite orgânico). **NÃO** constitui revisão por pares (*peer review*), validação clínica/estatística concluída, certificação de segurança nem endosso institucional (hospitais, instituições de ensino, secretarias de saúde ou demais organizações). No painel, `AIH ≠ paciente único`, o recorte `0–17 anos` abrange crianças e adolescentes e nenhuma leitura implica incidência, prevalência, risco individual ou causalidade.

> **Aviso de Privacidade & LGPD (Minimização):** A planilha bruta de respostas permanece **privada e exclusiva do autor** fora do Git. Este arquivo **omite integralmente** endereços de e-mail, telefones, datas que possam representar nascimento, comentários com identificadores e quaisquer vínculos entre respondentes específicos e suas notas, conflitos de interesse (`COI`) ou divergências. Respostas de quem autorizou *apenas instituição/perfil* (`2/11`) ou *somente uso anonimizado/agregado* (`1/11`) entram **exclusivamente** nas contagens agregadas abaixo.

---

## 1. Paridade & Auditoria Estrutural do Google Forms (`29/12/2026`)

- **Formulário:** `Validação — Observatório Pediátrico SIH/SUS` (status: `Publicado`, **`11` respostas**).
- **Planilha vinculada:** `Validação — Observatório Pediátrico SIH/SUS (respostas)` — aba `Respostas ao formulário 1` (**`11` linhas de dados**, **`132` colunas** `1(A)–132(EB)`).
  - *Nota técnica:* as colunas `124(DT)–132(EB)` são colunas residuais vazias herdadas de edições anteriores do formulário (todas em branco nas `11` linhas).
- **Estrutura ao vivo verificada (`29/12/2026`):** **`5` seções** · **`73` cartões de pergunta** (**`66` principais** + **`7` follow-ups opcionais** *"Se quiser acrescentar..."*) · **`75` cartões totais** (incl. `2` blocos de título/descrição) · **`74` entradas de resposta** (considerando o campo automático `E-mail*` acima da Seção `1`).
  - Seção `1` (`Identificação, contexto e consentimento`): `1` bloco de título + `16` perguntas principais (`+ E-mail*` automático separado = `17` entradas).
  - Seção `2A` (`Trilha saúde, clínica, gestão e academia`): `8` principais (`10` cartões com `2` follow-ups opcionais) — **expansão de `24/12/2026` ativa**.
  - Seção `2B` (`Trilha técnica e engenharia`): `10` cartões principais — **expansão de `24/12/2026` ativa**.
  - Seção `2C` (`Trilha ciência de dados em saúde`): `11` principais (`16` cartões com `5` follow-ups opcionais) — **expansão de `24/12/2026` ativa**.
  - Seção `3` (`Avaliação comum: nichos, metodologia, privacidade, utilidade e recomendação`): `1` bloco de título (`Nichos A, B e C`) + `21` perguntas principais.
  - Perfil `Estudante` desdobrado ao vivo (`saúde`, `tecnologia`, `outra área` + campo opcional de curso).
- **Higiene e atualizações concluídas no Google Forms ao vivo (`29/12/2026`, pós-recarregamento — `11 Respostas` e `73` cartões preservados):**
  1. **Item #8 (`Seção 3 — 5ª página do Forms · Maior severidade dos erros encontrados`):** deduplicado de `6` para **`5` opções** (`Nenhum erro / não aplicável`, `Baixa`, `Média`, `Alta`, `Crítica`).
  2. **Versão (`Seção 1 — Versão validada`):** texto de exemplo atualizado de **`v5.7.0`** para **`v5.7.1`** (`0` ocorrências restantes de `5.7.0` em todo o formulário).
  3. **Seção 3 (5ª página do Forms), Q20 (`Aceite de contato / nova avaliação`):** reformulada para possibilidade condicional sem compromisso obrigatório — *"Caso surja a necessidade de esclarecimentos ou de uma nova avaliação futura, você aceitaria ser contatado(a)?"* (opções: `Sim` · `Talvez (depende da disponibilidade)` · `Não`). A última pergunta específica da trilha `2B` (`Q10`: *"O painel abriu bem no celular e em internet lenta?"*) foi mantida intacta.
  4. **Colunas legadas da planilha (`124(DT)–132(EB)`):** mantidas intocadas propositalmente para não quebrar a sincronia Forms ↔ Sheets. *(Nota menor para revisão futura, não alterada: `2B Q8/Q9` ainda exibem texto auxiliar `"Copie, preencha..."` apesar de serem múltipla escolha e `U+2009` thin spaces.)*

---

## 2. Perfil Agregado da Amostra (`N = 11` · `23/12/2026` → `28/12/2026`)

| Dimensão | Distribuição (`n` / `%`) | Observação |
| :--- | :--- | :--- |
| **Data de envio** | `23/12`: `6` (`54,5%`) · `26/12`: `1` (`9,1%`) · `27/12`: `1` (`9,1%`) · `28/12`: `3` (`27,3%`) | `6` antes e `5` após expansão `24/12/2026` |
| **Trilha** | **`2A`** (Saúde/clínica/gestão/academia): **`9`** (`81,8%`) · **`2B`** (Técnica/engenharia): **`2`** (`18,2%`) · **`2C`** (Ciência de dados em saúde): **`0`** (`0,0%`) | **Lacuna crítica:** nenhuma resposta em `2C` |
| **Dispositivo** | `Celular`: `7` (`63,6%`) · `Ambos`: `3` (`27,3%`) · `Computador`: `1` (`9,1%`) | Forte predominância de avaliação mobile |
| **Versão informada** | `v5.7.0`: `4` (`36,4%`, incl. `1` com URL parcial) · `v5.7.1`: `3` (`27,3%`) · `URL sem versão`: `2` (`18,2%`) · `Ambíguo/outro` (`"V7.0"`, `"review"`): `2` (`18,2%`) | Mistura de versões entre respondentes |
| **Conflito de interesses (`COI`)** | `Não`: `8` (`72,7%`) · `Sim`: `3` (`27,3%` — `1` vínculo pessoal declarado; `2` deixaram descrição em branco) | Esclarecer `2` descrições vazias no acompanhamento |
| **Autorização de citação** | `Nome + instituição`: `8` (`72,7%`) · `Apenas instituição/perfil`: `2` (`18,2%`) · `Anonimizado/agregado apenas`: `1` (`9,1%`) | `3/11` sem autorização de nome |
| **Recomendação final** | `Aprovo sem ressalvas`: `7` (`63,6%`) · `Aprovo com ajustes não bloqueantes`: `3` (`27,3%`) · `Aprovo somente após ajustes e nova validação dos itens críticos`: `1` (`9,1%`) | Não equivale à validação formal nem libera o selo |
| **Relato de erros / severidade máx.** | `Encontrou erros`: `Não = 9` (`81,8%`), `Sim = 2` (`18,2%`) · `Severidade máx.`: `Sem erros/n.a. = 5`, `Nenhum erro = 4`, `Baixa = 2`, `Média/Alta/Crítica = 0` | `1` resposta `Sim` contradisse com texto `"Não encontrei erros"` |
| **Prioridade de nicho** | `Nicho A`: `5` (`45,5%`) · `Sem opinião / não avaliei`: `5` (`45,5%`) · `Nicho C`: `1` (`9,1%`) · `Nicho B`: `0` (`0,0%`) | Não define prioridade oficial sem análise técnica |
| **Aceite para recontato** | `Sim`: `9` (`81,8%`) · `Não`: `2` (`18,2%`) | Permite esclarecer sinais abertos |

---

## 3. Síntese Quantitativa Agregada (Bruta + Sensibilidade a Anomalias)

> **Regra de integridade:** nenhuma nota bruta foi removida ou alterada. Onde há indício claro de inversão de escala / erro de digitação, exibem-se **ambos** os valores: **bruto (`todos`)** e **sensibilidade (excluindo `1` resposta anômala)**.

### 3.1 Avaliação Geral dos Nichos (`1–5`)

| Nicho | `n` (bruto) | Média bruta | Mediana | Faixa | `n` (sensib. excl. `1` inversão provável\*) | Média (sensib.) | Faixa (sensib.) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Nicho A** (Saúde Mental — MOC) | `10` | `4,30` | `5,00` | `1–5` | `9` | `4,67` | `4–5` |
| **Nicho B** (Escorpionismo — MG) | `9` | `4,22` | `5,00` | `1–5` | `8` | `4,62`† | `4–5` |
| **Nicho C** (COVID-19 — MG) | `9` | `4,22` | `5,00` | `1–5` | `8` | `4,62`† | `4–5` |

<sub>\*Uma resposta atribuiu `1 — muito insatisfatório` a A, B e C enquanto marcou `5/5` em todos os itens de `2A`, metodologia e privacidade, `10/8/10/10` nas notas globais, texto positivo e `"Aprovo sem ressalvas"`. †Arredondamento bancário *round-half-to-even* do Python (`37/8 = 4,625 → 4,62`).</sub>

### 3.2 Metodologia e Transparência (`1–5`, `n = 11`) e Privacidade/Ética/Governança (`1–5`, `n = 11`)

- **Metodologia e transparência (`6` itens):** média global por respondente **`4,26`** (mediana `4,67`, faixa `3–5`). Médias por item: finalidade/público-alvo **`4,09`** · fontes SIH/SUS e período **`4,36`** · definições/numeradores/denominadores **`4,36`** · limitações/vieses/incertezas **`4,18`** · atualidade/rastreabilidade da versão **`4,18`** · coerência texto/gráfico/tabela/download **`4,36`**.
- **Privacidade, ética e governança (`5` itens):** média global por respondente **`4,35`** (mediana `4,60`, faixa `2–5`). Médias por item: minimização de dados **`4,27`** · proteção contra reidentificação `<5` **`4,36`** · transparência de fonte/finalidade **`4,36`** · avisos contra estigmatização **`4,36`** · confiança na governança **`4,36`**.
  - **Sinal de atenção (não omitir):** **`1` resposta na trilha `2B`** pontuou **`2/5`** nos `5` itens de privacidade/ética/governança (ver Seção `4`).

### 3.3 Avaliações por Trilha (`1–5`) e Itens Pós-`24/12/2026`

- **Trilha `2A` (`n = 9`, `7` itens):** relevância **`4,44`** · clareza **`4,33`** · faixas/recortes **`4,33`** · utilidade gestão/pesquisa **`4,22`** · confiança interpretativa **`4,44`** · facilidade **`4,33`** · alertas/limitações **`4,56`**.
  - **Itens adicionados em `24/12/2026` (`n = 3` respostas `2A` recebidas depois da revisão):** residência × ocorrência clara = **`3/3` (`Sim`)** · `AIH ≠ paciente` claro = **`3/3` (`Sim`)**.
- **Trilha `2B` (`n = 2`, `8` itens):** média **`4,00`** em todos os `8` itens (faixa `3–5`; perfil agregado omitido no nível individual por `n = 2`).
  - **Itens adicionados em `24/12/2026` (`n = 2`):** código no GitHub organizado = **`2/2` (`Sim`)** · caminho dos dados fonte→gráfico = **`1/2` (`Sim`), `1/2` (`Parcialmente`)** · testes/Actions CI passaram = **`2/2` (`Sim, passaram`)** · **derivabilidade de célula suprimida `<5` = `1/2` (`Sim` — *sem exemplo/descrição!*), `1/2` (`Não`)** · celular e internet lenta = **`2/2` (`Sim`)**.
- **Trilha `2C` (`n = 0`):** sem respostas até `29/12/2026`.

### 3.4 Notas Globais (`0–10`, `n = 11`)

| Indicador | Média bruta | Mediana | Faixa | Sensibilidade |
| :--- | :---: | :---: | :---: | :--- |
| **Utilidade geral** | `8,27` | `9,00` | `0–10` | Excl. `1` zero anômalo (`n = 10`)\*\*: média **`9,10`**, mediana `9,50`, faixa `7–10` |
| **Facilidade geral de uso** | `8,09` | `8,00` | `5–10` | Sem exclusão |
| **Confiança geral** | `9,45` | `10,00` | `8–10` | Sem exclusão |
| **Probabilidade de recomendar** | `9,18` | `10,00` | `7–10` | Sem exclusão |

<sub>\*\*Uma resposta atribuiu `0/10` em Utilidade junto com `5/5` em `2A`, nichos, metodologia e privacidade, `Confiança = 10`, `Recomendar = 10` e `"Aprovo sem ressalvas"`.</sub>

---

## 4. Achados Críticos, Qualitativos e Status de Correção (Anonimizados)

### 4.1 Bugs técnicos reportados em `v5.7.1` → **CORRIGIDOS em `main` (`b8d238e` / `99b8163`) e reconferidos ao vivo (`29/12/2026`)**
> **Agradecimento técnico autorizado (`≠ revisão por pares / ≠ endosso institucional`):** As duas observações abaixo, recebidas em `28/12/2026` (`v5.7.1`, formulário de validação), foram feitas por **`Alexandre da Silva Macedo`** (**`Stringhini Varejo Inteligente`**), que autorizou expressamente `"Autorizo citar meu nome e instituição"` no formulário (`15(O)`). *Nenhuma nota, e-mail, `COI` ou resposta individual adicional é vinculada aqui; o relato completo e o caminho técnico estão na **Entrada `92`** de [AUTHOR_DEVELOPMENT_DIARY.md](./AUTHOR_DEVELOPMENT_DIARY.md).*

1. **Download/impressão em modo escuro imprimindo branco** (*"Só funciona o filtro branco"*): corrigido com `color-scheme: dark` (`assets/css/design-system.css?v=5.7.1`) e preservação de `#060b17` / `#0e1729` (`print-color-adjust: exact`) em `@media print` (`index-core.css` / `workspace.css`), mais separação explícita em `#wsToolsMenu` (`Imprimir / Exportar PDF (tema atual)`, `Exportar Agregados Públicos JSON`, `Exportar Backup Local JSON`). Confirmado no iPhone 15 Pro Max e PC pelo autor e ao vivo (`29/12/2026`).
2. **Filtro de pesquisa `CID-10 / competência` em Análise Epidemiológica / proteção ativa LGPD**: extraído para `assets/js/epi-safe-search.js?v=5.7.1` com atualização in-place (foco preservado, `0px` overflow em `390×844`) apenas em agregados públicos mascarados (`<5`/`supr.`). Reconferido ao vivo (`29/12/2026`): `2024` (`13` resultados mascarados), `F32` (`8` resultados, zero `1–4`), `X60` (isolado no Cap. XX, fora do Cap. V), `T63` (redirecionamento para Nicho B) e `↺ Limpar`.

### 4.2 Itens ABERTOS que exigem acompanhamento (`Ma'at` — não minimizados)
1. **Sinal `<5` / Privacidade `2/5` na trilha `2B` (`1` resposta, sem descrição):** marcou `"Sim"` para derivabilidade de célula suprimida `<5` e **`2/5`** nos `5` itens de privacidade, mas escreveu `"Não achei problemas técnicos"` / `"Nenhum erro"` / `"Aprovo com ajustes não bloqueantes"` e não citou nenhuma célula. **Encaminhamento:** não descartar — esclarecer em acompanhamento privado se houve célula específica identificada ou dificuldade de compreensão do enunciado técnico.
2. **Lacuna crítica na trilha `2C` (Ciência de dados em saúde): `0/11` respostas.** Priorizar prospecção de epidemiologistas, bioestatísticos e cientistas de dados em saúde antes de qualquer discussão sobre mudança do selo.
3. **Linguagem técnica e siglas:** sugestão recorrente de menos quebras de página, perguntas mais claras e tooltips/explicações rápidas para siglas técnicas no artigo/modo Técnico.
4. **Risco interpretativo observado nos textos livres:** menções isoladas a *"causalidade"* e *"identificar pessoas"* reforçam a necessidade permanente de destacar **`AIH ≠ paciente único`**, caráter descritivo e ausência de causalidade/identificação individual.
5. **Sugestão de novo nicho (vacinação infantil / eventos adversos / usuários SUS):** registrar como demanda futura de pesquisa, com ressalva obrigatória de que o **SIH/SUS** captura apenas internações hospitalares — cobertura vacinal ambulatorial pertence ao **PNI/SIPNI** (fora do escopo atual).
6. **Higiene do Google Forms:** **concluída em `29/12/2026`** (Item #8 deduplicado em `5` opções, exemplo `v5.7.0 → v5.7.1`, `Seção 3 — 5ª página do Forms, Q20` reformulada para formato condicional; `11 Respostas` e `73` cartões preservados; `9` colunas vazias legadas `124(DT)–132(EB)` mantidas intocadas por segurança da sincronia). Único polimento opcional restante: texto `"Copie, preencha..."` e `U+2009` thin spaces em `2B Q8/Q9`.

### 4.3 Registro de Anomalias de Qualidade de Dados da Coleta (Anonimizado)
- `1` resposta informou data incompatível com a coleta (`ano` compatível com data de nascimento) → **omitida integralmente** por minimização LGPD.
- `1` resposta informou versão `"V7.0"` e data `22/12/2026` (anterior à submissão em `23/12/2026`).
- `1` resposta informou `"review"` como versão validada; `2` informaram apenas a URL sem número de versão.
- `2` respostas apresentaram divergência entre cargo livre digitado e perfil selecionado na lista fechada.
- `1` resposta marcou `Encontrou erros = Sim` com texto `"Não encontrei erros ou falhas"` e severidade `"Sem erros/não aplicável"`.
- `1` resposta marcou `Encontrou erros = Não` junto com `Maior severidade = Baixa`.
- `2` respostas marcaram `COI = Sim` com campo descritivo vazio.
- `1` inversão provável `1/1/1` nos nichos A/B/C e `1` provável `0/10` em Utilidade (ambas preservadas nas médias brutas acima).
- `1` resposta continha reticências (`...`) literais ao final de `4` respostas abertas (verificado de forma idêntica na planilha e no resumo do Forms).

---

## 5. Status de Autorização de Citação (Anonimização mantida por decisão do autor em `29/12/2026`)

> **Decisão confirmada pelo autor (`R12` + `Ma'at MAAT-EV-01`):** A síntese da validação externa permanece **`100%` anonimizada** neste documento (zero e-mails, zero notas/COI vinculados a nomes e sem lista nominal dos `8/11`). A única menção nominal expressamente autorizada pelo autor consta na **Seção `4.1`** e na **Entrada `92`** do diário (crédito técnico pontual pelas duas correções de `v5.7.1`, sem vínculo com notas, `COI` ou respostas de terceiros). O teste automatizado `tests/test_diary_consolidation_and_sync.py:118-136` reforça esse bloqueio com digests SHA-256 com salt.

| Modalidade selecionada no Forms (`15(O)`) | Quantidade (`n/11`) | Tratamento público atual |
| :--- | :---: | :--- |
| `"Autorizo citar meu nome e instituição"` | `8` | Mantidos em anonimato na síntese geral (`R12`); exceção técnica pontual na Seção `4.1` / `Entrada 92` |
| `"Autorizo citar apenas instituição e/ou perfil, sem meu nome"` | `2` | Apenas contagens agregadas |
| `"Não autorizo citação identificável; usar apenas de forma anonimizada/agregada"` | `1` | Apenas contagens agregadas |
