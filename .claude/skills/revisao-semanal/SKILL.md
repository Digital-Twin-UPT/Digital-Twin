---
name: revisao-semanal
description: Fecha a semana (sprint) do projeto Digital Twin na retro de domingo — resume o que foi feito, mede eficiência e avanço face ao planeamento, e atualiza docs/planeamento/sprints.md e planeamento.md para a semana seguinte. Usar quando o utilizador diz "retro", "revisão semanal", "fecha a semana", "como correu a semana" ou invoca /revisao-semanal.
---

# Revisão semanal (retro de domingo)

Argumento opcional: sprint a fechar (`S03`). Sem argumento, deduz pela data: S1 = 07/12/2026 a 13/12/2026, sprints de segunda a domingo (S<n> começa em 07/12/2026 + 7·(n−1) dias).

## 1. Ler
- `docs/planeamento/sprints.md`: sugestão da semana ("Semana atual") e histórico.
- `docs/planeamento/planeamento.md`: estimativas, dependências, milestones e datas.
- `git log origin/main --since=<segunda> --until=<domingo 23:59> --format="%h %an %s"` (e branches abertas: `git branch -r`).
- Entradas de `docs/devlog.md` com datas da semana.
- GitHub (se `gh` disponível): issues fechadas na semana (`gh issue list --state closed --search "closed:<segunda>..<domingo>" --json number,title,labels`), PRs merged e abertos, bugs novos (`label:type:bug created:<segunda>..<domingo>`), e estado dos itens do Project (`gh project item-list 2 --owner ArthurSimoesFerreira --format json --limit 300`).

## 2. Perguntar
- Horas reais trabalhadas por cada pessoa (opcional, mas recomendado).
- Contexto: bloqueios, ausências, exames, lab indisponível.

## 3. Calcular
Usa `template-semana.md` para as fórmulas:
- Planeado (h), Concluído (h) = soma das estimativas dos tickets fechados (incluindo puxados de semanas seguintes), % de conclusão.
- Precisão das estimativas = horas reais / horas estimadas dos tickets fechados (se houver horas reais).
- Desvio acumulado = concluído acumulado − planeado acumulado da baseline.
- Velocidade = média do concluído nas últimas 3 semanas (ou as que houver).
- Previsão de cada milestone aberta = horas restantes / velocidade.
- Saúde: horas reais > 35 h ou > 30 h duas semanas seguidas → alerta de sobrecarga.

## 4. Replanear
Regras:
- Tickets não concluídos **transitam** primeiro para a semana seguinte (`[~]`).
- **Adiantados:** puxa o próximo ticket do plano com dependências fechadas (spikes e revisões de ADR primeiro).
- **Atrasados:** se a carga passar de 30 h, empurra `could` e depois `should` para semanas de folga (S8, S18, S23–S25).
- Bugs abertos entram na sugestão da semana seguinte (estimativa a definir no refinement).
- Carga sugerida ≤ 30 h (≤ 17,5 h em semanas de feriados).
- **Nunca** mudes as datas de entrega (30/01/2027, relatório v1 a 11/04/2027, 01/06/2027). Se uma previsão falhar por mais de 1 semana, propõe cortes concretos (ex.: Juniper F3-10/F3-11, F4-06, F5-06, F7-07) para decisão humana.

## 5. Escrever (após confirmação)
1. `docs/planeamento/semanas/S<NN>.md` a partir de `template-semana.md`.
2. `docs/planeamento/sprints.md`:
   - marca a semana fechada (`[x]` feito, `[~]` transitou) e acrescenta uma linha ao "Histórico de semanas";
   - "Semana atual" passa a ser a seguinte, com a nova sugestão;
   - ajusta as semanas futuras afetadas.
3. `docs/planeamento/planeamento.md`: só se mudarem sprints/milestones; acrescenta "Alterações em S<NN>: …" no topo.
4. Opcional (pergunta): atualizar o campo Sprint dos itens no GitHub Project.

Mostra o diff dos ficheiros antes de gravar. Depois sugere commitar com a skill `commit` (`docs(planeamento): revisão semanal S<NN>`) numa branch `docs/retro-S<NN>`.

## Output
- Ficheiros atualizados.
- Resumo de 5 linhas para partilhar na reunião: feito, números, eficiência, riscos, foco da próxima semana.
- Lembrete: se algum epic fechou esta semana, sugere `/escrever-relatorio <EPIC>`; se há tickets fechados sem devlog, sugere `/registar-devlog <ID>`.
