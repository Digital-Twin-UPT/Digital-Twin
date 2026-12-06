---
name: definir-criterios
description: Gera os critérios de aceitação específicos de um ticket do projeto Digital Twin (CA específicos + não-regressão do escopo + Definition of Done do tipo + fora de âmbito). Usar no refinement de segunda-feira, antes de mover um ticket para To Do, ou quando o utilizador diz "define os critérios", "acceptance criteria", "refina o ticket X" ou invoca /definir-criterios <ID>.
---

# Definir critérios de aceitação

Argumento: ID do ticket (ex.: `F2-04`). Se faltar, pergunta. Notas do refinement são opcionais.

## 1. Ler
- Issue: `gh issue list --state all --limit 500 --json number,title` e escolhe o issue cujo título começa por `[<ID>]` → `gh issue view <nº> --json number,title,body,labels,milestone`. Sem `gh`: procura o ID em `docs/planeamento/planeamento.md`.
- `docs/planeamento/definition-of-done.md`: secção 1 (base comum), secção 2 do tipo, secção 3 (mapa de não-regressão), secção 4 (formato).
- `docs/planeamento/planeamento.md`: epic do ticket, estimativa, dependências e tickets vizinhos do mesmo epic.
- ADRs de que o ticket depende (`docs/decisions/`).

## 2. Tipo → secção da DoD
| Ticket | Secção |
|---|---|
| label `type:spike` | 2.2 Spike |
| ID `*-R1` (revisão de ADRs) | 2.3 Revisão |
| validação E2E, lab, benchmark | 2.4 Validação |
| label `type:task` (restantes) | 2.1 Task de código |
| `type:docs` + `relatorio` | 2.6 Relatório |
| `type:docs` | 2.5 Documentação |
| `type:bug` | 2.7 Bug |
| `type:epic` | 2.8 Epic |

## 3. Escopo
- Identifica os ficheiros/módulos que o ticket vai tocar (pela descrição, ADR e código atual).
- Encontra os dependentes: `grep -rn "from src.<módulo>\|import src.<módulo>" src scripts tests`.
- Mapeia ficheiros + dependentes para as linhas do mapa de não-regressão (§3).

## 4. Escrever
Formato de `definition-of-done.md` §4:
- **Específicos:** 3–7 critérios, cada um verificável por um comando ou comportamento observável (usa "Dado / Quando / Então" quando ajuda). Parte dos CA iniciais do issue, torna-os concretos e acrescenta o que falta. Não repitas itens da DoD.
- **Não-regressão (escopo: …):** todas as verificações das áreas do escopo.
- **Definition of Done — <tipo>:** base comum + secção do tipo (inclui sempre a linha do devlog com a recomendação `/registar-devlog <ID>`; em epics e tickets de relatório inclui `/escrever-relatorio <EPIC>`).
- **Fora de âmbito:** o que fica para tickets vizinhos (cita os IDs).

## 5. Verificar
- Se os CA indicarem mais trabalho do que a estimativa, ou houver mais de 7 CA específicos, sugere dividir o ticket ou reestimar (indica um valor).
- Se dependências não estiverem fechadas (ex.: ADR ainda "Proposto"), avisa que o ticket não deve entrar em To Do.
- **Regra de segurança:** CA com escrita (sync, provisionamento, simulação) apontam para um projeto GNS3 de teste ou para a réplica, nunca para a rede física.
- Quando o âmbito for ambíguo, pergunta. Não assumas.

## 6. Aplicar
- Mostra a secção "Critérios de aceitação" completa e o escopo detetado.
- Após confirmação: substitui a secção de critérios no corpo do issue (`gh issue edit <nº> --body-file …`, mantendo as outras secções) e adiciona a label `refinado` (`gh issue edit <nº> --add-label refinado`). Se a estimativa mudou, atualiza a linha de metadados do issue e o campo "Estimativa (h)" no Project.

## Output
Issue atualizado + resumo: escopo, nº de CA, alerta de estimativa/dependências (se houver).
