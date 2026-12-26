# ADR 005: Modelo de Dados Lógico e Fontes de Recolha ExtremeXOS (16.1 vs. 33.1)

- **Data:** 2026-12-26
- **Estado:** Proposto
- **Ticket:** `#20` (`F2-S2`)

## Contexto

Na Fase 1, o Digital Twin passou a descobrir e replicar automaticamente a topologia física L2 (nós ExtremeXOS e cabos via LLDP em `src/exos_normalizer.py`, `src/crawler.py` e `src/gns3_sync.py`). Contudo, os nós criados no GNS3 ainda permanecem desligados e sem configuração lógica: o modelo em `src/models.py` representa apenas `Device`, `Interface` (com um único `vlan_id`), `Link` e `Topology`.

Para a Fase 2 (réplica de alta fidelidade), o modelo tem de passar a representar **VLANs (tagged/untagged e SVIs L3)**, **tabela FDB (MAC → porta)**, **tabela ARP (IP ↔ MAC)**, **endereçamento IP de interfaces** e **rotas (diretas, estáticas e OSPF)**. Adicionalmente, existe uma assimetria estrutural no laboratório do IPT: os switches físicos de bancada são **ExtremeXOS X460-24t em versão `16.1.3.6`**, enquanto a réplica no GNS3 corre imagens virtuais **EXOS-VM em versão `33.1.1.31`**.

Este *spike* responde às seguintes questões:
1. Como estender o modelo de dados sem quebrar a retrocompatibilidade com a Fase 1 (`topologies/campus_network.yaml` e testes existentes)?
2. Que comandos ExtremeXOS via JSON-RPC (`POST /jsonrpc`, `method: "cli"`) fornecem cada dado lógico e que campos estruturados/textuais devolvem?
3. Que diferenças existem entre EXOS `16.1` e `33.1` e como blindar os normalizadores contra divergências e latência?

## Opções Consideradas

### Opção A — Estender `src/models.py` de forma retrocompatível (modelo único unificado)
Adicionar novas entidades Pydantic (`Vlan`, `FdbEntry`, `ArpEntry`, `Route`, `OspfNeighbor`) e anexá-las como listas opcionais (`default_factory=list`) em `Device`, mantendo intactos todos os campos atuais de `Device`, `Interface`, `Link` e `Topology`.

- **Prós:**
  - Zero alterações de rotura nos ficheiros YAML existentes (`topologies/campus_network.yaml`) e nos 22 testes unitários atuais.
  - Um único objeto `Topology` transporta tanto a topologia física como o estado lógico para `src/diff.py`, `src/gns3_sync.py`, gerador de configuração (`F2-09`) e futura persistência em base de dados (Fase 4).
  - Reutiliza `DeviceType.HOST` já existente em `src/models.py` para hosts finais inferidos via FDB + ARP.
- **Contras:**
  - `Device` cresce em número de campos opcionais (mitigável mantendo cada subentidade bem tipada e coesa).

### Opção B — Criar um modelo separado `LogicalState` dissociado de `Topology`
Manter `src/models.py` congelado para L1/L2 e criar um ficheiro `src/logical_models.py` separado, indexado por nome de dispositivo (`dict[str, DeviceLogicalState]`).

- **Prós:**
  - Mantém `src/models.py` mínimo e completamente isolado.
- **Contras:**
  - Obriga a passar dois objetos em paralelo (`Topology` + `LogicalState`) em todo o pipeline (`crawler`, `diff`, `gns3_sync`, snapshots em BD, API e MCP), aumentando o risco de dessincronização entre nomes de dispositivos e interfaces.

### Opção C — Guardar apenas *blobs* de configuração ou texto CLI bruto (`show configuration`)
Recolher a configuração textual do switch e armazená-la como string sem normalização estruturada.

- **Prós:**
  - Implementação inicial mais rápida para EXOS → EXOS.
- **Contras:**
  - Incompatível com o objetivo multi-vendor da Fase 3 (Cisco IOS / Junos não partilham sintaxe EXOS).
  - Impossibilita `diff` semântico (VLAN criada, host mudou de porta, rota alterada), auditoria automatizada (Fase 5A) e inferência de hosts finais.

## Decisão Proposta

Adotar a **Opção A (extensão retrocompatível de `src/models.py`)** combinada com uma **estratégia de recolha híbrida JSON-RPC (blocos estruturados prioritários + *fallback* controlado sobre `CLIoutput`)** e recolha lógica *opt-in* (`--with-logical`).

### 1. Entidades Pydantic propostas (`src/models.py`)

Todos os novos campos em `Device` e `Interface` têm valores por defeito opcionais, preservando 100 % de compatibilidade com a Fase 1:

```python
class RouteProtocol(str, Enum):
    DIRECT = "direct"
    STATIC = "static"
    OSPF = "ospf"
    BGP = "bgp"
    OTHER = "other"


class Vlan(BaseModel):
    vlan_id: int = Field(..., ge=1, le=4094, description="Tag 802.1Q (1-4094)")
    name: str = Field(..., description="Nome lógico da VLAN no equipamento")
    tagged_ports: list[str] = Field(default_factory=list, description="Portas em modo trunk/tagged")
    untagged_ports: list[str] = Field(
        default_factory=list, description="Portas em modo access/untagged"
    )
    ip_address: str | None = Field(
        None, description="IPv4/CIDR da interface L3 (SVI) da VLAN, ex: 10.0.10.1/24"
    )
    ip_forwarding: bool = Field(False, description="Encaminhamento IP ativo nesta VLAN")
    vr_name: str = Field("VR-Default", description="Virtual Router associado")


class FdbEntry(BaseModel):
    mac_address: str = Field(..., description="Endereço MAC normalizado (aa:bb:cc:dd:ee:ff)")
    vlan_id: int = Field(..., ge=1, le=4094, description="VLAN onde o MAC foi aprendido")
    port: str = Field(..., description="Porta de switch onde o MAC foi observado")
    is_dynamic: bool = Field(True, description="True se aprendido dinamicamente; False se estático")


class ArpEntry(BaseModel):
    ip_address: str = Field(..., description="Endereço IPv4 do host/vizinho")
    mac_address: str = Field(..., description="Endereço MAC normalizado (aa:bb:cc:dd:ee:ff)")
    vlan_name: str | None = Field(None, description="VLAN associada na tabela ARP")
    vr_name: str = Field("VR-Default", description="Virtual Router associado")
    is_dynamic: bool = Field(True, description="True se entrada ARP dinâmica")


class Route(BaseModel):
    destination: str = Field(..., description="Prefixo de destino IPv4 em CIDR, ex: 0.0.0.0/0")
    next_hop: str | None = Field(None, description="IPv4 do próximo salto (None em rotas diretas)")
    interface: str | None = Field(None, description="VLAN ou interface de saída")
    protocol: RouteProtocol = Field(RouteProtocol.STATIC, description="Origem da rota")
    metric: int = Field(0, ge=0, description="Métrica da rota")
    vr_name: str = Field("VR-Default", description="Virtual Router associado")


class OspfNeighbor(BaseModel):
    router_id: str = Field(..., description="Router ID IPv4 do vizinho OSPF")
    neighbor_ip: str = Field(..., description="Endereço IPv4 da interface do vizinho")
    state: str = Field(..., description="Estado da adjacência (ex: FULL, 2WAY, INIT)")
    interface: str | None = Field(None, description="VLAN/interface local da adjacência")
    area: str | None = Field(None, description="Área OSPF (ex: 0.0.0.0)")
```

**Extensões aos modelos existentes:**
- Em `Interface`: acrescentar `mac_address: str | None = None` (necessário para identificar interfaces de hosts `DeviceType.HOST` inferidos via FDB + ARP) e aceitar nomes de porta em formato string incluindo *stacks* (ex.: `"1"`, `"1:1"`).
- Em `Device`: acrescentar:
  - `vlans: list[Vlan] = Field(default_factory=list)`
  - `fdb: list[FdbEntry] = Field(default_factory=list)`
  - `arp_table: list[ArpEntry] = Field(default_factory=list)`
  - `routes: list[Route] = Field(default_factory=list)`
  - `ospf_neighbors: list[OspfNeighbor] = Field(default_factory=list)`
- Validadores Pydantic obrigatórios (`F2-02`):
  - `ip_address` em `Vlan`: `ipaddress.IPv4Interface` (exige prefixo CIDR);
  - `ip_address` / `next_hop` / `router_id` / `neighbor_ip`: `ipaddress.IPv4Address`;
  - `destination` em `Route`: `ipaddress.IPv4Network(v, strict=False)`;
  - `mac_address`: regex estrita para 6 octetos hexadecimais, normalizados para minúsculas com `:` (`aa:bb:cc:dd:ee:ff`).

### 2. Tabela de mapeamento: Comando CLI EXOS → Campos JSON-RPC → Entidade Pydantic

Todos os comandos são executados via `POST /jsonrpc` com `{"jsonrpc": "2.0", "id": 1, "method": "cli", "params": ["<comando>"]}`. Cada resposta devolve uma lista `result` contendo um bloco textual `CLIoutput` e zero ou mais blocos estruturados EXOS.

| Comando EXOS | Bloco(s) JSON-RPC esperados | Campos-chave a extrair | Entidade Pydantic destino | Estado de validação |
|---|---|---|---|---|
| `show ports no-refresh` | `show_ports_info`, `show_ports_info_detail_vlans` | `port`, `linkState` (`1` = Active), `vlanId`, `vlanName`, `tagStatus` (`0` untagged / `1` tagged), `vrName` | `Interface`, apoio a `Vlan` | **Verificado** em `samples/exos_ports.json` (EXOS 33.1) e lab X460 (16.1) |
| `show lldp neighbors` | `lldpPortNbrInfoShort` | `port`, `nbrSysName`, `nbrPortID`, `nbrMgmtAddr`, `nbrMgmtAddrType` (`1` = IPv4 hex) | `Link` + lista de portas inter-switch (exclusão FDB) | **Verificado** em `samples/exos_lldp.json` (33.1) e lab X460 (16.1) |
| `show vlan` / `show vlan detail` | `vlanProc` / `show_vlan_info` (+ `CLIoutput`) | `name1` / `vlanName`, `tag` / `vlanId`, `ipAddress`, `maskForDisplay` / prefixo, listas de portas tagged/untagged, `vrName` | `Vlan` | **A confirmar fixture exata em `F2-01`** (16.1 e 33.1) |
| `show fdb` | `fdb` / `show_fdb` (+ `CLIoutput`) | `mac` / `macAddress`, `vlanId` / `vlanName`, `port`, `flags` (`d` dinâmico / `s` estático / `m` CPU) | `FdbEntry` | **A confirmar fixture exata em `F2-01`** (16.1 e 33.1) |
| `show iparp` | `iparp` / `rtmgr` (+ `CLIoutput`) | `ipAddress`, `macAddress`, `vlanName`, `vrName`, `flags` / `age` | `ArpEntry` | **A confirmar fixture exata em `F2-01`** (16.1 e 33.1) |
| `show ipconfig` | `ipconfig` / `rtmgr` (+ `CLIoutput`) | `vlanName`, `ipAddress`, `mask`, `ipForwarding` (`Enabled`/`Disabled`), `vrName` | `Vlan.ip_address`, `Vlan.ip_forwarding` | **A confirmar fixture exata em `F2-01`** (16.1 e 33.1) |
| `show iproute` | `rtmgr` / `show_iproute` (+ `CLIoutput`) | `ori` / `origin` (`d`/`s`/`o`), `dst` / `destination`, `mask`, `gw` / `gateway`, `metric`, `vlan`, `vrName` | `Route` | **A confirmar fixture exata em `F2-01`** (16.1 e 33.1) |
| `show ospf neighbor` | `ospf` (+ `CLIoutput`) | `neighborId`, `ipAddress`, `state`, `vlanName` / `interface`, `area` | `OspfNeighbor` | **A confirmar fixture exata em `F2-01`** (16.1 e 33.1) |

> **Nota sobre o `F2-01`:** Como as amostras reais dos novos comandos lógicos ainda não foram recolhidas nos X460 físicos da bancada (regresso ao laboratório previsto para janeiro), a tabela assinala explicitamente os nomes de blocos estruturados que têm de ser validados contra as fixtures recolhidas no `F2-01`. Os normalizadores (`F2-03`, `F2-04`, `F2-05`) só avançam após a recolha dessas amostras reais.

### 3. Diferenças entre EXOS 16.1 (X460-24t físico) e EXOS 33.1 (EXOS-VM)

| Dimensão | EXOS `16.1.3.6` (X460-24t físico) | EXOS `33.1.1.31` (EXOS-VM) | Mitigação no código |
|---|---|---|---|
| **Latência e volume de resposta** | `show ports no-refresh` devolve ~144 KB em **9,36 s**; `show lldp neighbors` devolve 969 B em **3,30 s** | Respostas sub-segundo em VM KVM local/Proxmox | Manter `timeout=(5, 25)`; recolha lógica apenas com `--with-logical` (`F2-06`); executar cada comando num bloco `try/except` isolado para que a falha de um comando (ex.: OSPF desativado) não aborte o crawl |
| **Valor de `linkState` em portas inativas** | Porta física sem cabo reportou `linkState=0` | Porta virtual sem cabo reporta `linkState=2` (`Ready`) | Considerar `enabled = (linkState == 1)` (Active) sem depender do código exato de inativo |
| **Anúncios LLDP por defeito** | `nbrSysName` devolve `"Not-Advertised"` sem configuração explícita | `nbrSysName` anunciado após `configure snmp sysName` | Documentar pré-requisito `configure lldp ports all advertise system-name` e `management-address` |
| **Formato de portas** | Switches empilhados/modulares podem usar `"slot:port"` (ex.: `"1:1"`) | Inteiros simples (`1`..`12`) | Tratar nomes de porta sempre como `str` (corrigir `int(info["port"])` em `src/exos_normalizer.py`) |
| **Esquema JSON-RPC de comandos lógicos** | Versão 16.1 pode omitir chaves mais recentes ou devolver nomes de campos ligeiramente distintos nos blocos estruturados | Versão 33.1 inclui blocos mais detalhados (ex.: `show_ports_info_detail_vlans` embutido em `show ports no-refresh`) | Normalizadores com estratégia **estruturado primeiro + *fallback* determinístico em `CLIoutput`** + suite de testes unitários obrigatória sobre amostras das **duas versões** (`samples/exos16/` e `samples/exos33/`) |
| **OSPF desativado** | `show ospf neighbor` devolve mensagem de erro/aviso quando OSPF não está licenciado ou ativo | Idem | Tratar ausência de OSPF como `ospf_neighbors=[]` (aviso em log, nunca exceção fatal) |

### 4. Regras de limpeza de entradas FDB/ARP (preparação para `F2-04`)
- Ignorar entradas FDB marcadas com flag de gestão/CPU do próprio switch (ex.: `m` / porta `CPU` / VLAN `Mgmt`).
- Ignorar entradas FDB aprendidas em portas que tenham um vizinho LLDP ativo (`uplink` inter-switch), evitando criar hosts finais duplicados em todos os switches do caminho.

## Consequências

### Positivas
- Modelo único, fortemente tipado com Pydantic v2, preparado para ser reutilizado pelos drivers Cisco e Juniper na Fase 3 sem alterações estruturais.
- 100 % retrocompatível com a Fase 1 (nenhum teste nem topologia YAML existente precisa de ser reescrito).
- Estratégia de recolha lógica isolada (`--with-logical`) protege o *polling* rápido L2 da lentidão medida no hardware X460-24t.
- Plano claro de amostras separadas por versão (`16.1` vs. `33.1`) elimina surpresas no `F2-12` (teste de fidelidade réplica vs. físico).

### Negativas / Cuidados
- A tabela de campos JSON-RPC para `show vlan`, `show fdb`, `show iparp`, `show ipconfig`, `show iproute` e `show ospf neighbor` depende da captura das fixtures reais em `F2-01` antes de fechar os *parsers* (`F2-03`–`F2-05`).
- O *fallback* de parsing textual sobre `CLIoutput` exige manutenção cuidadosa caso algum comando mude formatação de colunas entre versões; deve ser sempre secundário face aos blocos JSON estruturados.
- Aumentar o número de comandos JSON-RPC por switch (de 1–2 para até 7 com `--with-logical`) vai aumentar o tempo total de crawl no X460 físico (estimado em ~15–25 s por switch), o que deverá ser medido em `F2-06`.

## Evidência

- Modelo atual inspecionado em [`src/models.py`](../../src/models.py) e normalizador atual em [`src/exos_normalizer.py`](../../src/exos_normalizer.py).
- Fixture real de `EXOS-VM 33.1.1.31` inspecionada em [`samples/exos_ports.json`](../../samples/exos_ports.json) (blocos `show_ports_info`, `show_ports_info_detail_vlans`, `show_ports_info_detail`) e [`samples/exos_lldp.json`](../../samples/exos_lldp.json) (bloco `lldpPortNbrInfoShort`).
- Medições reais de latência e diferenças de comportamento no switch físico `X460-24t` (`EXOS 16.1.3.6`) registadas em [`docs/devlog.md`](../devlog.md) (entrada `2026-12-04 / 2026-12-05`).
- Referência oficial da API JSON-RPC ExtremeXOS (`POST /jsonrpc`, `method: "cli"`): Extreme Networks, *ExtremeXOS User Guide — JSONRPC*.

## Tickets de Seguimento Propostos

Os tickets abaixo alinham com o planeamento da Fase 2 (`docs/planeamento/planeamento.md`) e servem de entrada para a revisão `#22` (`F2-R1`):

| Ticket | Título proposto | Estimativa | Notas / Ajustes decorrentes deste ADR |
|---|---|---|---|
| `#23` (`F2-01`) | Recolher amostras reais dos comandos lógicos | 3 h | Recolher os 6 comandos lógicos (`show vlan`, `show fdb`, `show iparp`, `show ipconfig`, `show iproute`, `show ospf neighbor`) em `X460 (16.1)` **e** `EXOS-VM (33.1)`, organizando em `samples/exos16/` e `samples/exos33/` (anonimizando IPs sensíveis se existirem) |
| `#24` (`F2-02`) | Estender modelos Pydantic com estado lógico | 6 h | Implementar `RouteProtocol`, `Vlan`, `FdbEntry`, `ArpEntry`, `Route`, `OspfNeighbor` e campos opcionais em `Device` e `Interface` + validadores de MAC/CIDR/IPv4 |
| `#25` (`F2-03`) | Normalizador EXOS de VLANs | 6 h | Incluir normalização de portas como `str` (suportando `slot:port`) e testes sobre amostras `16.1` e `33.1` |
| `#26` (`F2-04`) | Normalizador FDB + ARP e inferência de hosts finais | 9 h | Implementar cruzamento MAC→porta + MAC→IP com exclusão de portas com vizinhos LLDP e entradas CPU/Mgmt |
| `#27` (`F2-05`) | Normalizador de IPs de interfaces e rotas (estáticas/OSPF) | 6 h | Tratar ausência de OSPF de forma graciosa (`ospf_neighbors=[]`) |
| `#28` (`F2-06`) | Integrar recolha lógica no crawler | 6 h | Flag `--with-logical`, `timeout=(5, 25)`, isolamento de erros por comando e medição do tempo total no X460 |
| `#29` (`F2-07`) | Diff de estado lógico | 6 h | Comparar VLANs, associação porta↔VLAN, hosts inferidos e rotas sem afetar o diff L2 atual |
