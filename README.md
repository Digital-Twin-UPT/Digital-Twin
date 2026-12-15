# Digital Twin de Infraestruturas de Rede: Emulação e Validação de Ambientes Físicos Corporativos

[![CI Pipeline - Digital Twin](https://github.com/Digital-Twin-UPT/Digital-Twin/actions/workflows/ci.yml/badge.svg)](https://github.com/Digital-Twin-UPT/Digital-Twin/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![GNS3](https://img.shields.io/badge/GNS3-REST%20API%20v2-007ACC)
![Proxmox](https://img.shields.io/badge/Proxmox%20VE-Remote%20Lab-E57000?logo=proxmox&logoColor=white)

**Instituição:** Instituto Politécnico de Tomar (IPT)  
**Curso:** Licenciatura em Engenharia Informática (3.º Ano)  
**Unidade Curricular:** Projeto Final  
**Ano Letivo:** 2026/2027  
**Autores:** [Sparda120](https://github.com/Sparda120) & [ArthurSimoesFerreira](https://github.com/ArthurSimoesFerreira)

---

## 📌 Descrição do Projeto

A gestão, manutenção e expansão de infraestruturas de redes corporativas tradicionais exige testes rigorosos antes da implementação em produção. Alterações em topologias, VLANs, protocolos de encaminhamento dinâmico (*routing*) ou regras de segurança diretamente nos equipamentos físicos acarretam riscos elevados de interrupção de serviço crítico.

Este projeto desenvolve um **Network Digital Twin** em Python para infraestruturas multi-vendor (atualmente operacional com **ExtremeXOS**, com suporte planeado para **Cisco** e **Juniper**), permitindo:
- **Descoberta automática** da topologia física real a partir de um único equipamento inicial (*seed*) via **LLDP + BFS**;
- **Normalização** das respostas proprietárias dos equipamentos para um modelo de dados comum (**Pydantic**);
- **Espelhamento e sincronização em tempo real** da topologia num servidor **GNS3 remoto** (alojado em **Proxmox VE** via túnel **Tailscale**);
- **Validação preditiva e auditoria** de alterações (*What-If*) na réplica antes de aplicar mudanças na rede física.

---

## 🧭 Arquitetura Atual

```mermaid
flowchart LR
    A["Switches Físicos / Lab<br/>(ExtremeXOS X460-24t · EXOS-VM)"] -->|"HTTP POST /jsonrpc<br/>(LLDP · Portas)"| B["Controlador Python<br/>Crawler BFS · Normalizador · Diff"]
    B -->|"API REST v2<br/>(Tailscale / HTTP :3080)"| C["Servidor GNS3 Remoto<br/>(VM Ubuntu · Proxmox VE)"]
```

1. **Recolha & Descoberta (`src/crawler.py`):** Pesquisa em largura (**BFS**) via `POST /jsonrpc` a partir de `EXOS_HOST`, descodificando o `nbrMgmtAddr` hexadecimal do LLDP e evitando ciclos com `visited_ips`.
2. **Normalização & Validação (`src/exos_normalizer.py`, `src/models.py`, `src/validator.py`):** Conversão para schemas comuns (`Device`, `Interface`, `Link`, `Topology`), filtragem de gestão (`mgmt`) e deduplicação bidirecional de links.
3. **Comparação & Sincronização (`src/diff.py`, `src/gns3_sync.py`):** Deteção de alterações e atualização idempotente do projeto no GNS3 (layout circular, remoção prévia de links obsoletos e limpeza de nós órfãos).

---

## 📂 Estrutura do Repositório

- `src/`: Módulos principais (`models.py`, `parser.py`, `validator.py`, `exos_normalizer.py`, `crawler.py`, `diff.py`, `gns3_sync.py`).
- `scripts/`: Scripts executáveis de operação e teste (`twin_sync.py`, `twin_crawl.py`, `twin_poll.py`, `exos_collect.py`, `gns3_hello.py`, `gns3_create_switch.py`, `gns3_link_switches.py`).
- `tests/`: Suite de testes unitários em `pytest` com *fixtures* reais e *mocks* em memória (22 testes).
- `samples/`: Respostas JSON-RPC reais capturadas de equipamentos ExtremeXOS para testes offline no CI.
- `topologies/`: Topologias declarativas em YAML (ex.: `campus_network.yaml`).
- `docs/`: Documentação contínua — [devlog.md](docs/devlog.md), ADRs em [docs/decisions/](docs/decisions/), [planeamento](docs/planeamento/planeamento.md), [git-workflow.md](docs/git-workflow.md) e atas em [reunioes.md](docs/reunioes.md).

---

## 🚀 Configuração e Execução

### 1. Instalar dependências
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

### 2. Configurar variáveis de ambiente
```bash
cp .env.example .env
# Editar .env com EXOS_HOST, EXOS_USER, EXOS_PASSWORD e GNS3_BASE_URL
```

### 3. Comandos principais
```bash
# Testar ligação ao servidor GNS3 (local ou remoto via Tailscale)
python scripts/gns3_hello.py

# Descobrir topologia automaticamente (BFS) a partir do switch inicial
python scripts/twin_crawl.py

# Sincronizar topologia real com o projeto GNS3 em tempo real
python scripts/twin_sync.py --project digital_twin_proxmox --seed-name SW-1 --interval 5

# Correr verificações de qualidade e testes unitários
ruff check . && ruff format --check . && pytest -v
```

---

## 🗺️ Fases de Desenvolvimento

- **Fase 1 — Base, Topologia L2, Switches Físicos X460 & GNS3 Remoto (Proxmox + Tailscale):** ✅ Concluída
- **Fase 2 — Estado Lógico (VLANs, FDB/ARP, Rotas) & Provisionamento Automático no GNS3:** 🚧 Em curso
- **Fase 3 — Arquitetura Multi-Vendor (Cisco IOS/IOS-XE e Juniper Junos):** 📋 Planeada
- **Fase 4 — Persistência Histórica, Observabilidade & Painel Web:** 📋 Planeada
- **Fase 5 — Auditoria, Testes *What-If*, *Commit* Controlado & Servidor MCP:** 📋 Planeada
- **Fase 6 — Validação Experimental no IPT, Benchmarks & Relatório Final:** 📋 Planeada
