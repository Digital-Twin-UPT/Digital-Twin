---
name: registar-devlog
description: Regista o progresso de um ticket do projeto Digital Twin em docs/devlog.md, a partir dos commits, testes e do issue. Usar ao terminar ou avançar um ticket, quando o utilizador diz "regista no devlog", "atualiza o devlog", "documenta o progresso" ou invoca /registar-devlog <ID>.
---

# Registar progresso no devlog

Argumento: ID do ticket (ex.: `F2-03`). Se faltar, deduz pelo nome da branch ou pergunta. Notas livres são opcionais.

## 1. Ler
- Issue: `gh issue list --state all --limit 500 --json number,title` e escolhe o issue cujo título começa por `[<ID>]` → `gh issue view <nº> --json title,body`. Sem `gh`: procura o ID em `docs/planeamento/planeamento.md`.
- `docs/devlog.md`: formato e data da última entrada (cabeçalhos `## AAAA-MM-DD — …`).
- Commits: `git log --since=<data da última entrada> --stat` na branch atual (e `git log origin/main..HEAD` se for branch de ticket).
- Diff dos ficheiros mais relevantes, quando ajudar a descrever o que foi feito.

## 2. Testar
- Corre `ruff check .`, `ruff format --check .` e `pytest -q`. Regista os números reais.
- Testes manuais/lab: pergunta ao utilizador o que foi executado e o resultado (não inventes).

## 3. Escrever a entrada
```markdown
## AAAA-MM-DD — <ID> <título curto>

### O que foi feito
- …

### Decisões / descobertas técnicas
- … (omitir se não houver)

### Como foi testado
- `pytest -q` (<n> passed) · `ruff check .` ok
- <testes manuais/lab confirmados>

### Próximo passo
- …

Ticket: #<nº> · Commits: `<hash>`, `<hash>`
```
- PT-PT, frases objetivas, no estilo das entradas existentes.
- Relaciona o que foi feito com os critérios de aceitação do ticket (diz quais ficaram cumpridos).
- Se for o fecho de um epic/fase, acrescenta "(Marco)" ao título.

## 4. Confirmar e gravar
- Mostra a entrada e pede confirmação/correções.
- Acrescenta no **fim** de `docs/devlog.md`, separada por `---`.
- Opcional (pergunta): comentar no issue com um resumo (`gh issue comment`) e marcar a checkbox do devlog no corpo do issue.
- Sugere commitar com a skill `commit` (`docs(<ID>): regista progresso no devlog`).

## Regras
- Nunca inventes resultados, comandos ou testes. Sem evidência → pergunta.
