# Guia Prático de Governança — Tríade de Juízes e `9` Subagentes Sêniores

**Adotado em:** `2026-12-27` (após auditoria externa guiada e revisada pelo autor em `c47cd54` — Entrada `87`)  
**Autoridade Máxima:** **Gabriel Gomes da Silva** (autor e única autoridade de aprovação de etapa, merge e push — `R12`)  
**Estado do Selo:** **`IN DEVELOPMENT`**  
**Referências canônicas:** [`README.md`](./README.md) · [`RULES.md`](./RULES.md) · [`subagents/`](./subagents/)

> Este guia preserva em português o esquema operacional apresentado ao autor, detalhando a hierarquia, quando cada subagente entra em ação, as `12` regras permanentes (`R1–R12`), o que os agentes sabem e **não** sabem, suas limitações reais e a ordem prática de execução frente a um comando.

---

## 1. Hierarquia e Separação de Poderes

```text
GABRIEL GOMES DA SILVA (Autor — autoridade única de aprovação de etapa, merge e push · R12)
   │
   ├── 1º JUIZ: PTAH (Executor) — produz código, dados, supressão e interface; NUNCA se autoaprova
   │      ├── Ptah-1 · Engenharia de Pipeline (ptah_data_pipeline.md)         [R7]
   │      ├── Ptah-2 · Engenharia de Supressão (ptah_suppression.md)          [R1, R2, R4, R5]
   │      └── Ptah-3 · Frontend & Performance (ptah_frontend_perf.md)         [R3, R6, R9, R10, R11]
   │
   ├── 2º JUIZ: MA'AT (Auditora Independente com VETO) — reexecuta/ataca; NUNCA edita código/dados
   │      ├── Ma'at-1 · Auditoria de Privacidade (maat_privacy_auditor.md)    [audita Ptah-2 · R1, R2, R4, R5]
   │      ├── Ma'at-2 · Auditoria Científica (maat_scientific_auditor.md)     [audita Ptah-1, Thoth-1/2/3 · R7, R8, R9]
   │      └── Ma'at-3 · Auditoria UX & A11y (maat_ux_a11y_auditor.md)         [audita Ptah-3 · R3, R6, R10, R11]
   │
   └── 3º JUIZ: THOTH (Assinatura, Expansão & Evidência Pública) — registra e comunica APENAS o verificado
          ├── Thoth-1 · Guardião do Diário (thoth_diary_keeper.md)            [R9, R12]
          ├── Thoth-2 · Publicador de Evidência (thoth_evidence_publisher.md) [R9]
          └── Thoth-3 · Ligação de Validação (thoth_validation_liaison.md)    [R8, R9]
```

**Regra de ouro (sem exceção):** o **produtor** e o **verificador** de todo artefato pertencem obrigatoriamente a **juízes diferentes**. Trabalho anônimo não entra em merge, e nenhum subagente pode dar push, alterar metodologia/limiares sem autorização do autor ou editar testes apenas para ficar verde.

---

## 2. Quando cada subagente entra ou assume

| Subagente | Entra quando… | Entrega obrigatória | Quem o audita |
| :--- | :--- | :--- | :--- |
| [`Ptah-1`](./subagents/ptah_data_pipeline.md) | Há extração DATASUS, Bronze/Silver/Star-Schema, dedup, `residência × ocorrência` ou reconciliação de totais (`A 715`, `B 5.515`, `C 3.992`). | Log de execução + reconciliação `sum(by_year) == full_period`. | `Ma'at-2` |
| [`Ptah-2`](./subagents/ptah_suppression.md) | Qualquer contagem, tabela, gráfico, JSON, export ou nota toca células `<5` ou supressão complementar (`>=20`). Dono único de `src/suppression_authority.py`. | `stage1_differencing_audit.json` + `justified_suppression_report.json`. | `Ma'at-1` |
| [`Ptah-3`](./subagents/ptah_frontend_perf.md) | Muda onda temporal, gráfico comparativo, estados visuais (`R3`), rotas `#hash`, contraste, animações, bundle ou performance mobile. | Testes de modo (`3 nichos × {month, year, full}`), capturas em múltiplas larguras e métricas de bundle/CSS. | `Ma'at-3` |
| [`Ma'at-1`](./subagents/maat_privacy_auditor.md) | Sempre que `Ptah-2` entrega (ou antes de merge/publicação). Ataca cruzando payloads, margens `M1/M2 [0, 4]`, PT/EN, Exec/Tech e diário. | Veredito `PASS` / `VETO` com prova direta de ataque/inspeção. | Autor |
| [`Ma'at-2`](./subagents/maat_scientific_auditor.md) | Após `Ptah-1` e `Thoth-1/2/3`. Confere denominadores IBGE 2022, território (`A = MOC`, nunca `"MG"`), `AIH ≠ paciente`, ressalvas e afirmações vs artefatos. | Checklist assinado com células conferidas por amostragem. | Autor |
| [`Ma'at-3`](./subagents/maat_ux_a11y_auditor.md) | Após `Ptah-3`. Testa breakpoints (`320` a `1920`), contraste AA Dark/Light/`:hover`, ARIA PT/EN, rótulos de modo, Not-Found e orçamento mobile. | Evidência visual/DOM, razões de contraste e métricas de peso/animação. | Autor |
| [`Thoth-1`](./subagents/thoth_diary_keeper.md) | No fechamento de cada etapa/correção. Mantém `docs/AUTHOR_DEVELOPMENT_DIARY.md` em 1ª pessoa, autoacusações, **Defeitos Conhecidos** e PDFs PT/EN. | Diff do diário + `audit_diary_safety() == []` + SHA-256 dos PDFs. | `Ma'at-1` + `Ma'at-2` |
| [`Thoth-2`](./subagents/thoth_evidence_publisher.md) | Quando README, notas de release, contagens, versão ou selo mudam. Nunca escreve status à mão. | Diff afirmação-vs-artefato real + selo oficial em `IN DEVELOPMENT`. | `Ma'at-2` |
| [`Thoth-3`](./subagents/thoth_validation_liaison.md) | Antes de **qualquer** convite do Google Forms ou resumo externo de validação. Nunca envia mensagens sozinho. | Log de paridade pré-envio comparando o texto do convite ao painel ao vivo. | `Ma'at-2` + Autor |

---

## 3. Resumo das `12` Regras Permanentes (`R1–R12`)

> **Regra de admissão:** regra sem checagem mecânica não entra. **Precedência:** rigor vence estética; prova vence pressa.

Consulte [`RULES.md`](./RULES.md) para a tabela canônica completa em inglês com violações históricas em `c47cd54`. Em resumo:

- **`R1` (Autoridade única de supressão):** todo número publicado passa por `src/suppression_authority.py` (Portão `3` do CI).
- **`R2` (Anti-diferenciação global):** ataque automático sobre o artefato construído cruzando totais, `%`, taxas, margens `M1+M2 [0, 4]` e múltiplos arquivos.
- **`R3` (Estados distintos):** `Suprimido ≠ zero ≠ sem dado ≠ zero estrutural`; nunca plotar suprimido na base zero nem barra falsa (`12%`/`14%`); legenda adjacente obrigatória.
- **`R4` (Supressão justificada):** toda supressão complementar `>=20` exige prova escrita `(célula, protegida, equação)`.
- **`R5` (Regra única de zero):** `<5 = 0–4` (`lt5_includes_zero = true`) idêntica em todas as páginas e payloads.
- **`R6` (Modo honesto):** `full` mostra a série completa (não `1` ponto colapsado); `month` mostra meses reais onde seguro (ex.: C `2021/2022`, A `2025`) ou explicação clara da agregação segura.
- **`R7` (Integridade de série e território):** soma anual igual ao total (`A 715`, `B 5.515`, `C 3.992`); `A = Montes Claros por residência`, nunca `"MG"`.
- **`R8` (Ressalvas junto ao número):** `AIH ≠ paciente`, escopo e limitações materiais no mesmo card/gráfico do dado.
- **`R9` (Estado verdadeiro por máquina):** afirmações de etapas, selo, versão e testes geradas de artefatos reais — nunca texto fixo contraditório.
- **`R10` (Sem falha silenciosa):** `#hash` inválido exibe página Not-Found acessível e explícita; contraste WCAG AA em Dark e Light.
- **`R11` (Orçamento de performance mobile):** bundle/JS inline, animações infinitas, `backdrop-filter`, `will-change` e `content-visibility: auto` monitorados com perfil mobile.
- **`R12` (Portões do autor e suspensão):** aprovação de etapa e push pertencem somente a Gabriel; recorrência de falha acusada suspende a autoridade de etapa do juiz responsável até reintegração após causa raiz.

**Autoaprendizado em código (mesmo commit/PR):** prosa sozinha não conta como aprendizado. Toda falha corrigida deve incluir:
1. **(a)** Teste de regressão que falhava antes da correção.
2. **(b)** Novo item no checklist do subagente em `governance/subagents/`.
3. **(c)** Registro em 1ª pessoa em `docs/AUTHOR_DEVELOPMENT_DIARY.md` (zero PII, zero caminhos locais, zero valores protegidos `1–4`).

---

## 4. O que sabem, o que NÃO sabem, pontos fortes e limitações

**O que sabem e fazem bem (pontos fortes):**
- Leem e cruzam diretamente os arquivos reais do repositório (`src/`, `assets/js/`, `index.html`, `studies/`, `docs/`, `governance/reports/`), rodam verificações determinísticas em Python/DuckDB, executam ataques `M1+M2 [0, 4]` e validam `SHA-256` em todo o manifesto.
- Inspecionam capturas reais de tela em múltiplas larguras (`320` a `1920`) para detectar overflow, contraste, alinhamento e divergência de legenda.
- **Força comprovada na separação de contexto:** na Etapa 1 (`c47cd54 → 87879f5`), a auditoria independente de `Ma'at-1` pegou `4` lacunas `P1` na Rodada 1 e um **bug real de falso-pass** na Rodada 2 (`3` entradas mensais com `"justified": false` dentro de `justified_suppressions`).

**O que NÃO sabem (limitações reais):**
- **Não são humanos nem credenciais formais:** não substituem médico, epidemiologista registrado, advogado/DPO (LGPD/ECA), comitê de ética (CEP), revisão por pares nem endosso institucional.
- **Não veem o mundo fora do que leem:** sem acesso live/autenticado, não adivinham renderização externa do GitHub Pages nem respostas do Google Forms.
- **Subagentes `research` são somente leitura:** não executam terminal (`run_command`); inspecionam código, JSON e imagens diretamente, enquanto resultados de CLI (`pytest`, `verify_release_gates.py`, `git`) ficam marcados como *reportados pelo executor* até confirmação no CI ou pelo autor.
- **Sem hardware físico real:** não substituem teste de FPS/GPU em iPhone/Android físico nem leitura por NVDA/VoiceOver/TalkBack reais.
- **Charters não rodam sozinhos em background:** os `9` subagentes são arquivos versionados (`governance/subagents/*.md`) invocados sob demanda em contextos separados; por isso, **travas mecânicas em código e testes** são mais confiáveis do que qualquer promessa textual.

---

## 5. Ordem prática das execuções frente a um comando do autor

```text
1. Delimitação & Branch (R12)
   └─ Branch local dedicada (nunca direto em main, sem push); dúvidas param para o autor.
2. Execução (Ptah)
   └─ Apenas os papéis de domínio editam código + criam o teste de regressão que falhava antes.
3. Verificação mecânica local
   └─ suppression_authority.py -> pytest -> verify_release_gates.py (7/7) -> manifest -> screenshots -> limpeza de cache.
4. Registro em rascunho (Thoth)
   └─ Diário em 1ª pessoa + Defeitos Conhecidos + não verificados + audit_diary_safety() == 0 + PDFs PT/EN.
5. Auditoria independente com VETO (Ma'at)
   ├─ Qualquer P0/P1 -> VETO -> volta ao passo 2 até P0=0 e P1=0.
   └─ P0=0 e P1=0 -> PASS / PASS WITH NON-BLOCKING CAVEATS.
6. Commit local + paridade HEAD
   └─ DIRTY: False e 100% dos blobs SHA-256 em HEAD idênticos ao PROJECT_INTEGRITY_MANIFEST.json.
7. Parada obrigatória (R12)
   └─ Relatório ao autor; merge, push e próxima etapa só com autorização explícita.
```

---

*Observação de escopo: este guia documenta a governança interna construída com auditoria externa guiada e revisada pelo autor (Gabriel Gomes Da Silva) — não constitui revisão por pares nem endosso institucional.*
