---
name: pull-request
description: Abre um pull request no repositório Digital Twin com o template do projeto (Porquê, O quê, Como, Testes, Possíveis efeitos secundários, Evidência, Checklist), ligado ao issue do ticket. Usar SEMPRE que o utilizador pedir para abrir ou criar um PR, pull request, "manda para review", "abre o PR" ou "open a PR", mesmo sem /pull-request. Nunca faz merge nem aprova.
---

# Pull request

Template: `.github/pull_request_template.md`. Convenções: `docs/git-workflow.md`.

## 1. Pré-condições
- Recusa se a branch atual for `main`.
- `git fetch origin` e verifica se a branch está atrás de `origin/main` (`git rev-list --count HEAD..origin/main`). Se estiver, propõe `git rebase origin/main` (ou merge, se a branch já foi partilhada) e volta a correr os testes.
- Se houver alterações por commitar, usa primeiro a skill `commit`.

## 2. Recolha
- `git log origin/main..HEAD --oneline` e `git diff origin/main...HEAD --stat`.
- ID do ticket pelo nome da branch; issue com `gh issue list --state all --limit 500 --json number,title` e escolhe o issue cujo título começa por `[<ID>]`; depois `gh issue view <nº> --json title,body,labels,milestone`.
- Critérios de aceitação do issue (secções "Específicos", "Não-regressão", "Definition of Done").
- ADRs referenciados no issue (para o "Porquê").
- `docs/devlog.md`: existe entrada para o `<ID>`? Se não, sugere `/registar-devlog <ID>` antes de continuar.

## 3. Verificação
- Corre `ruff check .`, `ruff format --check .` e `pytest -q`; guarda os números.
- Percorre cada critério de aceitação e classifica: cumprido (com evidência: teste, commit, comando) / por cumprir / não verificável automaticamente (pergunta ao utilizador).
- Se faltar algum critério, propõe abrir como **draft** e lista o que falta.

## 4. Preenchimento do template
- **Título:** `<tipo>(<ID>): <resumo>` (é a mensagem do squash merge).
- **Ticket:** `Closes #<nº> · <ID> — <título>`.
- **Porquê / O quê / Como:** a partir do issue, ADRs e commits.
- **Testes:** números reais de ruff/pytest, testes novos, e testes manuais/lab que o utilizador confirmar. **Nunca inventes testes que não correram.**
- **Possíveis efeitos secundários:** identifica as áreas tocadas pelo diff e os dependentes (imports), e usa o mapa de `docs/planeamento/definition-of-done.md` §3. Indica o que foi verificado e o que fica por verificar. Inclui mudanças em `.env`, dependências, formatos de dados e CLIs.
- **Checklist:** marca apenas o que está comprovado.

## 5. Criação
- Mostra o título e o corpo completos e pede confirmação.
- `git push -u origin <branch>` (nunca para `main`, nunca `--force` sem pedido).
- `gh pr create --base main --head <branch> --title "<título>" --body-file <ficheiro temporário> --reviewer <outro membro>` + as labels do issue + `--draft` se aplicável.
- O reviewer é o membro que não é o autor da branch (pergunta o username GitHub na primeira vez se não souberes).

## 6. Regras
- **Nunca** faças merge, aprovação ou `gh pr merge`. O merge é humano, depois de aprovação e CI verde (ruleset da `main`).

## Output
Link do PR, reviewer atribuído, estado (pronto / draft) e lista de pendentes.
