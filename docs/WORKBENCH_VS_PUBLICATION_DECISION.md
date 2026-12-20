# Decisão de Produto: Bancada Interna vs. Publicação Estática (`Parte 3`)

**Data:** `2026-12-20` · **Escopo:** `docs/checklists`, `docs/deliverables`, campos editáveis e itens `localStorage` no painel público [index.html](../index.html).

## Contexto
Durante a auditoria ao vivo da **Parte 3**, a rota `#docs/checklists` apresentou **`77` checkboxes interativos** persistidos exclusivamente em `localStorage` do navegador do visitante. Em publicações científicas e governamentais, controles editáveis sem rotulagem podem parecer formulários oficiais que alteram a base de dados publicada.

## Alternativas Avaliadas
1. **Remover totalmente do site público** — perderia a transparência do roteiro de engenharia e a utilidade prática para estudantes/avaliadores que testam o fluxo.
2. **Misturar na narrativa executiva principal** — inaceitável, pois compromete a credibilidade de produto final perante gestores e revisores.
3. **Separar e rotular explicitamente como Bancada Interna (`localStorage`) — DECISÃO ADOTADA:**
   - **Publicação Estática (Somente Leitura):** `Capa`, `Resumo para Governo (<60s)`, `Para Famílias e Público`, `Nichos A/B/C`, `Coorte 2024`, `Análise Epidemiológica`, `CID-10 Semântico`, `SQL/BI` e páginas técnicas dedicadas.
   - **Bancada Interna (Local Browser Only):** `Checklists` e `Entregáveis` permanecem isolados em `04. Documentação do Projeto`, com aviso explícito de que marcações ficam apenas no navegador do usuário (`localStorage`), sem alterar dados oficiais, manifestos ou o repositório GitHub.
   - **Limitações Declaradas:** `ICSAP/CSAP`, projeções intercensitárias anuais, lote completo `132` meses de `B/C` e validação externa (`SINAN`/`SIVEP-Gripe`/`SIM`) permanecem explícitos como pendentes (escopo da **Parte 5**), nunca apresentados como concluídos.

## Benefício
Equilibra transparência metodológica para recrutadores/estudantes com separação clara de produto final para gestores públicos e famílias.
