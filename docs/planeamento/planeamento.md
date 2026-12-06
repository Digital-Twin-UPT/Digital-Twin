# Planeamento — Network Digital Twin

> Estado: **baseline v5 (06/12/2026)**. Issues, milestones e Project criados com `scripts/github/bootstrap_github.py`. A partir daqui, o planeamento é atualizado pela skill `/revisao-semanal`.
> Base: `roteiro_fases_e_mcp.pdf`, proposta IPT, repositório `Sparda120/Digital-Twin` (último commit 05/12/2026: "conclui Fase 1").
>
> **Alterações na v5:** fluxo Git (`docs/git-workflow.md`): skills `commit` e `pull-request` com ativação natural, `CLAUDE.md`, proteção da `main`; novo ticket F1-07 no S1; F1-03 (ADR 003) passa para o S5, na M-INT, porque alimenta o relatório intermédio.
>
> **Alterações na v4:** Definition of Done por tipo (`definition-of-done.md`); skill `/definir-criterios` no refinement; os CA dos drafts passam a ser **CA iniciais**, refinados na segunda-feira; F1-05 passa para o S2 (M1 fecha a 20/12).
>
> **Alterações na v3:** rituais semanais (refinement à segunda, revisão ao domingo); recomendação das skills `/registar-devlog` e `/escrever-relatorio` nos tickets; sugestão semanal em `sprints.md`.
>
> **Alterações na v2:** estimativas em horas; capacidade de 2 pessoas × 17,5 h/semana; requisito de devlog em todos os tickets; relatório escrito por fase e **versão completa antes do MCP**; MCP passa a milestone própria (extra); limpeza de ficheiros com copyright antecipada para o S1.

---

## 0. Pressupostos

| Item | Valor |
|---|---|
| Sprint | 1 semana (seg → dom). S1 começa a **07/12/2026** |
| Unidade de estimativa | **horas** |
| Capacidade | 2 pessoas × 17,5 h = **35 h/sprint**. Natal e Ano Novo (S3, S4): **17,5 h**. Páscoa (S16): **~26 h** |
| Ocupação planeada | **~65 %** da capacidade. O resto fica para bugs, reuniões, aprendizagem e imprevistos |
| Entrega intermédia | **sáb. 30/01/2027** (fim do S8) |
| Entrega final | **ter. 01/06/2027** (não confirmada; fim do S25) |
| Prioridade | MoSCoW: `must` / `should` / `could` |
| Tipos | `spike` (investigação → ADR), `task`, `docs`, `bug` (criados durante o dev) |
| Regra de spike | Cada spike gera um ADR em `docs/decisions/`. As tasks dependentes só arrancam depois da task **"Revisão dos ADRs"** da fase |

### Requisito obrigatório em TODOS os tickets
Cada ticket (epic, spike, task, docs e bug) inclui no fim dos critérios de aceitação:

```markdown
- [ ] Progresso documentado em `docs/devlog.md` (o que foi feito, como foi testado, próximo passo)
  > Recomendado: ao terminar, correr a skill **`/registar-devlog <ID-do-ticket>`**
```

Nos drafts abaixo este bloco aparece como **`[devlog]`** para não repetir o texto. Ao criar o ticket, substituir pelo bloco acima.

Nos **epics** e nas **tasks de relatório** aparece também **`[relatorio]`**, que se expande para:

```markdown
- [ ] Capítulo/secção do relatório atualizado em `docs/relatorio/`
  > Recomendado: correr a skill **`/escrever-relatorio <ID-do-epic>`** e rever o rascunho gerado
```

### Definition of Done e critérios de aceitação
- A **DoD por tipo** (spike, task de código, revisão de ADR, validação/lab, docs, relatório, bug, epic) e o **mapa de não-regressão por escopo** estão em `docs/planeamento/definition-of-done.md`.
- Os CA escritos nos drafts abaixo são **CA iniciais**. No refinement, cada ticket passa pela skill **`/definir-criterios <ID>`**, que gera os CA finais: específicos + não-regressão do escopo + DoD do tipo + fora de âmbito. Só depois o ticket recebe a label `refinado` e passa para To Do.

### Labels sugeridas
`type:epic` · `type:spike` · `type:task` · `type:docs` · `type:bug` · `fase:1`…`fase:6` · `mcp` · `relatorio` · `prio:must` · `prio:should` · `prio:could` · `entrega:intermedia`

### Campos sugeridos no GitHub Project
- **Iteration** "Sprint" (1 semana, início 07/12/2026)
- **Number** "Estimativa (h)"
- **Single select** "Prioridade"

### Template sugerido para issues (`.github/ISSUE_TEMPLATE/task.md`)
```markdown
## Descrição

## Critérios de aceitação
- [ ]

- [ ] Progresso documentado em `docs/devlog.md` (o que foi feito, como foi testado, próximo passo)
  > Recomendado: ao terminar, correr a skill `/registar-devlog <ID-do-ticket>`

## Dependências
```

---

## 0.1 Rituais semanais

| Quando | Ritual | Duração | Quem | Input | Output |
|---|---|---|---|---|---|
| Ao fechar cada ticket | `/registar-devlog <ID>` | 5–10 min | quem fez | ticket, commits, testes | entrada no `devlog.md` |
| **Domingo** (ou antes do refinement) | `/revisao-semanal` | 15–20 min | ambos | planeamento, `sprints.md`, Git, devlog, GitHub Project | relatório da semana, planeamento e `sprints.md` atualizados |
| **Segunda-feira** | **Refinement** + `/definir-criterios <ID>` por ticket | ~1,5 h | ambos | sugestão da semana em `sprints.md`, `definition-of-done.md` | CA finais em cada ticket (label `refinado`), tickets em **To Do**, responsável atribuído, estimativas revistas |
| Ao fechar cada epic | `/escrever-relatorio <EPIC>` | 30–60 min + revisão | ambos | ADRs, devlog, issues da fase | rascunho do capítulo em `docs/relatorio/` |

**Agenda do refinement (segunda-feira):**
1. Ler o resumo da semana anterior (`docs/planeamento/semanas/S<NN>.md`).
2. Rever a sugestão para a semana em `sprints.md` (já ajustada pela revisão semanal).
3. Para cada ticket sugerido: confirmar dependências (spikes/ADRs revistos?), correr **`/definir-criterios <ID>`**, rever os CA gerados e a estimativa, atribuir responsável e mover para **To Do**. Um ticket sem label `refinado` não entra em To Do.
4. Confirmar que a carga está **≤ 30 h** (≈ 85 % de 35 h), para ser sustentável.
5. Se houver ADRs novos, decidir se criam/alteram tickets no backlog.

**Colunas do board:** Backlog → To Do (semana) → In Progress → Review → Done.

O refinement e a revisão semanal custam ~3 h/semana a dividir pelos dois; estão dentro da margem livre de ~35 % da capacidade.

## 1. Estratégia do relatório

O relatório é escrito **por fase**: cada milestone termina com uma task `relatorio` que escreve o capítulo/secção dessa fase a partir dos ADRs e do devlog. Assim:

1. O relatório intermédio (30/01) já cobre Introdução, Estado da Arte, Arquitetura e Fases 1–2.
2. Ao fechar a Fase 4 e a Fase 5A, o relatório já tem quase todo o conteúdo técnico.
3. A **M6 fecha uma versão completa do relatório (v1, sem MCP) até 11/04**, com benchmarks e conclusões, e é revista pelo orientador.
4. Só depois começa o **MCP (M7, extra)**. Se correr bem, entra como capítulo adicional na M8. Se não correr, o projeto já está completo e entregável.

Estrutura prevista do relatório:

| Cap. | Conteúdo | Escrito em |
|---|---|---|
| 1 | Introdução e problema | M-INT |
| 2 | Estado da arte (Digital Twins de rede, GNS3, LLDP, NetDevOps) | M-INT |
| 3 | Arquitetura | M-INT, atualizado em M3/M4 |
| 4 | Implementação (4.1 F1 · 4.2 F2 · 4.3 F3 · 4.4 F4 · 4.5 F5A) | por fase |
| 5 | Testes, validação e benchmarks | M6 |
| 6 | Extensão: IA com MCP | M7/M8 (opcional) |
| 7 | Conclusões e trabalho futuro | M6, revisto na M8 |

---

## 2. Visão geral — Milestones e timeline

| Milestone | Sprints | Datas | Due date | Estimativa |
|---|---|---|---|---|
| **M1** Fase 1 — Fecho | S1 – S2 | 07/12 – 20/12/26 | 20/12/26 | 16,5 h |
| **M2** Fase 2 — Estado lógico e provisionamento | S1 – S5 | 07/12/26 – 10/01/27 | 10/01/27 | 108 h |
| **M-INT** Entrega intermédia | S1, S5 – S8 | até 30/01/27 | **30/01/27** | 35 h |
| **M3** Fase 3 — Multi-vendor | S6 – S11 | 11/01 – 21/02/27 | 21/02/27 | 117 h |
| **M4** Fase 4 — Persistência e dashboard | S11 – S13 | 15/02 – 07/03/27 | 07/03/27 | 61,5 h |
| **M5** Fase 5A — Auditoria, What-If e tráfego | S13 – S15 | 01/03 – 21/03/27 | 21/03/27 | 67,5 h |
| **M6** Fase 6 — Validação, benchmarks e **relatório completo (v1)** | S16 – S18 | 22/03 – 11/04/27 | **11/04/27** | 48 h |
| **M7** Fase 5B — IA com MCP (extra) | S19 – S20 | 12/04 – 25/04/27 | 25/04/27 | 49,5 h |
| **M8** Fecho e defesa | S21 – S25 | 26/04 – 30/05/27 | 30/05/27 | 30 h + buffer |

**Total ≈ 533 h** para ~830 h de capacidade (~64 %).

### Calendário de sprints

| Sprint | Datas | Cap. | Plano (h) | Foco |
|---|---|---|---|---|
| S1 | 07/12 – 13/12 | 35 | 35 | Fecho F1 · proteção da main · skills, DoD e planeamento no repo · spikes F2 (modelo lógico, provisionamento) · alinhar entrega intermédia |
| S2 | 14/12 – 20/12 | 35 | 34,5 | Limpeza do repo · amostras · spike hosts · revisão ADRs · modelos · VLAN · FDB/ARP |
| S3 | 21/12 – 27/12 | 17,5 | 18 | Gerador de config · crawler lógico · arranque de nós |
| S4 | 28/12 – 03/01 | 17,5 | 18 | Injetor de config · rotas |
| S5 | 04/01 – 10/01 | 35 | 33 | Hosts · diff lógico · fidelidade · lab IPT · relatório cap. 1–2 · ADR 003 |
| S6 | 11/01 – 17/01 | 35 | 27 | Relatório cap. 3–4 · spikes multi-vendor (antecipados) |
| S7 | 18/01 – 24/01 | 35 | 24 | Apresentação/demo · revisão ADRs F3 · refactor drivers |
| S8 | 25/01 – 31/01 | 35 | 9 | **Entrega 30/01** · release v0.2.0 + README · folga |
| S9 | 01/02 – 07/02 | 35 | 30 | Lab multi-vendor · driver Cisco |
| S10 | 08/02 – 14/02 | 35 | 33 | Config Cisco · concorrência · E2E · Juniper |
| S11 | 15/02 – 21/02 | 35 | 28,5 | Juniper config · relatório 4.3 · spikes F4 · revisão ADRs F4 |
| S12 | 22/02 – 28/02 | 35 | 33 | BD · snapshots · API · UI grafo |
| S13 | 01/03 – 07/03 | 35 | 24 | UI timeline · relatório 4.4 · spike What-If |
| S14 | 08/03 – 14/03 | 35 | 31,5 | Drift · simulação de falhas · reachability |
| S15 | 15/03 – 21/03 | 35 | 27 | Cenários · iperf3 · bloqueio de porta · relatório 4.5 |
| S16 | 22/03 – 28/03 | ~26 | 18 | Benchmarks (Páscoa) |
| S17 | 29/03 – 04/04 | 35 | 24 | Lab IPT final · análise · relatório cap. 5 e 7 |
| S18 | 05/04 – 11/04 | 35 | 6 + revisão | **Relatório v1 completo** → revisão do orientador |
| S19 | 12/04 – 18/04 | 35 | 19,5 | Spike MCP · tools de leitura e auditoria |
| S20 | 19/04 – 25/04 | 35 | 24 | Tools de simulação · testes MCP · cap. 6 |
| S21 – S22 | 26/04 – 09/05 | 70 | 30 | Revisão final do relatório · apresentação · demo · release |
| S23 – S25 | 10/05 – 30/05 | 105 | buffer | Bugs, correções do orientador, ensaios, extras (`could`) |

---

## 3. Drafts — Epics e Tasks

Formato: **ID · Título** — tipo · prioridade · estimativa · sprint · dependências, seguido de descrição e critérios de aceitação (CA).

---

### M1 — Fase 1: Fecho (due 20/12/2026)

#### E1 · [EPIC] Fase 1 — Base arquitetural, topologia L2 e GNS3 remoto
`type:epic` `fase:1` · **16,5 h** · S1 – S2

Fechar formalmente a Fase 1. O fluxo EXOS (X460 físico) → crawler BFS/LLDP → GNS3 remoto (Proxmox + Tailscale) já foi demonstrado. Faltam autenticação, verificação da ligação remota, documentação e limpeza do repositório.
- CA: réplica sincroniza contra GNS3 remoto com autenticação · `main` protegida · skills e planeamento versionados no repo · `[devlog]` (marco "Fase 1 fechada")

**F1-01 · Suporte a autenticação no `Gns3Client`**
`task` · must · 3 h · S1

Adicionar `GNS3_USER`/`GNS3_PASSWORD` (opcionais) e usar `HTTPBasicAuth` em todos os pedidos.
- CA: funciona com e sem credenciais · teste com mock confirma o header `Authorization` · `.env.example` atualizado · `[devlog]`

**F1-02 · Health-check do GNS3 remoto antes da sincronização**
`task` · must · 3 h · S1

`GET /v2/version` antes do sync, medir RTT e falhar cedo (timeout, 401, servidor em baixo).
- CA: `twin_sync.py` aborta sem tocar na réplica se o GNS3 não responder · RTT no log · testes com mock · `[devlog]`

**F1-03 · ADR 003 — GNS3 remoto em Proxmox com acesso via Tailscale**
`docs` · must · 3 h · S5 · milestone **M-INT** (alimenta INT-03)

Documentar a decisão (GNS3 local vs VPN IPT vs Tailscale vs port-forward) e os problemas resolvidos (DHCP/VLAN, offloading `e1000e`).
- CA: `docs/decisions/003-*.md` no formato dos ADR 001/002 · `[devlog]`

**F1-05 · Remover do repositório ficheiros com copyright e binários desnecessários**
`task` · must · 1,5 h · S2

O repo é público e contém o EPUB da O'Reilly (libgen), PDFs de livros/guias, o `.zip` e a imagem do WhatsApp. Remover, substituir por links/referências em `docs/referencias.md` e atualizar `.gitignore`. Avaliar limpar o histórico (`git filter-repo`).
- CA: nenhum ficheiro com copyright de terceiros na branch `main` · referências preservadas · `[devlog]`

**F1-07 · Proteção da `main`, templates de commit/PR e skills `commit` e `pull-request`**
`task` · must · 3 h · S1 · **fazer primeiro**

Ruleset na `main` (sem push direto, merge só via PR com 1 aprovação e CI verde), `.gitmessage`, `.github/pull_request_template.md`, `CLAUDE.md` e as skills `commit` e `pull-request` com ativação natural. Detalhe em `docs/git-workflow.md`. Precisa do dono do repo (Sparda120) ou de um admin.
- CA: `git push origin main` rejeitado · PR sem aprovação ou com CI vermelho não faz merge · aprovação invalidada por commit novo · skills ativam-se com "faz commit" / "abre o PR" · `[devlog]`

**F1-06 · Skills do repositório, DoD e planeamento versionado**
`task` · must · 6 h · S1

Criar `.claude/skills/` com `definir-criterios`, `registar-devlog`, `revisao-semanal` e `escrever-relatorio` (desenho em `.claude/skills/`). Criar `docs/planeamento/` com `planeamento.md` (este documento), `sprints.md` e `definition-of-done.md`, e o template de issue em `.github/ISSUE_TEMPLATE/`. Fazer cedo: os tickets do próprio S1 já devem passar por `/definir-criterios`.
- CA: quatro `SKILL.md` versionados e testados uma vez cada · `definition-of-done.md` versionado · `mapa-capitulos.md` e `template-semana.md` criados · `gh` autenticado com scope `project` · `[devlog]`

---

### M2 — Fase 2: Estado lógico e provisionamento (due 10/01/2027)

#### E2 · [EPIC] Fase 2 — Replicação de estado lógico e provisionamento (alta fidelidade)
`type:epic` `fase:2` `entrega:intermedia` · **108 h** · S1 – S5

Recolher VLANs, FDB, ARP, IPs e rotas; arrancar os nós no GNS3 e injetar a configuração equivalente.
- CA: depois de um `twin_sync`, um re-crawl da **réplica** produz diff lógico vazio (ou com diferenças documentadas) face à rede física · `[devlog]` · `[relatorio]` (marco "Fase 2 concluída")

**Risco principal:** X460 físicos em **EXOS 16.1**, réplica em **EXOS-VM 33.1**. Comandos e sintaxe podem divergir (spike F2-S2).

**F2-S1 · [SPIKE] Estratégia de provisionamento de configuração nos nós GNS3**
`spike` · must · 9 h · S1

Comparar consola Telnet do GNS3 (`pexpect`/Netmiko telnet), SSH via Netmiko e injeção de startup-config. Medir o tempo de boot do EXOS-VM e como detetar "pronto".
- CA: **ADR 004** com opção escolhida · PoC (1 VLAN injetada num EXOS-VM) · tempos medidos · `[devlog]`

**F2-S2 · [SPIKE] Modelo de dados lógico e fontes de recolha EXOS**
`spike` · must · 9 h · S1

Mapear `show vlan`, `show fdb`, `show iparp`, `show ipconfig`, `show iproute`, OSPF em EXOS 16.1 vs 33.1. Propor entidades Pydantic.
- CA: **ADR 005** com modelo, tabela comando → campos e diferenças entre versões · `[devlog]`

**F2-S3 · [SPIKE] Representação de hosts finais (PCs/servidores) na réplica**
`spike` · must · 6 h · S2

Hosts inferidos via FDB + ARP. Avaliar VPCS, contentores Docker (Alpine + `iperf3`) ou não representar. Considerar as necessidades da Fase 5A (ping, iperf).
- CA: **ADR 006** · `[devlog]`

**F2-R1 · Revisão dos ADRs 004–006 e refinamento do backlog da Fase 2**
`task` · must · 3 h · S2 · depende de F2-S1, F2-S2, F2-S3

- CA: ADRs com estado "Aceite" · issues F2-01…F2-13 ajustadas · `[devlog]`

**F2-01 · Recolher amostras reais dos comandos lógicos**
`task` · must · 3 h · S2 · depende de F2-S2

- CA: respostas do X460 e do EXOS-VM em `samples/`, sem credenciais nem dados sensíveis · `[devlog]`

**F2-02 · Estender modelos Pydantic com estado lógico**
`task` · must · 6 h · S2 · depende de F2-R1

`Vlan`, `FdbEntry`, `ArpEntry`, `Route`, IP por interface, `DeviceType.HOST`.
- CA: testes de validação (IP inválido, VLAN fora de 1–4094…) · testes existentes verdes · `[devlog]`

**F2-03 · Normalizador EXOS de VLANs**
`task` · must · 6 h · S2 · depende de F2-01, F2-02

- CA: testes sobre amostras das duas versões do EXOS · `[devlog]`

**F2-04 · Normalizador FDB + ARP e inferência de hosts finais**
`task` · must · 9 h · S2 · depende de F2-03

Cruzar MAC → porta com MAC → IP; excluir MACs aprendidos em portas inter-switch.
- CA: host ligado a um X460 aparece na porta correta · MACs de uplink ignorados · testes · `[devlog]`

**F2-05 · Normalizador de IPs de interfaces e rotas (estáticas/OSPF)**
`task` · must · 6 h · S4

- CA: rotas e IPs de VLAN interfaces no modelo · testes com amostras · `[devlog]`

**F2-06 · Integrar recolha lógica no crawler**
`task` · must · 6 h · S3 · depende de F2-03, F2-04

Flag `--with-logical`; respeitar timeouts do X460; falha de um comando não aborta o crawl.
- CA: crawl completo com estado lógico contra o lab · tempo total medido · `[devlog]`

**F2-07 · Diff de estado lógico**
`task` · must · 6 h · S5

VLAN criada/removida, porta mudou de VLAN, host apareceu/mudou de porta, rota alterada.
- CA: testes para cada tipo de evento · `[devlog]`

**F2-08 · Arranque automático dos nós na réplica**
`task` · must · 3 h · S3 · depende de F2-R1

`POST /nodes/{id}/start` e espera pelo estado "pronto" (critério do ADR 004).
- CA: nós ficam `started` · timeout configurável · teste com mock · `[devlog]`

**F2-09 · Gerador de configuração EXOS a partir do modelo**
`task` · must · 9 h · S3 · depende de F2-02

Templates Jinja2: sysName, VLANs, portas enable/disable, IPs, rotas estáticas.
- CA: snapshot tests do texto gerado · config aplicada num EXOS-VM sem erros · `[devlog]`

**F2-10 · Injetor de configuração na réplica**
`task` · must · 12 h · S4 · depende de F2-08, F2-09

Método do ADR 004; idempotente; log por nó.
- CA: `twin_sync --provision` configura todos os nós · segunda execução sem erros · `[devlog]`

**F2-11 · Criar hosts finais na réplica**
`task` · must · 6 h · S5 · depende de F2-04, F2-S3

- CA: hosts criados, ligados à porta certa e com ping ao gateway dentro da réplica · `[devlog]`

**F2-12 · Teste de fidelidade réplica vs. físico**
`task` · must · 6 h · S5 · depende de F2-06, F2-10

Crawler contra a réplica e comparação com o snapshot físico via `diff`.
- CA: comando que gera relatório de fidelidade · diferenças conhecidas documentadas · `[devlog]`

**F2-13 · Validação E2E da Fase 2 no lab do IPT**
`task` · must · 3 h · S5 · depende de F2-12

- CA: evidência (logs/prints) guardada para o relatório · `[devlog]` (marco)

---

### M-INT — Entrega intermédia (due 30/01/2027)

#### E-INT · [EPIC] Entrega intermédia
`type:epic` `relatorio` `entrega:intermedia` · **32 h** · S1, S5 – S8
- CA: relatório e apresentação submetidos · `[devlog]`

**INT-01 · Confirmar formato da entrega intermédia e registar a reunião de demonstração**
`task` · must · 2 h · **S1**

Inclui a ata da reunião de 04–05/12 (antes em F1-04) em `reunioes.md`.
- CA: requisitos (formato, nº páginas, template IPT, critérios) e ata em `reunioes.md` · tasks INT ajustadas · `[devlog]`

**INT-02 · Relatório — cap. 1 (Introdução) e cap. 2 (Estado da arte)**
`docs` `relatorio` · must · 9 h · S5 · depende de INT-01

Base: proposta IPT e artigos de referência.
- CA: capítulos em rascunho completo · referências bibliográficas formatadas · `[devlog]` · `[relatorio]`

**INT-03 · Relatório — cap. 3 (Arquitetura) e secções 4.1–4.2 (Fases 1 e 2) + plano restante**
`docs` `relatorio` · must · 9 h · S6 · depende de F2-13

Base: ADRs 001–006 e devlog. Incluir o plano/Gantt das fases seguintes.
- CA: rascunho completo · diagramas de arquitetura incluídos · `[devlog]` · `[relatorio]`

**INT-04 · Revisão e submissão do relatório intermédio**
`docs` `relatorio` · must · 3 h · S8

- CA: relatório revisto pelos dois e submetido até 30/01 · `[devlog]`

**INT-05 · Apresentação e demo da entrega intermédia**
`docs` · must · 6 h · S7 · depende de F2-13

Slides, guião da demo ao vivo e **vídeo de backup**.
- CA: demo ensaiada de ponta a ponta · `[devlog]`

**INT-06 · Release v0.2.0 e README atualizado**
`task` · should · 3 h · S8

README com arquitetura, quick start e estado por fase (antes em F1-04).
- CA: tag, release notes · README com "Quick start" e diagrama · `[devlog]`

---

### M3 — Fase 3: Multi-vendor (due 21/02/2027)

#### E3 · [EPIC] Fase 3 — Arquitetura multi-vendor (ExtremeXOS + Cisco + Juniper)
`type:epic` `fase:3` · **117 h** · S6 – S11

Padrão Driver/Adapter mantendo o modelo comum. Com a capacidade atual, **Juniper passa a `should`** (ainda depende do orientador).
- CA: topologia mista EXOS + Cisco (+ Juniper) descoberta e replicada automaticamente · `[devlog]` · `[relatorio]` (marco)

**F3-S1 · [SPIKE] Arquitetura de drivers e bibliotecas de acesso**
`spike` · must · 9 h · S6

`BaseDeviceDriver`; deteção de SO via `nbrSysDescr`/CDP; Netmiko vs Scrapli vs NAPALM vs Nornir vs RESTCONF/NETCONF; normalização de nomes de interfaces.
- CA: **ADR 007** com diagrama de classes · `[devlog]`

**F3-S2 · [SPIKE] Imagens Cisco/Juniper no GNS3 e recursos do servidor**
`spike` · must · 9 h · S6

Imagens e licenciamento (IOSv, IOSvL2, CSR1000v/Cat8000v, vJunos-switch, vSRX), RAM/CPU por nó (VM com 32 GiB), suporte RESTCONF/NETCONF/LLDP/CDP.
- CA: **ADR 008** com imagens e templates escolhidos · `[devlog]`

**F3-R1 · Revisão dos ADRs 007–008 e refinamento do backlog da Fase 3**
`task` · must · 3 h · S7
- CA: ADRs "Aceite" · issues F3 ajustadas · `[devlog]`

**F3-01 · Criar `BaseDeviceDriver` e refatorar EXOS para `ExosDriver`**
`task` · must · 9 h · S7 · depende de F3-R1
- CA: sem regressões · crawler usa a interface abstrata · `[devlog]`

**F3-02 · Deteção automática de vendor e registo de drivers**
`task` · must · 6 h · S7
- CA: driver certo escolhido a partir de sysDescr/platform · fallback com aviso · testes · `[devlog]`

**F3-03 · Mapeamento vendor/modelo → template GNS3**
`task` · must · 3 h · S8
- CA: configuração em YAML, sem hardcode · `[devlog]`

**F3-04 · Topologia "física" de teste multi-vendor**
`task` · must · 6 h · S9 · depende de F3-S2
- CA: projeto GNS3 com EXOS + Cisco (+ Juniper) e gestão acessível ao controlador · `[devlog]`

**F3-05 · Normalização de nomes de interfaces e portas GNS3 por template**
`task` · must · 6 h · S9
- CA: nome lógico ↔ `adapter_number`/`port_number` por template · testes por vendor · `[devlog]`

**F3-06 · Driver Cisco IOS/IOS-XE (recolha + normalização)**
`task` · must · 18 h · S9 · depende de F3-01, F3-04

LLDP + CDP, interfaces, VLANs, MAC, ARP, rotas; amostras em `samples/cisco/`.
- CA: Cisco no modelo comum com o mesmo detalhe do EXOS · testes · `[devlog]`

**F3-07 · Gerador/injetor de configuração Cisco para a réplica**
`task` · must · 9 h · S10 · depende de F3-06
- CA: nós Cisco da réplica configurados automaticamente · `[devlog]`

**F3-08 · Recolha concorrente no crawler**
`task` · should · 6 h · S10
- CA: `concurrent.futures` por nível do BFS · tempo antes/depois medido · `[devlog]`

**F3-09 · Validação E2E multi-vendor**
`task` · must · 3 h · S10
- CA: evidência guardada para o relatório · `[devlog]`

**F3-10 · Driver Juniper Junos (PyEZ/NETCONF)**
`task` · should · 15 h · S10 · depende da confirmação do orientador
- CA: Junos no modelo comum · testes · `[devlog]`

**F3-11 · Gerador/injetor de configuração Junos**
`task` · should · 9 h · S11 · depende de F3-10
- CA: nós Junos da réplica configurados · `[devlog]`

**F3-12 · Relatório — secção 4.3 (Fase 3) e atualização do cap. 3**
`docs` `relatorio` · must · 6 h · S11
- CA: secção escrita a partir dos ADRs 007–008 e devlog · `[devlog]` · `[relatorio]`

---

### M4 — Fase 4: Persistência temporal e dashboard (due 07/03/2027)

#### E4 · [EPIC] Fase 4 — Persistência temporal, histórico e painel web
`type:epic` `fase:4` · **61,5 h** · S11 – S13
- CA: cada ciclo grava snapshot/diff · dashboard mostra grafo, histórico e estado da sincronização · `[devlog]` · `[relatorio]` (marco)

**F4-S1 · [SPIKE] Modelo de persistência temporal**
`spike` · must · 6 h · S11

SQLite + SQLAlchemy/SQLModel; snapshots vs. eventos (diffs) vs. híbrido; retenção.
- CA: **ADR 009** · `[devlog]`

**F4-S2 · [SPIKE] Stack do dashboard**
`spike` · must · 6 h · S11

FastAPI + (Jinja/HTMX vs React); Cytoscape.js vs vis-network; SSE vs WebSocket vs polling.
- CA: **ADR 010** · `[devlog]`

**F4-R1 · Revisão dos ADRs 009–010 e refinamento do backlog**
`task` · must · 1,5 h · S11
- CA: ADRs "Aceite" · issues F4 ajustadas · `[devlog]`

**F4-01 · Camada de persistência (schema, repositório, testes)**
`task` · must · 9 h · S12
- CA: testes com BD em memória · `[devlog]`

**F4-02 · Gravar snapshot + diffs em cada ciclo do `twin_sync`**
`task` · must · 6 h · S12
- CA: histórico consultável após N ciclos · `[devlog]`

**F4-03 · API FastAPI**
`task` · must · 9 h · S12

`/topology/current`, `/snapshots`, `/snapshots/{id}`, `/diffs`, `/sync/status`.
- CA: testes com `TestClient` · OpenAPI gerado · `[devlog]`

**F4-04 · UI — grafo da rede em tempo real**
`task` · must · 9 h · S12
- CA: grafo atualiza sem refresh manual · `[devlog]`

**F4-05 · UI — timeline de alterações e estado de sincronização**
`task` · should · 6 h · S13
- CA: lista cronológica de diffs · indicador de estado do GNS3 remoto · `[devlog]`

**F4-06 · Containerização (Dockerfile + docker-compose)**
`task` · could · 3 h · S13
- CA: `docker compose up` arranca controlador + API · `[devlog]`

**F4-07 · Relatório — secção 4.4 (Fase 4)**
`docs` `relatorio` · must · 6 h · S13
- CA: secção escrita · screenshots do dashboard · `[devlog]` · `[relatorio]`

---

### M5 — Fase 5A: Auditoria, What-If e tráfego (due 21/03/2027)

#### E5 · [EPIC] Fase 5A — Auditoria, simulação "What-If" e injeção de tráfego
`type:epic` `fase:5` · **67,5 h** · S13 – S15

Parte **core** da Fase 5: cobre os pontos da proposta do IPT (injeção de tráfego com iperf e cenários de atuação na rede). Não depende do MCP.
- CA: drift, simulação de falhas com rollback, reachability e iperf3 funcionam na réplica via CLI · `[devlog]` · `[relatorio]` (marco)

**F5-S1 · [SPIKE] Execução de testes What-If e tráfego na réplica**
`spike` · must · 9 h · S13

Simular falhas via API GNS3 (suspender/apagar link, `shutdown` na consola), executar ping/traceroute/`iperf3` dentro dos nós, tempos de convergência, rollback.
- CA: **ADR 011** · `[devlog]`

**F5-R1 · Revisão do ADR 011 e refinamento do backlog**
`task` · must · 1,5 h · S14
- CA: ADR "Aceite" · issues F5 ajustadas · `[devlog]`

**F5-01 · Detetor de configuration drift**
`task` · must · 9 h · S14

Topologia descoberta vs `topologies/*.yaml` (estender `validator.py`).
- CA: relatório estruturado de desvios · testes · `[devlog]`

**F5-02 · Motor de simulação de falhas com rollback**
`task` · must · 12 h · S14 · depende de F5-S1

`simulate_link_down(a, b)`, `simulate_node_down(n)`; rollback garantido mesmo em erro.
- CA: réplica volta ao estado inicial após cada simulação (validado com diff) · `[devlog]`

**F5-03 · `check_twin_reachability(src, dst)`**
`task` · must · 9 h · S14
- CA: ping/traceroute entre nós da réplica com resultado estruturado · `[devlog]`

**F5-04 · Cenários What-If declarativos (YAML) e relatório de impacto**
`task` · should · 6 h · S15
- CA: pelo menos 3 cenários (perda de link principal, queda de switch, VLAN mal configurada) · `[devlog]`

**F5-05 · Injeção de tráfego com iperf3 na réplica**
`task` · must · 9 h · S15

Pedido explícito na proposta. Throughput/perda e impacto de uma falha sob carga.
- CA: métricas recolhidas e guardadas para o relatório · `[devlog]`

**F5-06 · Cenário de atuação: bloqueio dinâmico de porta perante anomalia**
`task` · should · 6 h · S15

Pedido no plano da proposta do IPT.
- CA: anomalia detetada → porta bloqueada na réplica → efeito verificado · `[devlog]`

**F5-07 · Relatório — secção 4.5 (Fase 5A)**
`docs` `relatorio` · must · 6 h · S15
- CA: secção escrita com resultados dos cenários · `[devlog]` · `[relatorio]`

---

### M6 — Fase 6: Validação, benchmarks e relatório completo v1 (due 11/04/2027)

#### E6 · [EPIC] Fase 6 — Validação no IPT, benchmarks e relatório completo (sem MCP)
`type:epic` `fase:6` `relatorio` · **48 h** · S16 – S18
- CA: relatório v1 completo e entregue ao orientador para revisão **antes de começar o MCP** · `[devlog]` · `[relatorio]` (marco)

**F6-01 · Metodologia de benchmarks**
`docs` · must · 3 h · S16
- CA: métricas, repetições, topologias de tamanho crescente e ferramentas definidas · `[devlog]`

**F6-02 · Benchmark: tempo de descoberta BFS vs nº de switches/saltos**
`task` · must · 6 h · S16
- CA: dados brutos em `benchmarks/` · `[devlog]`

**F6-03 · Benchmark: tempo de reação a falhas**
`task` · must · 6 h · S16

Switch físico vs VM QEMU, TTL LLDP, intervalo de polling.
- CA: dados brutos em `benchmarks/` · `[devlog]`

**F6-04 · Benchmark: overhead no servidor GNS3 remoto**
`task` · should · 3 h · S16
- CA: RAM/CPU por nó e por vendor · `[devlog]`

**F6-05 · Validação experimental final no lab do IPT**
`task` · must · 6 h · S17
- CA: cenário completo (descoberta → réplica → What-If → tráfego) com evidência · `[devlog]`

**F6-06 · Análise de resultados e gráficos**
`task` · must · 6 h · S17
- CA: gráficos reprodutíveis por script · `[devlog]`

**F6-07 · Relatório — cap. 5 (Testes e resultados) e cap. 7 (Conclusões)**
`docs` `relatorio` · must · 12 h · S17
- CA: capítulos escritos · `[devlog]` · `[relatorio]`

**F6-08 · Revisão integral e entrega do relatório v1 ao orientador**
`docs` `relatorio` · must · 6 h · S18
- CA: relatório coerente de ponta a ponta · enviado ao orientador · `[devlog]`

---

### M7 — Fase 5B: IA com MCP (extra) (due 25/04/2027)

#### E7 · [EPIC] Fase 5B — Servidor MCP e IA (extensão)
`type:epic` `fase:5` `mcp` · **49,5 h** · S19 – S20

Extensão: expor as capacidades da Fase 5A a um assistente de IA, **sem nunca tocar na rede física**. Só arranca depois de M6.
- CA: demo do roteiro (pergunta em português → `get_live_topology` → `simulate_link_down` → `check_twin_reachability` → resposta com evidência) funciona · `[devlog]` · `[relatorio]` (marco)

**F7-S1 · [SPIKE] Servidor MCP: SDK, transporte, cliente e segurança**
`spike` · must · 9 h · S19

SDK Python (FastMCP), stdio vs Streamable HTTP, cliente para a demo, guard-rails (só réplica, allowlist, timeouts, audit log), MCP Inspector.
- CA: **ADR 012** · `[devlog]`

**F7-R1 · Revisão do ADR 012 e refinamento do backlog**
`task` · must · 1,5 h · S19
- CA: ADR "Aceite" · issues M7 ajustadas · `[devlog]`

**F7-01 · `src/mcp_server.py` com tools de leitura**
`task` · must · 6 h · S19

`get_live_topology()`, `get_recent_diffs()`.
- CA: tools visíveis e funcionais no MCP Inspector · `[devlog]`

**F7-02 · Tool MCP `audit_against_policy()`**
`task` · must · 3 h · S19 · depende de F5-01
- CA: devolve desvios estruturados · `[devlog]`

**F7-03 · Tools MCP de simulação com guard-rails**
`task` · must · 9 h · S20 · depende de F5-02, F5-03

`simulate_link_down`, `check_twin_reachability`; validação de argumentos, timeouts, audit log.
- CA: impossível atingir a rede física (testado) · rollback garantido · `[devlog]`

**F7-04 · Testes do servidor MCP**
`task` · must · 6 h · S20
- CA: unitários + sessão com MCP Inspector + conjunto de prompts de teste · `[devlog]`

**F7-05 · Guião da demonstração com assistente de IA**
`docs` · must · 3 h · S20
- CA: guião ensaiado · `[devlog]`

**F7-06 · Relatório — cap. 6 (Extensão: IA com MCP)**
`docs` `relatorio` `mcp` · must · 6 h · S20
- CA: capítulo escrito · `[devlog]` · `[relatorio]`

**F7-07 · Tools MCP adicionais (`run_what_if_scenario`, `simulate_node_down`)**
`task` · could · 6 h · S23+
- CA: tools expostas e testadas · `[devlog]`

---

### M8 — Fecho e defesa (due 30/05/2027)

#### E8 · [EPIC] Fecho, relatório final e defesa
`type:epic` `relatorio` · **30 h** + buffer · S21 – S25
- CA: relatório final, apresentação e release entregues · `[devlog]` · `[relatorio]` (marco final)

**F8-01 · Revisão final do relatório (feedback do orientador + capítulo MCP)**
`docs` `relatorio` · must · 12 h · S21
- CA: comentários do orientador resolvidos · versão final submetida · `[devlog]` · `[relatorio]`

**F8-02 · Apresentação final**
`docs` · must · 6 h · S21–S22
- CA: slides revistos · `[devlog]`

**F8-03 · Demo ao vivo e vídeo de backup**
`docs` · must · 6 h · S22
- CA: demo completa gravada · `[devlog]`

**F8-04 · Ensaio da defesa com o orientador**
`task` · should · 3 h · S22
- CA: feedback registado em `reunioes.md` · `[devlog]`

**F8-05 · Release v1.0.0**
`task` · must · 3 h · S22
- CA: tag, release notes e README final · `[devlog]`

---

## 4. Riscos e notas

1. **EXOS 16.1 (físico) vs 33.1 (VM):** pode aumentar F2-03…F2-10. O spike F2-S2 está no S1 para medir isto cedo.
2. **Imagens Cisco/Juniper** (licenciamento, RAM) podem bloquear a Fase 3. O spike F3-S2 foi antecipado para o S6.
3. **Âmbito Juniper** depende do orientador. Se for cortado, liberta ~24 h.
4. **Relatório v1 até 11/04** é o ponto de controlo principal: se a M6 atrasar, o MCP encolhe, não o relatório.
5. **Data final não confirmada:** S23–S25 funcionam como buffer.
6. **Bugs:** ~35 % de capacidade livre por sprint cobre bugs, reuniões e imprevistos.
