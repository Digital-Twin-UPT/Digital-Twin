# Diário de Bordo — Network Digital Twin

Registo cronológico do desenvolvimento do projeto para acompanhamento contínuo e suporte à redação do relatório técnico final.

---

## 2026-11-26 — Preparação da Base, Segurança e Documentação Contínua

### O que foi feito
- **Estrutura base existente revista:** Modelos de topologia em Pydantic (`src/models.py`), leitura YAML (`src/parser.py`), validação estrutural (`src/validator.py`), testes unitários (`tests/`) e pipeline de CI no GitHub Actions (`.github/workflows/ci.yml`).
- **Segurança de credenciais:** Adicionadas regras ao `.gitignore` para ignorar ficheiros `.env` e criado o modelo `.env.example` com as variáveis de acesso ao switch EXOS e à API REST do GNS3.
- **Documentação contínua:** Criada a pasta `docs/` com este `devlog.md` e o diretório `docs/decisions/` para registos de decisões técnicas (ADRs).

### Ambiente e Laboratório Validado (Pré-requisitos)
- GNS3 local ativo com interface `virbr0` (`192.168.122.1/24`) e API REST v2 em `http://localhost:3080/v2`.
- Switches virtuais ExtremeXOS (EXOS-VM 33.1) acessíveis na VLAN `Mgmt` (ex.: `192.168.122.210`), com pedidos `POST /jsonrpc` validados previamente via Postman.

### Como foi testado
- Execução local da suite de testes e linter (`pytest` e `ruff check .`) para garantir integridade antes de iniciar o coletor dinâmico.

### Próximo passo
- Criar o primeiro script Python mínimo para substituir o Postman na recolha de dados do switch EXOS via `POST /jsonrpc`.

---

## 2026-11-26 (Parte 2) — Primeiros Scripts Python com a API REST do GNS3

### O que foi feito
- **Dependências HTTP e configuração local:** Adicionadas as bibliotecas `requests` e `python-dotenv` ao `requirements.txt` e `pyproject.toml`, e criado o ficheiro `.env` local (ignorado pelo Git) com `GNS3_BASE_URL`.
- **Validação de ligação (`scripts/gns3_hello.py`):** Implementado script mínimo que consulta `GET /v2/version` e `GET /v2/projects`.
- **Criação automática de nós (`scripts/gns3_create_switch.py`):** Implementado script que localiza um projeto e um template pelo nome e cria um switch via `POST /v2/projects/{project_id}/templates/{template_id}`.

### Como foi testado
- `python scripts/gns3_hello.py`: Ligação bem-sucedida ao servidor GNS3 local; detetados 3 projetos (2 fechados e `trial1` aberto).
- `python scripts/gns3_create_switch.py --project trial1`: Switch `EXOS-Twin-1` criado automaticamente a partir do template EXOS e visível na topologia do projeto `trial1`.
- Verificação de qualidade: `ruff check .`, `ruff format --check .` e `pytest -q` (14 testes) passaram sem erros.

### Próximo passo
- Compreender e estruturar o ciclo completo do Digital Twin (Recolha $\rightarrow$ Normalização/Diff $\rightarrow$ Replicação no GNS3) antes de ligar os scripts ao *polling* contínuo.

---

## 2026-11-26 (Parte 3) — Recolha JSON-RPC no EXOS e Normalização

### O que foi feito
- **Coletor EXOS (`scripts/exos_collect.py`):** Implementado script mínimo que autentica via Basic Auth em `POST http://<EXOS_HOST>/jsonrpc` e executa comandos CLI no switch EXOS-VM (`show ports no-refresh`, `show vlan`, `show lldp neighbors`).
  - *Descoberta técnica:* O método `cli` da API JSON-RPC do ExtremeXOS exige os parâmetros em formato de lista (`"params": [cmd]`) e não em objeto (`{"cmd": ...}`).
- **Amostras reais (`samples/`):** Extraídas respostas reais (`exos_ports.json` com 2675 linhas e `exos_lldp.json` com vizinho LLDP ativo na porta 1).
- **Normalizador (`src/exos_normalizer.py`):** Criadas as funções `normalize_exos_device` e `normalize_exos_lldp` para converter as respostas brutas do EXOS para os modelos comuns `Device`, `Interface` e `Link` (`src/models.py`).
- **Testes automatizados (`tests/test_exos_normalizer.py`):** Adicionados testes unitários sobre os ficheiros em `samples/` para validar a extração das 12 portas, estado ativo/inativo, VLAN e vizinho LLDP.

### Como foi testado
- Conectividade validada ao EXOS-VM via `NAT` (`virbr0`, `192.168.122.210`).
- `pytest -v` (incluindo os novos testes de normalização) e `ruff check .` / `ruff format --check .` executados com sucesso.

### Próximo passo
- Implementar a **Peça 5**: comparação de estado (*diff* entre dois *snapshots*) e ciclo de *polling* para sincronizar alterações no GNS3.

---

## 2026-11-26 (Parte 4) — Motor de Diff, Polling e Descoberta Automática (BFS Crawler)

### O que foi feito
- **Motor de comparação (`src/diff.py`):** Implementada a função `diff_topologies(previous, current)` com suporte a links bidirecionais (`A:1 <-> B:1` equivalente a `B:1 <-> A:1`), detetando switches adicionados/removidos, cabos adicionados/removidos e alterações de estado das portas (`UP <-> DOWN`).
- **Ciclo de Polling (`scripts/twin_poll.py`):** Criado script de monitorização contínua ao switch EXOS que deteta e imprime alterações em tempo real.
- **Descoberta Automática BFS (`src/crawler.py` e `scripts/twin_crawl.py`):** Implementado crawler em largura (*Breadth-First Search*) a partir de um único switch semente (`seed_ip`), com controlo de nós já visitados para evitar loops e tolerância a vizinhos inacessíveis.
- **Descoberta técnica EXOS (LLDP Management Address):** Identificado que no ExtremeXOS 33.1 o campo `nbrMgmtAddr` (quando `nbrMgmtAddrType == 1`, IPv4) vem codificado em bytes hexadecimais separados por `:` (ex.: `c0:a8:7a:d3` $\rightarrow$ `192.168.122.211`). Adicionado `parse_exos_mgmt_ip` em `src/exos_normalizer.py` e documentada a arquitetura na ADR 002 (`docs/decisions/002-descoberta-bfs-lldp.md`).
- **Testes automatizados (`tests/test_diff.py`, `tests/test_crawler.py`):** Adicionados 5 novos testes unitários (total de 21 testes a passar).

### Como foi testado
- `scripts/twin_poll.py --interval 5` validado ao vivo contra o EXOS-VM (`192.168.122.210`), detetando desligamento/religamento de cabos na porta 1.
- `scripts/twin_crawl.py` validado contra o EXOS-A (`192.168.122.210`), descobrindo automaticamente `EXOS-B` (`192.168.122.211`) e `EXOS-VM` via LLDP.
- `ruff check .`, `ruff format --check .` e `pytest -v` (21 passed) validados localmente.

### Próximo passo
- Ligar a porta `Mgmt` de todos os switches ao `NAT` (via `Ethernet switch` de gestão) para o crawler visitar toda a rede, e conectar os eventos de *diff* à criação/remoção automática de links na API do GNS3.

---

## 2026-11-26 (Parte 5) — Sincronização Ponta-a-Ponta com o GNS3 (`gns3_sync` + `twin_sync`)

### O que foi feito
- **Filtro de gestão (`src/exos_normalizer.py`):** Atualizado `normalize_exos_lldp` com `ignore_mgmt=True` para excluir ligações LLDP da porta `mgmt` (geradas pelo `Ethernet switch` central de gestão) e manter apenas links de dados.
- **Sincronizador GNS3 (`src/gns3_sync.py`):** Implementados `Gns3Client` e `sync_topology_to_gns3`, que criam nós em falta, estabelecem novos links (`POST /links`) e removem links inexistentes (`DELETE /links/{link_id}`), garantindo idempotência.
- **Script ponta-a-ponta (`scripts/twin_sync.py`):** Integração completa do crawler BFS (`src/crawler.py`) com a sincronização automática no GNS3 (suporta `--once` e ciclo contínuo `--interval`).
- **Testes automatizados (`tests/test_gns3_sync.py`):** Adicionado teste em memória para criação inicial, execução idempotente e remoção de links (total de 22 testes a passar).

### Como foi testado
- Validação em ambiente virtual com dois projetos simultâneos no servidor GNS3:
  - Projeto `trial1` a simular a rede física (`EXOS-A` em `192.168.122.210` e `EXOS-B` em `192.168.122.211`).
  - Projeto `digital_twin_replica` criado como réplica limpa.
- Execução de `python scripts/twin_sync.py --project digital_twin_replica --once`: criou automaticamente os 3 nós (`EXOS-A`, `EXOS-B`, `EXOS-VM`) e os 3 cabos de dados (`EXOS-A:1 <-> EXOS-B:1`, `EXOS-A:2 <-> EXOS-VM:1`, `EXOS-B:2 <-> EXOS-VM:2`).
- **Correções de robustez em teste ao vivo:**
  - Adicionada proteção em `scripts/twin_sync.py` para manter a réplica GNS3 intacta se o switch semente ficar temporariamente inacessível (`not topology.devices`).
  - Invertida a ordem em `src/gns3_sync.py` para remover links obsoletos antes de criar novos, evitando erro `409 Conflict` ao renomear switches (ex.: `EXOS-VM` $\rightarrow$ `EXOS-C`).
- `ruff check .`, `ruff format --check .` e `pytest -v` (22 passed) executados com sucesso.

### Próximo passo
- Evoluir para o **Marco 5 (Multi-Vendor)**: abstrair o coletor e normalizador por fabricante (Cisco IOS/RESTCONF/SSH e Juniper) mantendo o mesmo modelo comum e fluxo de sincronização.

---

## 2026-12-03 — Infraestrutura Dedicada no Proxmox (IPT) e Troubleshooting de Rede

### Contexto
Seguindo a recomendação do orientador para separar a máquina de recolha da máquina de emulação do Digital Twin, passámos a usufruir de um servidor dedicado disponível no laboratório do IPT com **Proxmox VE 9.2.2**, **64 GB de RAM** e **1.84 TB de armazenamento LVM-Thin**, de forma a alojar o servidor remoto do GNS3 e suportar simulações multi-vendor pesadas sem sobrecarregar o portátil de desenvolvimento.

### O que foi feito
- **Criação da VM `103 (gn3-twin-server)`:** Provisionada máquina virtual Ubuntu 26.04 LTS (`resolute`) com **32 GiB RAM**, **8 vCPUs (`Type: host`)**, **120 GiB de disco** e **OpenSSH Server**.
- **Validação de virtualização aninhada:** Confirmado `/dev/kvm` ativo dentro da VM (`crw-rw----+ root kvm`), garantindo aceleração KVM para as imagens QEMU (EXOS-VM, Cisco, Juniper) dentro do GNS3.
- **Conectividade local:** Acesso SSH validado em `digitaltwin@192.168.2.203` sobre a bridge `vmbr0` (mesma sub-rede do host Proxmox `192.168.2.253/24`).

### Troubleshooting de Conectividade Externa (Acesso à Internet na VM)
- **Sintoma:** Tanto a VM `103` (`192.168.2.203`) como o próprio host Proxmox (`192.168.2.253`) falhavam ao aceder à internet (`ping 8.8.8.8` e `ping 192.168.2.1` com `Destination Host Unreachable`).
- **Diagnóstico sistemático:**
  1. `ip neigh` no Proxmox revelou `192.168.2.1 FAILED` (nenhum router/gateway ativo a responder nesse endereço na `vmbr0`), estando apenas visíveis o portátil (`192.168.2.10`) e a VM (`192.168.2.203`).
  2. `ip -br link`, `/etc/network/interfaces` e `lspci` confirmaram o hardware de rede do servidor: 1 porta RJ45 (`Intel I219-V`, mapeada para `nic0`/`vmbr0`, `UP`) e 2 portas 10GbE SFP+ (`Intel 82599ES`, `vmbr1` em `DOWN`/`NO-CARRIER`).
  3. **Isolamento físico da falha:** Ligar o portátil diretamente ao cabo de uplink da rede da escola (cabo branco) atribui IP `/23` via DHCP com acesso à internet (`ping google.com` com sucesso). Ao interligar através do switch HP da bancada, o DHCP deixa de chegar (causado por segregação de VLAN no switch ou proteções *Port Security*/*BPDU Guard* na tomada da rede académica).
  4. **Causa ao ligar o cabo branco direto à `nic0`:** O link físico subiu (`LOWER_UP`), mas a `vmbr0` mantinha IP estático `192.168.2.253/24` sem cliente DHCP.
- **Solução definida:** Ligar o cabo de uplink diretamente à `nic0` (`vmbr0`) e configurar `dhcp4: true` em conjunto com `192.168.2.203/24` no Netplan da VM `103`, permitindo obter um IP `/23` com saída externa sem alterar a gestão estática do Proxmox.

### Próximo passo
- Aplicar `dhcp4: true` na VM `103`, instalar `gns3-server` v2.2 (`remote-install.sh --with-iou`) + Tailscale para acesso remoto e apontar `GNS3_BASE_URL` no `.env` para o servidor Proxmox.

---

## 2026-12-04 / 2026-12-05 — Fase 1 Concluída: Switches Físicos X460-24t + Proxmox via Tailscale (Demonstrado ao Orientador)

### O que foi feito
- **Servidor GNS3 Remoto operacional no Proxmox:** Concluída a instalação do `gns3-server` v2.2.61 na VM `103 (twinkerbell)` com acesso remoto cifrado via **Tailscale** (`100.92.252.103:3080`).
  - Corrigidas permissões de `/etc/gns3` para o utilizador `digitaltwin` (permitindo escrita em `gns3_controller.conf`).
  - Efetuado upload da imagem `EXOS-VM_33.1.1.31.qcow2` (228 MB) e registado o template `EXOS-VM-33.1` (1024 MB RAM, 1 vCPU, KVM, 13 portas) via API REST v2.
  - Resolvido bug clássico do driver `e1000e` na placa `Intel I219-V` do Proxmox (`NETDEV WATCHDOG: transmit queue 0 timed out`) desativando hardware offloading (`ethtool -K nic0 tso off gso off gro off tx off rx off`).
- **Integração com Switches Físicos ExtremeXOS (X460-24t, v16.1.3.6):**
  - Configurados 2 switches Layer 3 físicos na bancada em gestão *In-Band* na VLAN `Default` (`10.0.0.1/24` e `10.0.0.2/24`, após `disable dhcp vlan Default` e `unconfigure vlan Mgmt ipaddress`) com `enable web http`, `configure lldp ports all advertise system-name` e `management-address`.
- **Otimização de Latência e Layout no Código (`src/crawler.py`, `src/gns3_sync.py`, `scripts/twin_sync.py`):**
  - **Benchmarks reais medidos no X460-24t físico:** `show lldp neighbors` devolveu **969 bytes em 3.30 s**, enquanto `show ports no-refresh` devolveu **143 997 bytes em 9.36 s** (causando falsos *read timeouts* a 10 s).
  - Ajustado `timeout=(5, 25)` no JSON-RPC e introduzido modo rápido (`include_ports=False` por defeito no `twin_sync.py`, com flag `--with-ports` opcional).
  - Adicionado layout circular/poligonal (`radius=220`, `update_node_position`) e limpeza automática de nós órfãos (`delete_node`) em `src/gns3_sync.py`.

### Como foi testado (Marco Validado)
- **Demonstração ao vivo ao orientador:** Fluxo completo funcional — 2 switches físicos **ExtremeXOS X460-24t** na bancada $\rightarrow$ `scripts/twin_sync.py` no portátil Fedora $\rightarrow$ Túnel **Tailscale** $\rightarrow$ Projeto `digital_twin_proxmox` no servidor **Proxmox (64 GB RAM)**, detetando remoção e religamento físico de cabos em tempo real na Web UI do GNS3.
- `ruff check .`, `ruff format --check .` e `pytest -q` (22 passed) validados localmente.

### Próximo passo (Início da Fase 2)
- **Fase 2 — Replicação de Estado Lógico e Provisionamento Automático:** Estender o modelo em `src/models.py` (`Vlan`, `Route`, endpoints `HOST` via FDB/ARP), recolher VLANs/FDB/rotas dos switches e arrancar/configurar automaticamente os nós dentro da réplica no GNS3.

---

## 2026-12-06 — F1-07 Proteção da main, templates e skills de commit/PR

### O que foi feito
- Adicionado o `CLAUDE.md` com as regras do repositório (git, processo, qualidade, segurança, idioma).
- Criados o `.gitmessage`, o `.github/pull_request_template.md` e os templates de issue (`bug`, `spike`, `task`).
- Criadas seis skills em `.claude/skills/` (`commit`, `pull-request`, `definir-criterios`, `registar-devlog`, `escrever-relatorio`, `revisao-semanal`).
- Adicionado o planeamento (`planeamento.md`, `sprints.md`, `definition-of-done.md`) e o guia `docs/git-workflow.md`.
- Adicionados o `scripts/github/bootstrap_github.py`, o `issues.json` e o `ruleset-main.json` (ruleset da `main`).

### Como foi testado
- `pytest -q` (22 passed) · `ruff check .` ok · `ruff format --check .` ok
- Ruleset da `main` testado manualmente.
- As skills `commit` e `pull-request` ainda não foram usadas.

### Critérios de aceitação
- [x] `git push origin main` rejeitado
- [x] PR sem aprovação ou com CI vermelho não faz merge
- [x] aprovação invalidada por commit novo
- [ ] skills ativam-se com "faz commit" / "abre o PR" (pendente: ainda não foram usadas)
- [x] Progresso documentado em `docs/devlog.md`

### Próximo passo
- Iniciar a Fase 2 (replicação de estado lógico e provisionamento automático).
- Validar a ativação das skills `commit` e `pull-request` no primeiro ticket da fase.

Ticket: #17 · Commits: `1d33e2b`

---

## 2026-12-26 — F2-S1 [SPIKE] Estratégia de provisionamento de configuração nos nós GNS3 (Draft)

### O que foi feito
- Elaborado o **ADR 004** (`docs/decisions/004-estrategia-provisionamento-gns3.md`, estado `Proposto`) comparando consola Telnet do GNS3, SSH (Netmiko/Paramiko) e injeção de `startup-config` em disco `.qcow2`.
- Proposta a utilização da **consola Telnet exposta pela API REST v2 do GNS3** com máquina de estados determinística para deteção de "pronto" (`login:` → `admin` → `#`) e provisionamento idempotente via CLI (`disable clipaging` + comandos Jinja2).
- Implementada a prova de conceito isolada em `spikes/F2-S1/poc_provision_exos.py` (fora de `src/`, compatível com Python 3.10–3.14 sobre `socket` TCP com filtragem de bytes Telnet IAC), pronta a arrancar um `EXOS-VM` num projeto GNS3 de teste, medir os tempos de boot e injetar/verificar 1 VLAN de teste (`TwinTest`, tag `100`).
- Listados os tickets de seguimento (`#30` `F2-08`, `#31` `F2-09`, `#32` `F2-10`) para revisão no `#22` (`F2-R1`).

### Como foi testado
- `ruff check .`, `ruff format --check .` e `python -m py_compile spikes/F2-S1/poc_provision_exos.py` validados localmente.
- Execução da PoC contra um `EXOS-VM` real no GNS3 e medição dos tempos de boot **pendentes** do regresso ao laboratório/servidor Proxmox em janeiro (PR aberto como **Draft** com `Refs #19`).

### Critérios de aceitação
- [x] ADR 004 com opção escolhida (estado `Proposto`)
- [ ] PoC (1 VLAN injetada num EXOS-VM) — script criado em `spikes/F2-S1/poc_provision_exos.py`, execução pendente em janeiro
- [ ] tempos medidos — tabela pronta no ADR 004 para preencher após execução da PoC
- [x] Progresso documentado em `docs/devlog.md`

### Próximo passo
- Em janeiro (com o servidor Proxmox/GNS3 ligado), criar um projeto GNS3 de teste (`poc_f2_s1`), correr `python spikes/F2-S1/poc_provision_exos.py --project poc_f2_s1`, registar os tempos medidos na tabela do ADR 004 e marcar o PR como *Ready for Review*.

Ticket: #19
