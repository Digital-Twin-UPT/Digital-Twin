"""Recolhedor de amostras reais JSON-RPC do ExtremeXOS para fixtures offline (F2-01)."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from src.crawler import CliFetcher

# Comandos lógicos mapeados no ADR 005 (+ `show version` para identificar EXOS 16.1 vs. 33.1)
LOGICAL_EXOS_COMMANDS: dict[str, str] = {
    "show_version": "show version",
    "show_vlan": "show vlan",
    "show_vlan_detail": "show vlan detail",
    "show_fdb": "show fdb",
    "show_iparp": "show iparp",
    "show_ipconfig": "show ipconfig",
    "show_iproute": "show iproute",
    "show_ospf_neighbor": "show ospf neighbor",
    "show_ospf_interfaces": "show ospf interfaces",
}

SENSITIVE_KEYS = frozenset({"password", "passwd", "secret", "community", "serial", "serialNumber"})


@dataclass
class SampleResult:
    """Resumo da recolha de um comando CLI num switch ExtremeXOS."""

    slug: str
    command: str
    ok: bool
    duration_s: float
    size_bytes: int
    result_blocks: list[str]
    file_path: str | None = None
    error: str | None = None


def extract_result_block_names(payload: dict[str, Any]) -> list[str]:
    """Extrai os nomes únicos dos blocos presentes na lista `result` de uma resposta JSON-RPC."""
    blocks: list[str] = []
    seen: set[str] = set()
    result = payload.get("result")
    if not isinstance(result, list):
        return blocks

    for entry in result:
        if not isinstance(entry, dict):
            continue
        for key in entry:
            if key == "status" or key in seen:
                continue
            seen.add(key)
            blocks.append(key)
    return blocks


def sanitize_payload(
    value: Any,
    redact_terms: list[str] | None = None,
    placeholder: str = "<REDACTED>",
) -> Any:
    """Remove valores sensíveis de uma resposta JSON-RPC sem alterar o objeto original."""
    terms = [t for t in (redact_terms or []) if t]

    if isinstance(value, dict):
        sanitized: dict[str, Any] = {}
        for k, v in value.items():
            if k.lower() in {sk.lower() for sk in SENSITIVE_KEYS}:
                sanitized[k] = placeholder
            else:
                sanitized[k] = sanitize_payload(v, terms, placeholder)
        return sanitized

    if isinstance(value, list):
        return [sanitize_payload(item, terms, placeholder) for item in value]

    if isinstance(value, str):
        cleaned = value
        for term in terms:
            cleaned = cleaned.replace(term, placeholder)
        return cleaned

    return value


def collect_exos_samples(
    host: str,
    fetcher: CliFetcher,
    output_dir: Path,
    commands: dict[str, str] | None = None,
    redact_terms: list[str] | None = None,
) -> list[SampleResult]:
    """Executa cada comando CLI de forma isolada e grava as amostras JSON em `output_dir`.

    A falha de um comando (ex.: OSPF desativado ou timeout) não interrompe os restantes.
    Também gera `_metadata.json` com tempos, tamanhos e nomes dos blocos JSON-RPC detetados.
    """
    selected_commands = commands if commands is not None else LOGICAL_EXOS_COMMANDS
    output_dir.mkdir(parents=True, exist_ok=True)

    results: list[SampleResult] = []
    for slug, cmd in selected_commands.items():
        started = time.monotonic()
        try:
            raw_payload = fetcher(host, cmd)
        except requests.RequestException as exc:
            duration = round(time.monotonic() - started, 3)
            results.append(
                SampleResult(
                    slug=slug,
                    command=cmd,
                    ok=False,
                    duration_s=duration,
                    size_bytes=0,
                    result_blocks=[],
                    error=str(exc),
                )
            )
            continue

        duration = round(time.monotonic() - started, 3)
        cleaned = sanitize_payload(raw_payload, redact_terms=redact_terms)
        serialized = json.dumps(cleaned, indent=2, ensure_ascii=False) + "\n"

        target_file = output_dir / f"{slug}.json"
        target_file.write_text(serialized, encoding="utf-8")

        results.append(
            SampleResult(
                slug=slug,
                command=cmd,
                ok=True,
                duration_s=duration,
                size_bytes=len(serialized.encode("utf-8")),
                result_blocks=extract_result_block_names(cleaned),
                file_path=str(target_file),
            )
        )

    metadata = {
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "commands_total": len(results),
        "commands_ok": sum(1 for r in results if r.ok),
        "samples": [asdict(r) for r in results],
    }
    meta_file = output_dir / "_metadata.json"
    meta_file.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return results
