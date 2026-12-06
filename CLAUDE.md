# Regras do repositório Digital Twin

Projeto Final IPT (LEI 2026/2027): Network Digital Twin multi-vendor. Python 3.10+, Pydantic, GNS3 API v2, ExtremeXOS JSON-RPC.

## Git
- Para **qualquer commit** usa a skill `commit`; para **qualquer pull request** usa a skill `pull-request`, mesmo que o pedido seja em linguagem natural e não use `/`.
- Nunca commits nem faças push diretamente para `main`. Trabalha sempre numa branch `<tipo>/<ID>-<slug>` (ex.: `feat/F2-04-fdb-arp-hosts`).
- Nunca faças merge de PRs, nunca aproves PRs e nunca uses `git push --force` sem pedido explícito.
- Mensagens de commit e títulos de PR: `<tipo>(<ID>): <resumo>` em PT-PT (ver `docs/git-workflow.md`).

## Processo
- Planeamento: `docs/planeamento/planeamento.md` (baseline) e `docs/planeamento/sprints.md` (semana atual).
- Definition of Done e mapa de não-regressão: `docs/planeamento/definition-of-done.md`.
- Antes de começar um ticket, confirma que tem a label `refinado` (critérios gerados com `/definir-criterios`).
- Ao concluir um ticket, sugere `/registar-devlog <ID>` antes de abrir o PR.
- Ao fechar um epic, sugere `/escrever-relatorio <EPIC>`.
- Decisões técnicas novas → ADR em `docs/decisions/NNN-*.md` (formato dos ADR 001/002).

## Qualidade
- Antes de commitar: `ruff check .`, `ruff format --check .`, `pytest -q`.
- Testes unitários não usam rede (fixtures em `samples/`).

## Segurança
- Testes com escrita (sync, provisionamento, simulação) só contra projetos GNS3 de teste ou a réplica, **nunca contra a rede física**.
- Nunca adiciones `.env`, credenciais, IPs sensíveis ou ficheiros com copyright ao repositório.

## Idioma
- Código e identificadores em inglês; documentação, commits, PRs, devlog e relatório em português de Portugal.
