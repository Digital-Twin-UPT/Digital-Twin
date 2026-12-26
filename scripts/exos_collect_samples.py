"""CLI fino para recolher amostras reais JSON-RPC de um switch ExtremeXOS (F2-01).

Exemplos (apenas leitura, nunca escreve configuração nos switches):
    python scripts/exos_collect_samples.py --target exos16 --host 10.0.0.1
    python scripts/exos_collect_samples.py --target exos33 --host 192.168.122.210
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.crawler import make_jsonrpc_fetcher  # noqa: E402
from src.sample_collector import LOGICAL_EXOS_COMMANDS, collect_exos_samples  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recolhe em lote as amostras JSON-RPC dos comandos lógicos EXOS (só leitura)."
    )
    parser.add_argument(
        "--target",
        choices=["exos16", "exos33"],
        default="exos16",
        help="Subpasta destino em samples/ (omissão: exos16).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Diretoria destino personalizada (substitui samples/<target>).",
    )
    parser.add_argument(
        "--host",
        default=None,
        help="IP do switch EXOS (por omissão lê EXOS_HOST do .env).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Porta HTTP JSON-RPC (por omissão lê EXOS_PORT do .env ou 80).",
    )
    parser.add_argument(
        "--redact",
        action="append",
        default=[],
        help="Termo ou IP sensível a substituir por <REDACTED> (pode repetir-se).",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()

    host = args.host or os.getenv("EXOS_HOST", "10.0.0.1")
    port = args.port or int(os.getenv("EXOS_PORT", "80"))
    user = os.getenv("EXOS_USER", "admin")
    password = os.getenv("EXOS_PASSWORD", "")

    output_dir = args.out_dir or (ROOT_DIR / "samples" / args.target)
    fetcher = make_jsonrpc_fetcher(port=port, user=user, password=password)

    print(
        f"[F2-01] A recolher {len(LOGICAL_EXOS_COMMANDS)} comandos (só leitura) "
        f"de {host}:{port} -> {output_dir}"
    )
    results = collect_exos_samples(
        host=host,
        fetcher=fetcher,
        output_dir=output_dir,
        redact_terms=args.redact,
    )

    print("\nResumo da recolha:")
    for item in results:
        if item.ok:
            blocks = ", ".join(item.result_blocks) or "(sem blocos)"
            print(
                f"  [OK]   {item.command:<22} | {item.duration_s:>5.2f}s "
                f"| {item.size_bytes:>7} B | blocos: {blocks}"
            )
        else:
            print(f"  [ERRO] {item.command:<22} | {item.duration_s:>5.2f}s | {item.error}")

    ok_count = sum(1 for r in results if r.ok)
    print(f"\nConcluído: {ok_count}/{len(results)} comandos gravados em {output_dir}.")
    if ok_count == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
