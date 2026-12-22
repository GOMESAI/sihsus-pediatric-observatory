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
   - Validar os **7** portões + suíte completa:
     ```powershell
     python scripts/verify_release_gates.py
     pytest -q -p no:cacheprovider
     ```
   - Registrar a atualização em `docs/AUTHOR_DEVELOPMENT_DIARY.md` e `CHANGELOG.md` antes de abrir PR.

### Evidência Executada (`2026-12-21` — Parte 4 / `B8`)
- `python -m pip check` → **`No broken requirements found`** (`rc=0`).
- Paridade exata `requirements.lock` ↔ ambiente Python `3.12`: **`10/10` pacotes alinhados** (`pandas==3.1.2`, `pyyaml==6.0.5`, `pytest==9.2.0`, `pyarrow==26.0.1`, `pyreaddbc==2.0.4`, `dbfread==2.0.7`, `streamlit==1.68.0`, `requests==2.34.2`, `duckdb==1.5.6`, `pandera==0.37.1`).
- Verificação automatizada no CI e localmente via Controle `1` de `scripts/verify_release_gates.py` (rejeita ausência de pin `==` em `requirements.lock` ou uso de `requirements.txt` sem lock em `ci.yml`).

## 3. Cobertura de CI (`.github/workflows/ci.yml`)
- Gatilhos atualizados para **`main`, `feat/**`, `fix/**`** (em `push`) e **`main`** (em `pull_request`), com `permissions: contents: read` (princípio do menor privilégio) e instalação travada via **`pip install --no-cache-dir -r requirements.lock`** + `pip check` + cache `cache-dependency-path: requirements.lock`.
- **Portões obrigatórios (`scripts/verify_release_gates.py` — `7/7` controles reais):** (1) versão SSOT e paridade `requirements.lock`/`ci.yml`, (2) higiene da UI, (3) células `<5` e anti-derivação no repositório inteiro, (4) privacidade infantil `LGPD/ECA` no repositório inteiro, (5) `security_guard`, (6) links locais Markdown e (7) integridade SHA-256 do manifesto.
