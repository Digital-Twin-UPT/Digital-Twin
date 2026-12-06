<!-- Título do PR: <tipo>(<ID>): <resumo>  — é a mensagem do squash merge na main -->

## Ticket
Closes #<nº> · <ID> — <título do ticket>

## Porquê
<!-- Problema ou objetivo. Porque é que esta mudança é necessária agora? Ligar ao ADR se existir. -->

## O quê
<!-- Lista curta do que muda (ficheiros/módulos principais). -->

## Como
<!-- Abordagem técnica e decisões tomadas durante a implementação. Alternativas rejeitadas, se relevante. -->

## Testes
**Automatizados**
- [ ] `ruff check .` · `ruff format --check .`
- [ ] `pytest -q` → <nº> passed
- Testes novos: <lista>

**Manuais / lab**
<!-- Comandos executados, ambiente (lab físico, EXOS-VM, projeto GNS3 de teste) e resultado. -->

## Possíveis efeitos secundários
<!-- Escopo de não-regressão (docs/planeamento/definition-of-done.md §3): o que pode ser afetado e como foi verificado.
     Mudanças em .env, dependências, formato de dados, comandos CLI ou comportamento da réplica. -->

## Evidência
<!-- Logs, prints do GNS3/dashboard, quando aplicável. -->

## Checklist
- [ ] Critérios de aceitação do ticket cumpridos
- [ ] Definition of Done do tipo cumprida
- [ ] Progresso registado em `docs/devlog.md`
- [ ] Sem credenciais, IPs sensíveis ou ficheiros com copyright
- [ ] README / `.env.example` / docs atualizados se necessário
