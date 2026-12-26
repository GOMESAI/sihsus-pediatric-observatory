# Protocolo Permanente de Sincronização Contínua do Diário (`v4.1.0+`)

**Regra Operacional do Agente:** [`.agent/rules/diary-sync-protocol.md`](../.agent/rules/diary-sync-protocol.md)  
**Diário Vivo Consolidado:** [`docs/AUTHOR_DEVELOPMENT_DIARY.md`](./AUTHOR_DEVELOPMENT_DIARY.md) · **Síntese Executiva:** [`docs/BUILD_JOURNAL.md`](./BUILD_JOURNAL.md)

---

## 1. Regra Obrigatória no Fluxo do Projeto

A partir da consolidação `v4.1.0`, **nenhuma atualização técnica, metodológica, de privacidade, interface ou documentação relevante é considerada concluída** sem avaliação histórica e sincronização do Diário de Desenvolvimento **depois da implementação e validação determinística** (nunca antes).

### Os 13 Gatilhos Obrigatórios de Sincronização
1. Criar ou modificar módulos (`src/`, `acquisition/`, `sql/`, `bi/`, `assets/`, `index.html`).
2. Alterar arquitetura ou fluxo do pipeline/Harness.
3. Corrigir bugs funcionais, matemáticos, de privacidade ou responsividade.
4. Implementar novas funcionalidades analíticas ou interativas.
5. Modificar painéis públicos, rotas do Workspace ou sandboxes demonstrativos.
6. Alterar critérios de validação, plausibilidade clínica ou reconciliação.
7. Conduzir novas investigações científicas ou epidemiológicas nos microdados SIH/SUS.
8. Alterar schemas SQLite, views Power BI ou formatos de exportação.
9. Implementar ou endurecer controles de privacidade infantojuvenil (`LGPD` / `ECA Digital` / `<5`) ou segurança.
10. Executar baterias relevantes de testes (`pytest`) ou inspeções visuais em navegador (`Edge CDP`).
11. Adotar ou revisar decisões metodológicas *(preservando decisões anteriores como memória histórica)*.
12. Identificar novas limitações dos dados, anomalias de codificação ou riscos operacionais.
13. Reorganizar documentação técnica ou manifestos criptográficos SHA-256.

---

## 2. Procedimento Verificado em 10 Etapas (Pós-Validação)

1. Identificar exatamente o que mudou no código/dados.
2. Verificar os arquivos, módulos, bancos e commits envolvidos *(sem caminhos locais com nome de usuário)*.
3. Registrar a motivação e o contexto real da mudança.
4. Documentar o que foi implementado na prática.
5. Vincular testes, comandos e evidências observadas.
6. Registrar o resultado efetivamente verificado *(proibido marcar item planejado ou parcial como concluído)*.
7. Atualizar `docs/AUTHOR_DEVELOPMENT_DIARY.md` em primeira pessoa com etiquetas explícitas de proveniência (`[Registro original do autor]`, `[Registro técnico verificado]`, `[Reconstrução retrospectiva]`, `[Limitação documental]`).
8. Auditar privacidade pública (`audit_public_artifact_privacy == []`, zero `CNES`/`NASC`/`N_AIH`/`CEP`/caminhos locais).
9. Confirmar coerência com `README.md`, `index.html` (`#docs/build-journal`), `PROJECT_METADATA.json`, `manifests/auditable_files_inventory.json` e `PROJECT_INTEGRITY_MANIFEST.json`.
10. **Regenerar automaticamente os PDFs cronológicos bilíngues (`PT-BR` e `EN Companion`)** executando `python -m acquisition.cli export-diary-pdf --lang both` (gate fail-closed de segurança/privacidade/anti-oráculo) antes de `build-manifest`.

### Regra Permanente `R-DIARY-01` (Bloqueio de Fechamento & Juízes Gêmeos)

A partir de `2026-12-21` (**Entrada `42`** de `docs/AUTHOR_DEVELOPMENT_DIARY.md`):
- **Toda alteração verificada** (código, pipeline, UI, testes, CI, privacidade, segurança, governança, merges ou marcos de release) **exige** registro rigoroso em **primeira pessoa (`eu`)** em `docs/AUTHOR_DEVELOPMENT_DIARY.md`, preservando as etiquetas de proveniência, os 13 gatilhos, o procedimento de 10 etapas, zero PII/`1–4`/caminhos locais e a proibição de reescrever o passado para esconder erro.
- **Critério bloqueante:** **`Ma'at (Auditor)`** (*Juiz Auditor*, `.agent/rules/twin-judges-protocol.md`) **bloqueia** o fechamento de qualquer parte, versão ou ciclo sem a entrada correspondente em 1ª pessoa (sob custódia editorial de **`Thoth — Assinatura/Expansão/Evidência Pública`**) e a sincronização de `diaryEntryCount` em `assets/js/project-profile.js` e testes.
