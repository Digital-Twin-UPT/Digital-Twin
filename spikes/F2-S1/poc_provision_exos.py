"""PoC do spike F2-S1: arranque de EXOS-VM no GNS3 e injeção de 1 VLAN via consola Telnet.

Uso (sempre contra um projeto GNS3 de TESTE, nunca contra a rede física):
    python spikes/F2-S1/poc_provision_exos.py --project poc_f2_s1

Requisitos:
    - Servidor GNS3 acessível em GNS3_BASE_URL (por defeito http://localhost:3080/v2)
    - Projeto GNS3 de teste existente e aberto
    - Template EXOS-VM registado no servidor GNS3
"""

from __future__ import annotations

import argparse
import os
import re
import socket
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

# Permite importar src/ mesmo quando o script é executado diretamente
ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.gns3_sync import Gns3Client  # noqa: E402

# Sequência Telnet IAC (Interpret As Command)
IAC = 255
DONT = 254
DO = 253
WONT = 252
WILL = 251
SB = 250
SE = 240

EXOS_PROMPT_RE = re.compile(r"[^\r\n]*#\s*$")
LOGIN_PROMPT_RE = re.compile(r"login:\s*$", re.IGNORECASE)
PASSWORD_PROMPT_RE = re.compile(r"password:\s*$", re.IGNORECASE)
PAGER_OR_SETUP_RE = re.compile(
    r"(Press <SPACE> to continue|Do you want to|\[y/N\]|\[Y/n\])",
    re.IGNORECASE,
)


def strip_telnet_iac(data: bytes) -> bytes:
    """Remove bytes de negociação Telnet IAC para deixar apenas texto CLI limpo."""
    output = bytearray()
    i = 0
    length = len(data)
    while i < length:
        if data[i] != IAC:
            output.append(data[i])
            i += 1
            continue

        if i + 1 >= length:
            break
        cmd = data[i + 1]
        if cmd == IAC:
            output.append(IAC)
            i += 2
        elif cmd in (DO, DONT, WILL, WONT):
            i += 3
        elif cmd == SB:
            end = data.find(bytes([IAC, SE]), i + 2)
            i = (end + 2) if end != -1 else length
        else:
            i += 2
    return bytes(output)


class Gns3ConsoleSession:
    """Cliente leve sobre socket TCP para consolas Telnet do GNS3 (Python 3.10–3.14)."""

    def __init__(self, host: str, port: int, connect_timeout: float = 10.0) -> None:
        self.host = host
        self.port = port
        self.connect_timeout = connect_timeout
        self._sock: socket.socket | None = None

    def connect(self, retries: int = 15, delay: float = 1.0) -> None:
        last_err: Exception | None = None
        for _ in range(retries):
            try:
                sock = socket.create_connection(
                    (self.host, self.port), timeout=self.connect_timeout
                )
                sock.settimeout(1.0)
                self._sock = sock
                return
            except OSError as exc:
                last_err = exc
                time.sleep(delay)
        raise TimeoutError(
            f"Não foi possível ligar à consola {self.host}:{self.port}: {last_err}"
        ) from last_err

    def close(self) -> None:
        if self._sock is not None:
            self._sock.close()
            self._sock = None

    def send(self, text: str) -> None:
        if self._sock is None:
            raise RuntimeError("Consola não está ligada.")
        self._sock.sendall(text.encode("ascii"))

    def read_until(
        self,
        pattern: re.Pattern[str],
        timeout: float,
        poke_interval: float = 5.0,
        poke_text: str = "\r\n",
    ) -> str:
        """Lê da consola até encontrar `pattern`, enviando `poke_text` se ficar em silêncio."""
        if self._sock is None:
            raise RuntimeError("Consola não está ligada.")

        deadline = time.monotonic() + timeout
        last_poke = time.monotonic()
        buffer = ""

        while time.monotonic() < deadline:
            try:
                chunk = self._sock.recv(4096)
                if chunk:
                    cleaned = strip_telnet_iac(chunk).decode("utf-8", errors="ignore")
                    buffer += cleaned
                    if pattern.search(buffer):
                        return buffer
            except TimeoutError:
                pass

            now = time.monotonic()
            if poke_text and (now - last_poke) >= poke_interval:
                self.send(poke_text)
                last_poke = now

        tail = buffer[-300:].replace("\r", "")
        raise TimeoutError(
            f"Timeout ({timeout:.0f}s) à espera de {pattern.pattern!r}. Última saída:\n{tail}"
        )


def start_gns3_node(base_url: str, project_id: str, node_id: str) -> dict:
    resp = requests.post(
        f"{base_url.rstrip('/')}/projects/{project_id}/nodes/{node_id}/start",
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def get_or_create_test_node(
    client: Gns3Client,
    project_id: str,
    template_query: str,
    node_name: str,
) -> dict:
    for node in client.list_nodes(project_id):
        if node["name"] == node_name:
            return node
    template_id = client.find_template_id(template_query)
    return client.create_node(project_id, template_id, name=node_name, x=0, y=0)


def run_poc(
    base_url: str,
    project_name: str,
    template_query: str,
    node_name: str,
    vlan_name: str,
    vlan_tag: int,
    boot_timeout: float,
) -> None:
    t0 = time.monotonic()
    client = Gns3Client(base_url=base_url)
    project_id = client.find_project_id(project_name)
    node = get_or_create_test_node(client, project_id, template_query, node_name)

    t_api_start = time.monotonic()
    started_node = start_gns3_node(base_url, project_id, node["node_id"])
    t_api_done = time.monotonic()

    console_port = int(started_node["console"])
    parsed = urlparse(base_url)
    console_host = parsed.hostname or "127.0.0.1"

    print(f"[F2-S1] Nó '{node_name}' arrancado (consola {console_host}:{console_port}).")
    print(f"[F2-S1] A aguardar prompt de boot (timeout={boot_timeout:.0f}s)...")

    session = Gns3ConsoleSession(console_host, console_port)
    session.connect()
    try:
        # Aceita quer um nó em arranque (login:) quer um nó já autenticado (#)
        boot_or_ready = re.compile(r"(login:\s*$|[^\r\n]*#\s*$)", re.IGNORECASE)
        boot_output = session.read_until(boot_or_ready, timeout=boot_timeout, poke_interval=5.0)
        t_boot_done = time.monotonic()

        if LOGIN_PROMPT_RE.search(boot_output):
            session.send("admin\r\n")
            session.read_until(PASSWORD_PROMPT_RE, timeout=15.0, poke_text="")
            session.send("\r\n")

            # Trata eventuais assistentes iniciais ou paginação até atingir o prompt CLI `#`
            login_deadline = time.monotonic() + 60.0
            while time.monotonic() < login_deadline:
                ready_or_setup = re.compile(
                    f"({EXOS_PROMPT_RE.pattern}|{PAGER_OR_SETUP_RE.pattern})",
                    re.IGNORECASE,
                )
                out = session.read_until(ready_or_setup, timeout=20.0, poke_interval=3.0)
                if EXOS_PROMPT_RE.search(out):
                    break
                if "SPACE" in out.upper():
                    session.send("q")
                else:
                    session.send("\r\n")
            else:
                raise TimeoutError("Não foi possível atingir o prompt CLI `#` após login.")

        t_login_done = time.monotonic()

        commands = [
            "disable clipaging",
            f'create vlan "{vlan_name}"',
            f'configure vlan "{vlan_name}" tag {vlan_tag}',
        ]
        for cmd in commands:
            session.send(f"{cmd}\r\n")
            cmd_out = session.read_until(EXOS_PROMPT_RE, timeout=15.0, poke_text="")
            print(f"[CMD] {cmd} -> OK ({len(cmd_out)} bytes)")

        session.send(f'show vlan "{vlan_name}"\r\n')
        verify_out = session.read_until(EXOS_PROMPT_RE, timeout=15.0, poke_text="")
        t_inject_done = time.monotonic()
    finally:
        session.close()

    vlan_ok = (vlan_name in verify_out) and (str(vlan_tag) in verify_out)
    print("\n=== Verificação `show vlan` ===")
    print(verify_out.strip())
    print("\n=== Métricas F2-S1 (colar no ADR 004) ===")
    print(f"- Arranque API (POST /start):   {t_api_done - t_api_start:.2f} s")
    print(f"- Boot até login:/prompt:       {t_boot_done - t_api_done:.2f} s")
    print(f"- Login até prompt #:           {t_login_done - t_boot_done:.2f} s")
    print(f"- Injeção 1 VLAN + verificação: {t_inject_done - t_login_done:.2f} s")
    print(f"- Tempo total PoC:              {t_inject_done - t0:.2f} s")
    print(f"- VLAN '{vlan_name}' (tag {vlan_tag}) verificada: {'SIM' if vlan_ok else 'NÃO'}")

    if not vlan_ok:
        sys.exit(1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="PoC F2-S1: arranca um EXOS-VM no GNS3 e injeta 1 VLAN via consola Telnet."
    )
    parser.add_argument(
        "--project",
        required=True,
        help="Nome de um projeto GNS3 de TESTE (ex.: poc_f2_s1).",
    )
    parser.add_argument(
        "--template",
        default="EXOS",
        help="Subtexto do nome do template EXOS-VM no GNS3 (omissão: EXOS).",
    )
    parser.add_argument(
        "--node-name",
        default="EXOS-POC-F2S1",
        help="Nome do nó de teste a criar/reutilizar no projeto (omissão: EXOS-POC-F2S1).",
    )
    parser.add_argument(
        "--vlan-name",
        default="TwinTest",
        help="Nome da VLAN de teste a injetar (omissão: TwinTest).",
    )
    parser.add_argument(
        "--vlan-tag",
        type=int,
        default=100,
        help="Tag 802.1Q da VLAN de teste (omissão: 100).",
    )
    parser.add_argument(
        "--boot-timeout",
        type=float,
        default=180.0,
        help="Timeout máximo de boot do EXOS-VM em segundos (omissão: 180).",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()
    base_url = os.getenv("GNS3_BASE_URL", "http://localhost:3080/v2")
    run_poc(
        base_url=base_url,
        project_name=args.project,
        template_query=args.template,
        node_name=args.node_name,
        vlan_name=args.vlan_name,
        vlan_tag=args.vlan_tag,
        boot_timeout=args.boot_timeout,
    )


if __name__ == "__main__":
    main()
