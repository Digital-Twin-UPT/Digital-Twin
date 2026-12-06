# Mapa epic → capítulo do relatório

| Epic / ticket | Milestone | Capítulo(s) | Ficheiro(s) em `docs/relatorio/` | ADRs | Período (aprox.) |
|---|---|---|---|---|---|
| INT-02 | M-INT | 1 Introdução · 2 Estado da arte | `01-introducao.md`, `02-estado-da-arte.md` | — | — |
| E1 | M1 | 4.1 Fase 1 (topologia L2, GNS3 remoto) · 3 Arquitetura | `04-1-fase1-topologia-l2.md`, `03-arquitetura.md` | 001, 002, 003 | 26/11/2026 – 20/12/2026 |
| E2 / INT-03 | M2 / M-INT | 4.2 Fase 2 (estado lógico, provisionamento) · 3 Arquitetura | `04-2-fase2-estado-logico.md`, `03-arquitetura.md` | 004, 005, 006 | 07/12/2026 – 10/01/2027 |
| E3 / F3-12 | M3 | 4.3 Fase 3 (multi-vendor) · atualizar 3 | `04-3-fase3-multivendor.md` | 007, 008 | 11/01 – 21/02/2027 |
| E4 / F4-07 | M4 | 4.4 Fase 4 (persistência, dashboard) · atualizar 3 | `04-4-fase4-persistencia-dashboard.md` | 009, 010 | 15/02 – 07/03/2027 |
| E5 / F5-07 | M5 | 4.5 Fase 5A (auditoria, What-If, tráfego) | `04-5-fase5a-what-if.md` | 011 | 01/03 – 21/03/2027 |
| E6 / F6-07 | M6 | 5 Testes e resultados · 7 Conclusões | `05-testes-resultados.md`, `07-conclusoes.md` | todos | 22/03 – 11/04/2027 |
| E7 / F7-06 | M7 | 6 Extensão: IA com MCP | `06-extensao-mcp.md` | 012 | 12/04 – 25/04/2027 |
| E8 / F8-01 | M8 | Revisão integral, resumo/abstract | todos | todos | 26/04 – 30/05/2027 |

## Estrutura do relatório
1. Introdução (problema, objetivos, contribuições, organização)
2. Estado da arte (Network Digital Twins, emulação GNS3/Containerlab, LLDP/descoberta, NetDevOps, MCP)
3. Arquitetura (componentes, fluxo recolha → normalização → diff → réplica, infraestrutura Proxmox/Tailscale)
4. Implementação (4.1 – 4.5 por fase)
5. Testes, validação e benchmarks
6. Extensão: IA com MCP (opcional)
7. Conclusões e trabalho futuro

Formato final: template do IPT (a confirmar em INT-01), convertido com `pandoc` na M8.
