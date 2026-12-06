# Sugestão semanal de tickets — Network Digital Twin

> Ficheiro no repo: `docs/planeamento/sprints.md`
> Usado no **refinement de segunda-feira**: cada ticket passa por `/definir-criterios <ID>` e depois vai de Backlog → To Do.
> Atualizado automaticamente pela skill **`/revisao-semanal`** (domingo), conforme o progresso real.
>
> Capacidade: 35 h/sprint (2 × 17,5 h). **Carga saudável: ≤ 30 h.** Semanas de feriados: ~17,5 h.
> Estado: `[ ]` por fazer · `[~]` em curso / transitou · `[x]` feito

---

## Semana atual

**S1 — 07/12 a 13/12/2026** · Milestone: M1 (fecho) + início M2
**Objetivo:** fechar a Fase 1, limpar o repo e investigar o modelo lógico e o provisionamento.

| | ID | Ticket | h | Responsável |
|---|---|---|---|---|
| [ ] | F1-01 | Autenticação no `Gns3Client` | 3 | |
| [ ] | F1-02 | Health-check do GNS3 remoto | 3 | |
| [ ] | F1-07 | Proteção da main + skills commit/PR | 3 | |
| [ ] | F1-06 | Skills + DoD + planeamento no repo | 6 | |
| [ ] | INT-01 | Formato da entrega intermédia + ata da reunião | 2 | |
| [ ] | F2-S2 | [SPIKE] Modelo lógico EXOS (16.1 vs 33.1) | 9 | |
| [ ] | F2-S1 | [SPIKE] Estratégia de provisionamento | 9 | |
| | | **Total** | **35** | |

**Se sobrar tempo:** F2-01 (amostras reais).
**Ordem sugerida:** F1-07 → F1-06 → resto (a partir daí tudo entra na `main` por PR).
**Atenção:** semana no limite (35 h). Se apertar, F2-S1 começa no S1 e termina no início do S2. No primeiro refinement, correr `/definir-criterios` à mão (ou com o draft da skill) para os tickets do S1.

---

## Próximas semanas

### S2 — 14/12 a 20/12 · M2
**Objetivo:** fechar M1 (limpeza do repo), decidir a arquitetura da Fase 2 (ADRs 004–006) e começar o modelo lógico.

| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F1-05 | Remover ficheiros com copyright | 1,5 |
| [ ] | F2-01 | Amostras reais dos comandos lógicos | 3 |
| [ ] | F2-S3 | [SPIKE] Hosts finais na réplica | 6 |
| [ ] | F2-R1 | Revisão dos ADRs 004–006 | 3 |
| [ ] | F2-02 | Modelos Pydantic com estado lógico | 6 |
| [ ] | F2-03 | Normalizador de VLANs | 6 |
| [ ] | F2-04 | Normalizador FDB + ARP / hosts | 9 |
| | | **Total** | **34,5** |

**Se sobrar tempo:** F2-08. **Atenção:** F2-02 só depois de F2-R1.

### S3 — 21/12 a 27/12 · M2 · Natal (~17,5 h)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F2-08 | Arranque automático dos nós | 3 |
| [ ] | F2-09 | Gerador de configuração EXOS | 9 |
| [ ] | F2-06 | Recolha lógica no crawler | 6 |
| | | **Total** | **18** |

### S4 — 28/12 a 03/01 · M2 · Ano Novo (~17,5 h)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F2-10 | Injetor de configuração | 12 |
| [ ] | F2-05 | IPs e rotas | 6 |
| | | **Total** | **18** |

### S5 — 04/01 a 10/01 · fecho M2 (due 10/01)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F2-11 | Hosts finais na réplica | 6 |
| [ ] | F2-07 | Diff de estado lógico | 6 |
| [ ] | F2-12 | Teste de fidelidade | 6 |
| [ ] | F2-13 | E2E no lab do IPT | 3 |
| [ ] | INT-02 | Relatório cap. 1–2 | 9 |
| [ ] | F1-03 | ADR 003 — Proxmox + Tailscale | 3 |
| | | **Total** | **33** |

### S6 — 11/01 a 17/01 · M-INT + M3
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | INT-03 | Relatório cap. 3 + 4.1–4.2 | 9 |
| [ ] | F3-S1 | [SPIKE] Arquitetura de drivers | 9 |
| [ ] | F3-S2 | [SPIKE] Imagens Cisco/Juniper | 9 |
| | | **Total** | **27** |

### S7 — 18/01 a 24/01 · M-INT + M3
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | INT-05 | Apresentação e demo | 6 |
| [ ] | F3-R1 | Revisão ADRs 007–008 | 3 |
| [ ] | F3-01 | `BaseDeviceDriver` + `ExosDriver` | 9 |
| [ ] | F3-02 | Deteção de vendor | 6 |
| | | **Total** | **24** |

### S8 — 25/01 a 31/01 · **Entrega intermédia 30/01**
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | INT-04 | Revisão e submissão do relatório | 3 |
| [ ] | INT-06 | Release v0.2.0 + README | 3 |
| [ ] | F3-03 | Mapeamento vendor → template | 3 |
| | | **Total** | **9** |

Semana leve de propósito: folga para a entrega e ensaio da demo.

### S9 — 01/02 a 07/02 · M3
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F3-04 | Lab de teste multi-vendor | 6 |
| [ ] | F3-05 | Nomes de interfaces ↔ portas GNS3 | 6 |
| [ ] | F3-06 | Driver Cisco | 18 |
| | | **Total** | **30** |

### S10 — 08/02 a 14/02 · M3
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F3-07 | Config Cisco na réplica | 9 |
| [ ] | F3-08 | Recolha concorrente | 6 |
| [ ] | F3-09 | E2E multi-vendor | 3 |
| [ ] | F3-10 | Driver Juniper (should) | 15 |
| | | **Total** | **33** |

### S11 — 15/02 a 21/02 · fecho M3 (due 21/02) + M4
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F3-11 | Config Junos (should) | 9 |
| [ ] | F3-12 | Relatório 4.3 | 6 |
| [ ] | F4-S1 | [SPIKE] Persistência | 6 |
| [ ] | F4-S2 | [SPIKE] Stack do dashboard | 6 |
| [ ] | F4-R1 | Revisão ADRs 009–010 | 1,5 |
| | | **Total** | **28,5** |

### S12 — 22/02 a 28/02 · M4
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F4-01 | Camada de persistência | 9 |
| [ ] | F4-02 | Snapshots por ciclo | 6 |
| [ ] | F4-03 | API FastAPI | 9 |
| [ ] | F4-04 | UI — grafo | 9 |
| | | **Total** | **33** |

### S13 — 01/03 a 07/03 · fecho M4 (due 07/03) + M5
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F4-05 | UI — timeline | 6 |
| [ ] | F4-06 | Containerização (could) | 3 |
| [ ] | F4-07 | Relatório 4.4 | 6 |
| [ ] | F5-S1 | [SPIKE] What-If e tráfego | 9 |
| | | **Total** | **24** |

### S14 — 08/03 a 14/03 · M5
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F5-R1 | Revisão ADR 011 | 1,5 |
| [ ] | F5-01 | Configuration drift | 9 |
| [ ] | F5-02 | Simulação de falhas + rollback | 12 |
| [ ] | F5-03 | Reachability | 9 |
| | | **Total** | **31,5** |

### S15 — 15/03 a 21/03 · fecho M5 (due 21/03)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F5-04 | Cenários What-If | 6 |
| [ ] | F5-05 | iperf3 na réplica | 9 |
| [ ] | F5-06 | Bloqueio dinâmico de porta | 6 |
| [ ] | F5-07 | Relatório 4.5 | 6 |
| | | **Total** | **27** |

### S16 — 22/03 a 28/03 · M6 · Páscoa (~26 h)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F6-01 | Metodologia de benchmarks | 3 |
| [ ] | F6-02 | Benchmark BFS | 6 |
| [ ] | F6-03 | Benchmark reação a falhas | 6 |
| [ ] | F6-04 | Benchmark overhead | 3 |
| | | **Total** | **18** |

### S17 — 29/03 a 04/04 · M6
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F6-05 | Validação final no lab | 6 |
| [ ] | F6-06 | Análise e gráficos | 6 |
| [ ] | F6-07 | Relatório cap. 5 e 7 | 12 |
| | | **Total** | **24** |

### S18 — 05/04 a 11/04 · **Relatório v1 completo (due 11/04)**
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F6-08 | Revisão integral e envio ao orientador | 6 |
| | | **Total** | **6** |

Semana leve de propósito: absorve atrasos das fases anteriores. **Não iniciar o MCP antes de F6-08 fechado.**

### S19 — 12/04 a 18/04 · M7 (MCP, extra)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F7-S1 | [SPIKE] Servidor MCP | 9 |
| [ ] | F7-R1 | Revisão ADR 012 | 1,5 |
| [ ] | F7-01 | Tools de leitura | 6 |
| [ ] | F7-02 | `audit_against_policy` | 3 |
| | | **Total** | **19,5** |

### S20 — 19/04 a 25/04 · fecho M7 (due 25/04)
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F7-03 | Tools de simulação | 9 |
| [ ] | F7-04 | Testes MCP | 6 |
| [ ] | F7-05 | Guião da demo IA | 3 |
| [ ] | F7-06 | Relatório cap. 6 | 6 |
| | | **Total** | **24** |

### S21 — 26/04 a 02/05 · M8
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F8-01 | Revisão final do relatório | 12 |
| [ ] | F8-02 | Apresentação final | 6 |
| | | **Total** | **18** |

### S22 — 03/05 a 09/05 · M8
| | ID | Ticket | h |
|---|---|---|---|
| [ ] | F8-03 | Demo ao vivo + vídeo | 6 |
| [ ] | F8-04 | Ensaio com o orientador | 3 |
| [ ] | F8-05 | Release v1.0.0 | 3 |
| | | **Total** | **12** |

### S23 – S25 — 10/05 a 30/05 · Buffer
Bugs, correções do orientador, ensaios e `could` (F7-07, F4-06 se ficou para trás).

---

## Histórico de semanas
*(A `/revisao-semanal` move para aqui cada semana fechada, com horas planeadas vs concluídas e link para `semanas/S<NN>.md`.)*

| Sprint | Planeado (h) | Concluído (h) | % | Transitou | Resumo |
|---|---|---|---|---|---|
