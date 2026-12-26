# ADR 004: Estratégia de Provisionamento de Configuração nos Nós GNS3

- **Data:** 2026-12-26
- **Estado:** Proposto *(medições de boot pendentes da execução da PoC em `EXOS-VM` no GNS3)*
- **Ticket:** `#19` (`F2-S1`)

## Contexto

Na Fase 1, o `src/gns3_sync.py` cria os nós virtuais (`EXOS-VM-33.1`) e liga os cabos no projeto GNS3 remoto (Proxmox via Tailscale), mas os nós ficam **desligados (`stopped`) e sem qualquer configuração lógica** (sem `sysName`, sem VLANs, sem IPs, sem rotas).

Na Fase 2 (`F2-08`, `F2-09`, `F2-10`), o Digital Twin tem de:
1. Arrancar automaticamente cada nó criado na réplica (`POST /v2/projects/{id}/nodes/{node_id}/start`);
2. Detetar de forma determinística quando o sistema operativo do equipamento (inicialmente `EXOS-VM 33.1`, futuramente Cisco IOS/IOSv e Juniper vJunos) terminou o *boot* e está pronto a receber comandos;
3. Injetar a configuração equivalente ao equipamento físico de forma **idempotente** (uma segunda execução de `twin_sync --provision` não pode falhar nem corromper o estado);
4. Funcionar sobre um nó **recém-criado ("de fábrica")**, que ainda não tem endereço IP de gestão, nem porta `Mgmt` ligada a um nó `NAT`, nem servidor SSH ativo.

Este *spike* responde às seguintes questões:
1. Qual o canal mais adequado para provisionar nós recém-criados no GNS3: consola Telnet do GNS3, SSH (Netmiko/Paramiko) ou injeção de `startup-config` em disco?
2. Como detetar de forma fiável que um `EXOS-VM` terminou o arranque ("pronto") sem usar `sleep()` cegos?
3. Quais os tempos reais de arranque e injeção de configuração de um `EXOS-VM` no GNS3?

## Opções Consideradas

| Critério | Opção A: Consola Telnet do GNS3 | Opção B: SSH (Netmiko / Paramiko) | Opção C: Injeção de `startup-config` / imagem `.qcow2` |
|---|---|---|---|
| **Funciona em nó recém-criado (sem IP nem `NAT`)?** | **Sim** (porta TCP de consola exposta automaticamente pelo GNS3) | **Não** (problema "ovo e galinha": exige IP, `NAT`/rede `Mgmt` e `enable ssh2` prévios) | Parcial (depende do suporte do *appliance*) |
| **Suporte para `EXOS-VM` (QEMU `.qcow2`)** | **Total** (porta série virtual via Telnet, ex.: `<gns3-host>:5000`) | Apenas *após* bootstrap inicial | **Complexo/frágil** (EXOS guarda config em `/config/primary.cfg` dentro do disco QEMU, não via `/files/` da API como Dynamips/IOU) |
| **Portabilidade multi-vendor (Fase 3: EXOS, Cisco, Juniper)** | **Elevada** (todos os nós GNS3 — QEMU, IOU, Dynamips, VPCS, Docker — expõem consola TCP) | Requer bootstrap distinto por vendor | **Baixa** (cada vendor/emulador usa formato e mecanismo de ficheiros diferente) |
| **Deteção de erros por comando** | **Sim** (lê a resposta CLI imediata após cada linha) | Sim | Não (erros só aparecem no boot seguinte) |
| **Velocidade para grandes configs** | Moderada (linha a linha pela consola série) | Rápida | Muito rápida no arranque |

### Análise detalhada
- **Opção A (Consola Telnet do GNS3):** Cada nó criado pela API REST v2 do GNS3 devolve imediatamente o campo `console` (ex.: `5000`, `5002`) com `console_type: "telnet"`. O controlador liga-se diretamente a `<host-gns3>:<console_port>` (usando o *hostname* de `GNS3_BASE_URL`, pois o GNS3 devolve frequentemente `console_host: "0.0.0.0"`). Elimina por completo a necessidade de criar uma rede `Mgmt`/`NAT` artificial em todos os projetos da réplica, funciona em nós recém-criados e aplica-se de forma uniforme a EXOS, Cisco IOS e Juniper na Fase 3.
  - *Nota técnica sobre Python 3.13+:* O módulo `telnetlib` foi removido da biblioteca padrão no Python 3.13. A camada de consola deve usar `socket` TCP puro com remoção de sequências Telnet IAC (`0xFF`) ou uma biblioteca mantida (ex.: `netmiko` com `device_type="extreme_exos_telnet"` / `pexpect` ou `telnetlib3`). Um cliente leve sobre `socket` TCP (validado na PoC) tem zero dependências externas e facilita testes unitários com mocks/sockets falsos.
- **Opção B (SSH via Netmiko):** Inviável como método único de bootstrap porque um `EXOS-VM` acabado de criar não tem interface `Mgmt` ligada à rede de gestão nem licença/serviço SSH configurado. Pode, contudo, ser usado opcionalmente em fases avançadas *depois* do bootstrap inicial, se algum cenário exigir transferência de configurações muito extensas.
- **Opção C (Injeção de `startup-config` em disco):** A API do GNS3 suporta escrita de ficheiros para VPCS/Docker/IOU, mas em nós QEMU como `EXOS-VM` a configuração reside dentro da partição interna do disco `.qcow2`. Montar discos `.qcow2` (`libguestfs`/`nbd`) exigiria privilégios no servidor Proxmox fora da API REST do GNS3, quebrando o isolamento cliente-servidor via Tailscale.

## Decisão Proposta

Adotar a **Opção A (Consola Telnet exposta pela API REST v2 do GNS3)** como mecanismo padrão de arranque e provisionamento dos nós da réplica.

### 1. Máquina de estados para deteção de "pronto" (`F2-08`)
Em vez de tempos de espera fixos (`sleep`), o arranque usa uma máquina de estados determinística sobre o *stream* da consola TCP com *timeout* global configurável (sugestão inicial: `180 s`, a afinar após medição real):

1. **Arranque via API:** `POST /v2/projects/{project_id}/nodes/{node_id}/start` e verificação de `status == "started"`.
2. **Ligação TCP à consola:** Ligar a `(gns3_host, node["console"])` com *retries* curtos (1 s) até o GNS3 abrir o socket da porta série.
3. **Espera pelo prompt de autenticação (`login:`):** Ler *stream* incrementalmente; a cada 5 s sem atividade, enviar `\r\n` para provocar o reenvio do prompt (caso o `login:` já tenha sido impresso antes da ligação).
4. **Autenticação e prompts iniciais do EXOS-VM:**
   - Ao detetar `login:`, enviar `admin\r\n`.
   - Ao detetar `password:`, enviar `\r\n` (password vazia por defeito na imagem `EXOS-VM 33.1`).
   - Se o EXOS-VM no primeiro arranque apresentar o assistente interativo ou paginação (`Press <SPACE> to continue`, `[y/N]`, `Do you want to`), responder de forma segura (`q` ou `\r\n`) até estabilizar no prompt CLI `# `.
5. **Nó "pronto":** Confirmado ao detetar o padrão de prompt operacional (`r"[\w.-]+\.\d+\s*#\s*$"` ou `# ` após `disable clipaging`).

### 2. Provisionamento idempotente (`F2-09` e `F2-10`)
- Executar sempre `disable clipaging` no início da sessão para impedir bloqueios por paginação.
- Enviar os comandos gerados por Jinja2 (`F2-09`) linha a linha, aguardando o retorno do prompt `#` após cada comando e registando avisos caso o switch devolva `Error:` ou `Invalid`.
- Garantir idempotência tratando erros benignos de reexecução (ex.: `VLAN ... already exists` ou comparando o estado já existente antes de reenviar comandos) e terminando com `save configuration` (confirmando `y` quando pedido) para persistir o estado entre reinícios do projeto GNS3.

### 3. Medições de tempos na PoC (`spikes/F2-S1/poc_provision_exos.py`)

A prova de conceito está implementada em [`spikes/F2-S1/poc_provision_exos.py`](../../spikes/F2-S1/poc_provision_exos.py) (fora de `src/`, conforme a DoD de Spike §2.2). Cria ou reutiliza um nó `EXOS-VM` num **projeto GNS3 de teste**, arranca-o, mede cada fase até ao prompt operacional, injeta uma VLAN de teste (`TwinTest`, tag `100`), valida o resultado com `show vlan "TwinTest"` e imprime as métricas.

| Métrica | Valor medido (EXOS-VM 33.1 no Proxmox) | Notas |
|---|---|---|
| Arranque API (`POST /start`) | `[A medir em janeiro com PoC]` | Tempo da chamada REST até `status=started` |
| Boot até `login:` | `[A medir em janeiro com PoC]` | Referência para definir *timeout* padrão do `F2-08` |
| Login até prompt `#` | `[A medir em janeiro com PoC]` | Inclui eventual assistente de 1.º arranque |
| Injeção de 1 VLAN + verificação (`show vlan`) | `[A medir em janeiro com PoC]` | `disable clipaging` + `create vlan` + `tag` + `show vlan` |
| **Tempo total (1 nó)** | `[A medir em janeiro com PoC]` | Base para estimar paralelismo em topologias com N nós |

> **Nota de estado:** Este PR permanece em **Draft** (`Refs #19`) até à execução da PoC contra o servidor GNS3 (prevista para o regresso ao laboratório em janeiro) e preenchimento da tabela de tempos acima.

## Consequências

### Positivas
- Zero dependência de rede `Mgmt`/`NAT` ou IP prévio dentro da réplica GNS3 para configurar nós recém-criados.
- Estratégia uniforme para a Fase 3 (multi-vendor): basta parametrizar padrões de prompt/login e gerador Jinja2 por fabricante (EXOS, Cisco IOS, Juniper).
- Deteção determinística de "pronto" elimina `sleep()` frágeis e permite paralelizar o arranque de vários switches no futuro (`concurrent.futures` / `asyncio`).
- O cliente de consola sobre `socket` TCP é compatível com Python 3.10–3.14 (sem depender do módulo removido `telnetlib`) e facilmente testável com mocks no CI.

### Negativas / Cuidados
- Apenas um cliente pode interagir confortavelmente com a consola Telnet de um nó em simultâneo (se o utilizador abrir a consola na Web UI do GNS3 durante o provisionamento, os caracteres podem misturar-se). O log deve avisar quando o provisionamento está ativo.
- Se `GNS3_BASE_URL` apontar para o servidor remoto via Tailscale, as portas TCP de consola (`5000–5999`) têm de estar acessíveis no mesmo host (já validado na Fase 1, onde a Web UI abriu `telnet://<tailscale-ip>:5000`).
- Em topologias com muitos nós (ex.: 10+ switches EXOS-VM), o arranque sequencial seria lento; o `F2-08` e `F2-10` deverão suportar arranque/provisionamento concorrente limitado (ex.: *pool* de 2–4 nós em simultâneo para não saturar a CPU da VM Proxmox durante o boot).

## Evidência

- Cliente GNS3 atual inspecionado em [`src/gns3_sync.py`](../../src/gns3_sync.py) (endpoints `/projects`, `/templates`, `/nodes`, `/links`).
- Portas de consola Telnet confirmadas em funcionamento sobre Tailscale na demonstração da Fase 1 (`docs/devlog.md`, entrada `2026-12-04 / 2026-12-05`: `SW-1` em `:5000` e `SW2` em `:5002`).
- Script de prova de conceito pronto a executar em [`spikes/F2-S1/poc_provision_exos.py`](../../spikes/F2-S1/poc_provision_exos.py).
- Documentação oficial:
  - GNS3 REST API v2: `POST /v2/projects/{project_id}/nodes/{node_id}/start` e atributos `console` / `console_type`.
  - Python 3.13 *What's New* (PEP 594): remoção do módulo `telnetlib` da biblioteca padrão.

## Tickets de Seguimento Propostos

Os tickets abaixo alinham com o planeamento existente e alimentam a revisão `#22` (`F2-R1`):

| Ticket | Título proposto | Estimativa | Notas / Ajustes decorrentes deste ADR |
|---|---|---|---|
| `#30` (`F2-08`) | Arranque automático dos nós na réplica | 3 h | Adicionar `start_node` / `get_node` em `Gns3Client` e módulo de espera determinística pelo prompt na consola TCP com *timeout* configurável (valor calibrado pelas medições da PoC) |
| `#31` (`F2-09`) | Gerador de configuração EXOS a partir do modelo | 9 h | Templates Jinja2 para `sysName`, VLANs (`create`/`tag`/`add ports`), SVIs IP, `enable ipforwarding`, portas `enable`/`disable` e rotas estáticas; incluir `disable clipaging` |
| `#32` (`F2-10`) | Injetor de configuração na réplica | 12 h | Consumir cliente de consola TCP (Telnet IAC-safe) com tratamento idempotente de reexecução, log por nó e suporte opcional a concorrência limitada no arranque |
