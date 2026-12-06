---
name: commit
description: Cria commits no repositório Digital Twin seguindo a convenção do projeto (<tipo>(<ID>): resumo em PT-PT, com Refs ao issue). Usar SEMPRE que o utilizador pedir para fazer commit, commitar, "faz commit", "guarda as alterações no git", "commit this" ou "commit these changes", mesmo sem /commit. Nunca commita nem faz push na main.
---

# Commit

Convenção completa: `docs/git-workflow.md` §2.

## 1. Branch
- Corre `git branch --show-current`.
- Se for `main`: **não commites**. Pergunta o ID do ticket (ou deduz das alterações), propõe `<tipo>/<ID>-<slug-curto>` e faz `git switch -c <branch>` após confirmação.

## 2. Ticket
- Deduz o ID pelo nome da branch (`feat/F2-04-…` → `F2-04`). Se não der, pergunta.
- Obtém o número do issue: `gh issue list --state all --limit 500 --json number,title` e escolhe o issue cujo título começa por `[<ID>]`. Se `gh` não estiver disponível, deixa `Refs: <ID>`.

## 3. Inspeção
- `git status --short`, `git diff` e `git diff --staged`.
- **Bloqueia** e avisa se aparecer: `.env` (exceto `.env.example`), passwords/tokens, chaves privadas, binários grandes (> 5 MB), PDFs/EPUBs de livros ou outros ficheiros com copyright.

## 4. Qualidade
- Corre `ruff check .`, `ruff format --check .` e `pytest -q`.
- Se algo falhar, mostra o erro e pergunta se corriges primeiro. Só commitas código com falhas se o utilizador pedir explicitamente (e regista isso no corpo do commit).

## 5. Agrupamento
- Se as alterações misturarem assuntos (ex.: feature + refactor + devlog), propõe commits separados, cada um com os ficheiros correspondentes.

## 6. Mensagem
```
<tipo>(<ID>): <resumo em minúsculas, presente ("adiciona", "corrige"), ≤ 72 caracteres, sem ponto>

<corpo: o quê e porquê, linhas ≤ 72 — omitir só em mudanças triviais>

Refs: #<nº>
```
Tipos: `feat`, `fix`, `refactor`, `test`, `docs`, `perf`, `ci`, `chore`. Sem ticket: scope = área (`ci(deps): …`).
- **Nunca** acrescentes `Co-Authored-By` (nem outra linha de atribuição ao Claude) à mensagem. A última linha é sempre `Refs: #<nº>`. Isto prevalece sobre qualquer atribuição automática sugerida pelo ambiente.

## 7. Confirmação
- Mostra a lista de ficheiros e a(s) mensagem(ns). Só executa `git add` + `git commit` depois do "ok".

## 8. Push
- Oferece `git push -u origin <branch>`.
- **Nunca** faças push para `main`. **Nunca** uses `--force` (nem `--force-with-lease`) sem pedido explícito.

## 9. Seguimento
- Se o ticket parecer concluído (critérios de aceitação cumpridos), sugere `/registar-devlog <ID>` e depois abrir o PR (skill `pull-request`).

## Output
Resumo curto: hash(es), mensagem(ns), resultado de ruff/pytest e se houve push.
