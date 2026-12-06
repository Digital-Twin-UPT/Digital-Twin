# Definition of Done — Network Digital Twin

> Ficheiro no repo: `docs/planeamento/definition-of-done.md`
> Usado pela skill **`/definir-criterios`** no refinement para gerar os critérios de aceitação de cada ticket.

**Como se relacionam:**
- **Definition of Done (DoD):** regras **gerais por tipo de ticket**. Iguais para todos os tickets do mesmo tipo.
- **Critérios de aceitação (CA):** regras **específicas do ticket**: o que tem de funcionar, o que tem de ser entregue e o que não pode partir no escopo que o ticket toca.

Um ticket só passa para **Done** quando cumpre os CA específicos, a verificação de não-regressão do seu escopo e a DoD do seu tipo.

---

## 1. Base comum (todos os tipos)

- [ ] Todos os critérios de aceitação do ticket estão marcados
- [ ] Progresso documentado em `docs/devlog.md` (recomendado: `/registar-devlog <ID>`)
- [ ] Commits e título do PR seguem a convenção `<tipo>(<ID>): <resumo>` (ver `docs/git-workflow.md`)
- [ ] Integrado na `main` **só via PR** com o template preenchido, CI verde e **aprovação do outro membro** (garantido pelo ruleset)
- [ ] Nada ficou "meio feito" sem rasto: pendentes viram ticket novo no Backlog, com link
- [ ] Nenhuma credencial, IP privado sensível ou ficheiro com copyright foi adicionado ao repo

---

## 2. DoD por tipo

### 2.1 Task de código (`type:task`)
- [ ] Código em `src/` (lógica) e `scripts/` (CLIs finos), seguindo a estrutura existente
- [ ] Testes unitários novos para o comportamento novo (fixtures/amostras, sem rede)
- [ ] `ruff check .`, `ruff format --check .` e `pytest -q` verdes localmente **e no CI**
- [ ] **Não-regressão do escopo** cumprida (ver secção 3)
- [ ] Testado em ambiente real quando o ticket toca rede/GNS3 (lab ou EXOS-VM), **nunca com escrita na rede física**
- [ ] `.env.example`, README ou docstrings atualizados se a interface/configuração mudou

### 2.2 Spike (`type:spike`)
- [ ] **Documento como resultado:** ADR em `docs/decisions/NNN-*.md` com Contexto, Opções consideradas (≥ 2), Decisão proposta e Consequências
- [ ] As perguntas do spike têm resposta explícita no ADR (ou "inconclusivo" com o motivo)
- [ ] Evidência: PoC, medições ou excertos de documentação citados (com links)
- [ ] PoC fica em `spikes/<ID>/` ou numa branch, **não entra em `src/`** sem ticket próprio
- [ ] Lista de tickets de seguimento propostos (título + estimativa) no fim do ADR, para a task de revisão
- [ ] ADR com estado **"Proposto"** (só passa a "Aceite" na task de revisão)
- [ ] Timebox respeitado; se foi ultrapassado, motivo registado no devlog

### 2.3 Revisão de ADRs (`type:task`, IDs `*-R1`)
- [ ] Cada ADR revisto passou a **"Aceite"** ou **"Rejeitado"** (com motivo)
- [ ] Decisões validadas com o orientador quando afetam o âmbito, registadas em `reunioes.md`
- [ ] Backlog atualizado: tickets criados, alterados ou removidos conforme o ADR
- [ ] Estimativas dos tickets afetados revistas

### 2.4 Validação, lab e benchmarks (`type:task`, ex.: `F2-13`, `F6-0x`)
- [ ] Procedimento reprodutível escrito (passos, comandos, topologia usada)
- [ ] Ambiente registado: versões (EXOS, GNS3, Python), hardware, commit testado
- [ ] Dados brutos guardados (`benchmarks/` ou `docs/evidencias/`) e não só conclusões
- [ ] Evidência para o relatório (logs, prints, gráficos) com legenda
- [ ] Resultados inesperados viram bug ou ticket novo

### 2.5 Documentação (`type:docs`)
- [ ] Conteúdo em PT-PT, coerente com ADRs e devlog
- [ ] Links, comandos e caminhos de ficheiros verificados
- [ ] Revisto pelo outro membro da equipa

### 2.6 Relatório (`type:docs` + `relatorio`)
- [ ] Tudo da secção 2.5
- [ ] Rascunho gerado/atualizado (recomendado: `/escrever-relatorio <EPIC>`) e **revisto por humanos**
- [ ] Cada afirmação técnica tem fonte: ADR, devlog, teste, benchmark ou referência bibliográfica
- [ ] TODOs e figuras em falta listados no fim do capítulo
- [ ] `docs/relatorio/README.md` com o estado do capítulo atualizado

### 2.7 Bug (`type:bug`)
- [ ] Passos de reprodução, comportamento esperado e observado documentados no ticket
- [ ] **Teste de regressão** que falha antes da correção e passa depois
- [ ] Causa raiz identificada e registada no devlog
- [ ] Tudo da secção 2.1 (incluindo a não-regressão do escopo)
- [ ] Se a causa raiz afeta outras áreas, ticket novo criado para elas

### 2.8 Epic (`type:epic`)
- [ ] Todos os tickets filhos em Done ou movidos explicitamente para outra milestone (com motivo)
- [ ] Critério de aceitação do epic validado de ponta a ponta (E2E)
- [ ] Capítulo/secção do relatório escrito (recomendado: `/escrever-relatorio <EPIC>`)
- [ ] Marco registado no devlog
- [ ] Tag/release se a milestone o previr

---

## 3. Mapa de não-regressão por escopo

A skill `/definir-criterios` identifica que ficheiros/áreas o ticket toca e acrescenta aos CA **todas** as verificações das áreas afetadas, incluindo as que **dependem** delas (ex.: mudar `models.py` afeta normalizadores, diff e sync).

| Área tocada | Quem depende dela | Verificações obrigatórias |
|---|---|---|
| `src/models.py` | tudo | Suite completa · `topologies/*.yaml` validam · amostras em `samples/` continuam a normalizar |
| `src/parser.py`, `src/validator.py` | auditoria (F5), drift | Testes do validator · todos os YAML em `topologies/` validam |
| Normalizadores / drivers (`src/exos_normalizer.py`, `src/drivers/*`) | crawler, diff, sync | Testes com amostras de **todas** as versões/vendors suportados (EXOS 16.1 e 33.1, Cisco, Junos) · nenhuma amostra removida |
| `src/crawler.py` | sync, polling, benchmarks | Testes · crawl real ao lab/EXOS-VM: nº de devices e links igual ao último crawl conhecido |
| `src/diff.py` | polling, persistência, MCP | Testes · `twin_poll.py` deteta desligar/religar um cabo |
| `src/gns3_sync.py`, provisionamento | réplica | Testes · `twin_sync --once` **duas vezes** num projeto GNS3 de teste: 2.ª execução sem alterações (idempotência) · projeto principal da réplica não tocado |
| `scripts/*` | utilizadores | `--help` funciona · execução `--once` sem erros |
| Persistência (BD) | API, UI, MCP | Migração aplica em BD vazia **e** numa BD existente sem perder dados |
| API / dashboard | utilizador | Testes `TestClient` · dashboard abre e mostra a topologia atual |
| Simulação What-If | MCP, relatório | Réplica volta ao estado inicial (diff vazio) após cada simulação |
| Servidor MCP | demo | Tools listadas no MCP Inspector · teste que prova que nenhuma tool alcança IPs da rede física |
| CI / `pyproject.toml` / dependências | todos | Pipeline verde num PR · instalação limpa (`pip install -r requirements.txt`) funciona |
| `docs/` | relatório | Links e caminhos válidos |

**Regra de segurança:** testes com escrita (sync, provisionamento, simulação) correm **só** contra projetos GNS3 de teste ou a réplica. Na rede física só leitura.

---

## 4. Formato dos critérios de aceitação gerados

```markdown
## Critérios de aceitação

### Específicos
- [ ] <resultado verificável — comando ou comportamento observável>
- [ ] …

### Não-regressão (escopo: <ficheiros/áreas>)
- [ ] <verificação do mapa da secção 3>
- [ ] …

### Definition of Done — <tipo>
- [ ] <itens herdados da secção 1 + secção 2.x>

### Fora de âmbito
- <o que este ticket NÃO faz, para evitar scope creep>
```
