# ADR 006: Representação de Hosts Finais (PCs e Servidores) na Réplica GNS3

- **Data:** 2026-12-26
- **Estado:** Proposto
- **Ticket:** `#21` (`F2-S3`)

## Contexto

Os equipamentos de infraestrutura (switches e routers) descobrem-se mutuamente via LLDP (`ADR 002`), mas os equipamentos terminais (*hosts* finais — PCs, servidores, impressoras ou pontos de acesso) raramente anunciam LLDP e não possuem API de gestão acessível ao crawler. Para os identificar, a Fase 2 (`F2-04`) cruza a tabela **FDB** (MAC → porta e VLAN) com a tabela **ARP** (MAC → endereço IPv4) nos switches recolhidos.

Uma vez inferidos os hosts no modelo (`Device(device_type=DeviceType.HOST)`), é necessário decidir **como os representar e emular dentro do projeto GNS3** tendo em conta:
1. Os recursos do servidor remoto no Proxmox (VM `103`, **32 GiB RAM**, **8 vCPUs `[host]`**, GNS3 Server `2.2.61` com suporte nativo a QEMU/KVM, VPCS e Docker);
2. Os requisitos da **Fase 2 (`F2-11`)**: criar hosts ligados à porta certa e validar `ping` ao *gateway* dentro da réplica;
3. Os requisitos da **Fase 5A (`F5-03` e `F5-05`)**: validação automatizada de alcance (*reachability*) e **injeção de tráfego TCP/UDP com `iperf3`** entre hosts da réplica.

Este *spike* responde às seguintes questões:
1. Qual o tipo de nó GNS3 mais adequado para emular hosts finais na réplica (VPCS, Docker Alpine + `iperf3`, VM Linux ou não representar)?
2. Como evitar explosão de nós em portas com múltiplos endereços MAC (uplinks, hubs, servidores com VMs ou APs Wi-Fi)?
3. Como configurar automaticamente IP e *default gateway* em cada host criado na réplica?

## Opções Consideradas

| Critério | Opção A: VPCS (nativo GNS3) | Opção B: Contentor Docker (Alpine + `iperf3`) | Opção C: VM Linux (QEMU/KVM) | Opção D: Não representar hosts |
|---|---|---|---|---|
| **RAM por nó** | ~10–15 MB | ~20–40 MB | 512 MB–1024 MB | 0 MB |
| **Tempo de arranque** | < 1 s | ~1–2 s | 20–40 s | N/A |
| **Suporte a `ping` / `traceroute`** | Sim | Sim | Sim | Não |
| **Suporte a `iperf3` (Fase 5A `F5-05`)** | **Não** | **Sim** (nativo) | Sim | Não |
| **Pilha TCP/IP real (`curl`, `ip route`, `arping`)** | Não (pilha mínima simulada) | Sim (kernel Linux partilhado) | Sim | Não |
| **Configuração automatizável** | Consola Telnet (`ip <ip/mask> <gw>`) | `/etc/network/interfaces` via GNS3 API ou consola (`ip addr` / `ip route`) | Cloud-init / consola (complexo) | N/A |
| **Dependência de infraestrutura** | Nenhuma (built-in no GNS3) | Docker instalado no servidor GNS3 (já disponível na VM Proxmox) | Imagem `.qcow2` pesada | Nenhuma |

### Análise detalhada
- **Opção A (VPCS):** Excelente para prototipagem ultra-leve de ICMP (`ping`), mas é um beco sem saída arquitetural porque **não executa `iperf3` nem sessões TCP/UDP reais**, obrigando a reescrever o aprovisionamento de hosts na Fase 5A (`F5-05`).
- **Opção B (Docker Alpine + `iperf3`):** Combina pegada quase tão leve quanto o VPCS (~30 MB RAM, arranque em ~1–2 s) com uma pilha de rede Linux completa e ferramentas de teste (`iperf3`, `iproute2`, `iputils`, `curl`, `tcpdump`). Escala confortavelmente para dezenas de hosts em paralelo com múltiplos `EXOS-VM` (1024 MB cada) na VM de 32 GiB RAM do Proxmox.
- **Opção C (VM Linux QEMU/KVM):** Desproporcionalmente pesada em RAM, CPU e tempo de arranque; 10 hosts consumiriam tanto como 5–10 switches `EXOS-VM`.
- **Opção D (Não representar hosts):** Inviabiliza testes de conectividade *end-to-end* na Fase 2 (`F2-11`), validação de alcance (`F5-03`) e cenários de tráfego/falha (`F5-05`) sem intervenção manual no GNS3.

## Decisão Proposta

Adotar a **Opção B (Contentores Docker leves baseados em Alpine Linux com `iperf3` e `iproute2`)** como representação padrão dos hosts finais na réplica GNS3 remota, mantendo **VPCS como *fallback* configurável** (`--host-template`) para ambientes locais de desenvolvimento sem Docker.

### 1. Imagem e template Docker na réplica (`alpine-nettools`)
- Criar uma imagem Docker mínima (ou utilizar imagem leve com `iproute2`, `iputils`, `iperf3`, `curl`, `busybox-extras`) e registá-la como template Docker no servidor GNS3 do Proxmox (ex.: `DigitalTwin-Host-Alpine`), com 1 adaptador `eth0`.
- Exemplo de `Dockerfile` mínimo (a versionar no ticket `F2-11`):
  ```dockerfile
  FROM alpine:3.20
  RUN apk add --no-cache iproute2 iputils iperf3 curl
  CMD ["/bin/sh"]
  ```

### 2. Regras de inferência e contenção de escala (FDB + ARP → Hosts)
Para impedir a criação de falsos hosts ou a explosão de contentores em topologias reais de campus:
1. **Exclusão de uplinks inter-switch:** Qualquer porta onde exista um vizinho LLDP conhecido (`Link` entre equipamentos de rede) é excluída da inferência de hosts.
2. **Exclusão de gestão/CPU:** Entradas FDB associadas à porta `CPU`, ao MAC do próprio switch ou à VLAN `Mgmt` são ignoradas.
3. **Cruzamento FDB + ARP:** Um host só é promovido a `Device(device_type=DeviceType.HOST)` com IP quando o seu MAC na FDB encontra correspondência na tabela ARP (do próprio switch L3 ou do *gateway* da mesma VLAN). MACs sem entrada ARP são registados em log de diagnóstico e não criam nós por defeito (comportamento ajustável por flag).
4. **Limite por porta de acesso (`max_hosts_per_port`):** Por defeito, `max_hosts_per_port = 1` na Fase 2. Se uma porta de acesso apresentar vários MACs ativos (ex.: AP Wi-Fi, *hypervisor* ou *mini-switch* não gerido), o sistema cria um host representativo (ou salta com aviso explícito), evitando tentar ligar múltiplos cabos à mesma porta única do GNS3 (o que geraria `409 Conflict` na API do GNS3). Em fases futuras, pode introduzir-se um nó `Ethernet switch` intermédio caso seja necessário emular múltiplos hosts por porta.

### 3. Configuração automática de rede nos hosts (`F2-11`)
- Cada nó Docker recebe o IPv4/máscara inferido da sub-rede da respetiva VLAN (`Vlan.ip_address`) e define como *default gateway* o IP da SVI dessa VLAN.
- A configuração é aplicada de forma determinística via ficheiro de arranque de rede do contentor no GNS3 (`PUT /v2/projects/{id}/nodes/{node_id}/files/etc/network/interfaces` antes do `start`) ou via comandos `ip addr add` / `ip route replace default via <gw>` na consola do contentor após arranque.
- No modo *fallback* VPCS, a configuração aplica-se via consola Telnet (`ip <ip>/<prefix> <gw>`).

## Consequências

### Positivas
- Uma única arquitetura de hosts serve simultaneamente a **Fase 2** (`F2-11`: `ping` ao gateway) e a **Fase 5A** (`F5-03`: *reachability* e `F5-05`: injeção de tráfego com `iperf3`), evitando retrabalho.
- Consumo muito reduzido de recursos no Proxmox (~30 MB RAM por host permite dezenas de hosts junto a vários switches EXOS-VM dentro dos 32 GiB RAM da VM `103`).
- A regra de exclusão de portas LLDP e o limite `max_hosts_per_port` protegem a réplica contra erros `409 Conflict` na API do GNS3 e contra explosão de contentores em portas de acesso partilhadas.
- O *fallback* VPCS garante que qualquer membro da equipa pode testar localmente mesmo sem *daemon* Docker ativo no GNS3 local.

### Negativas / Cuidados
- Exige um passo único de preparação operacional no servidor Proxmox em janeiro: construir/importar a imagem `digitaltwin-host-alpine` no Docker da VM `103` e registar o respetivo template na API REST do GNS3.
- Hosts silenciosos na rede real (sem entrada ativa na cache ARP no momento do crawl) não terão IP inferido automaticamente — limitação inerente à recolha passiva via FDB/ARP que deve ser documentada no relatório técnico.
- Caso um switch seja puramente L2 (sem tabela ARP própria), a resolução MAC → IP depende de cruzar a sua FDB com a tabela ARP recolhida no switch L3 / router *gateway* da mesma VLAN (a implementar em `F2-04`).

## Evidência

- Modelo `DeviceType.HOST` já previsto em [`src/models.py`](../../src/models.py) e exemplificado em [`topologies/campus_network.yaml`](../../topologies/campus_network.yaml) (`srv-digitaltwin`).
- Capacidade do servidor Proxmox e GNS3 Server `2.2.61` documentada em [`docs/devlog.md`](../devlog.md) (entrada `2026-12-03` e `2026-12-04 / 2026-12-05`).
- Requisitos futuros de tráfego com `iperf3` e *reachability* definidos em [`docs/planeamento/planeamento.md`](../planeamento/planeamento.md) (Fase 5A: `F5-03`, `F5-05`).
- Documentação oficial do GNS3 sobre contentores Docker e API de ficheiros de nós: GNS3 Documentation — *Docker support in GNS3* e *GNS3 REST API v2 (`/nodes/{node_id}/files/{path}`)*.

## Tickets de Seguimento Propostos

Os tickets abaixo alinham com o planeamento existente e alimentam a revisão `#22` (`F2-R1`):

| Ticket | Título proposto | Estimativa | Notas / Ajustes decorrentes deste ADR |
|---|---|---|---|
| `#26` (`F2-04`) | Normalizador FDB + ARP e inferência de hosts finais | 9 h | Implementar cruzamento FDB + ARP (incluindo lookup de ARP no switch L3/gateway da mesma VLAN), exclusão de portas LLDP/CPU e limite configurável `max_hosts_per_port=1` |
| `#33` (`F2-11`) | Criar hosts finais na réplica | 6 h | Incluir `Dockerfile` mínimo Alpine + `iperf3`, registo do template `DigitalTwin-Host-Alpine` no GNS3 do Proxmox, seleção de template por `DeviceType` em `src/gns3_sync.py` (com fallback VPCS) e configuração automática de IP + *default gateway* |
| Fase 5A (`F5-05`) | Injeção de tráfego com `iperf3` | (já planeado em M5) | Beneficia diretamente da imagem `DigitalTwin-Host-Alpine` definida neste ADR, sem necessidade de substituir nós VPCS |
