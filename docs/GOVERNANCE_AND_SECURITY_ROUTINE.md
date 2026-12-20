# Governança Executável, CodeQL & Rotina de Dependências (`Parte 4`)

**Escopo:** Padroniza segurança, revisão de dependências críticas, CI e rastreabilidade SHA-256 de `GOMESAI/sihsus-pediatric-observatory`.

---

## 1. Status Real do CodeQL (Por que não há `.github/workflows/codeql.yml`)
- No diretório `.github/workflows/` existe apenas [ci.yml](../.github/workflows/ci.yml) (`pytest` + `scripts/verify_release_gates.py`).
- O arquivo separado `.github/workflows/codeql.yml` foi **removido intencionalmente na `v5.4.1`** (registrado em [CHANGELOG.md](../CHANGELOG.md)) para **eliminar duplicidade** com o **GitHub Default CodeQL Setup**, mantendo análise estática nativa gerenciada diretamente nas configurações do repositório (*Settings → Code security and analysis → Code scanning / CodeQL*).
- **Como conferir:** Na aba **Security → Code scanning** do repositório GitHub, confirmar que o status de análise `python` / `javascript-typescript` permanece ativo e verde.

## 2. Política Dependabot & Como Não Deixar Dependência Crítica Atrasar
Em [.github/dependabot.yml](../.github/dependabot.yml), PRs agendados de rotina usam `open-pull-requests-limit: 0` porque `PROJECT_INTEGRITY_MANIFEST.json` valida o hash SHA-256 de `requirements.txt` e `.github/workflows/*.yml` — PRs automáticos do bot **não conseguem** regenerar o manifesto e sempre quebram o portão de integridade do CI.

Para **não deixar dependências críticas atrasarem**, adotamos uma **rotina mensal executável**:

1. **Verificação mensal (dia 1 de cada mês ou após alerta GitHub):**
   - Abrir **Security → Dependabot alerts** no GitHub (alertas de CVE permanecem **ativos**).
   - Executar localmente:
     ```powershell
     python -m pip list --outdated
     python -m acquisition.cli security-audit
     ```
2. **Fluxo controlado de atualização (CVEs críticos em até 48h):**
   - Criar branch `fix/deps-<pacote>-<versao>`.
   - Atualizar `requirements.txt` **e** `requirements.lock` juntos (mantendo `duckdb>=1.4.4,<2.0.0` até validação de migração).
   - Regenerar o manifesto SHA-256: `python -m acquisition.cli build-manifest`.
   - Validar os 6 portões + suíte completa:
     ```powershell
     python scripts/verify_release_gates.py
     pytest -q -p no:cacheprovider
     ```
   - Registrar a atualização em `docs/AUTHOR_DEVELOPMENT_DIARY.md` e `CHANGELOG.md` antes de abrir PR.

## 3. Cobertura de CI (`.github/workflows/ci.yml`)
- Gatilhos atualizados na Parte 4 para **`main`, `feat/**`, `fix/**`** (em `push`) e **`main`** (em `pull_request`), com `permissions: contents: read` (princípio do menor privilégio).
- **Portões obrigatórios (`scripts/verify_release_gates.py`):** versão SSOT, higiene da UI e `<5`, privacidade infantil (`LGPD/ECA`), `security_guard`, links locais Markdown e integridade SHA-256 do manifesto.
