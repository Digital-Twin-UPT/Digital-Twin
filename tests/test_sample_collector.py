from __future__ import annotations

import json
from pathlib import Path

import requests

from src.sample_collector import (
    collect_exos_samples,
    extract_result_block_names,
    sanitize_payload,
)


def test_extract_result_block_names_deduplicates_and_skips_status() -> None:
    payload = {
        "jsonrpc": "2.0",
        "result": [
            {"CLIoutput": "VLAN table"},
            {"vlanProc": {"name1": "Default", "tag": 1}, "status": "MORE"},
            {"vlanProc": {"name1": "Dados", "tag": 10}, "status": "SUCCESS"},
        ],
    }

    assert extract_result_block_names(payload) == ["CLIoutput", "vlanProc"]


def test_sanitize_payload_redacts_sensitive_keys_and_terms_without_mutating() -> None:
    original = {
        "result": [
            {
                "CLIoutput": "Switch IP 192.168.160.55 connected",
                "sysInfo": {"serialNumber": "1234G-56789", "password": "topsecret"},
            }
        ]
    }

    cleaned = sanitize_payload(original, redact_terms=["192.168.160.55"])

    assert cleaned["result"][0]["CLIoutput"] == "Switch IP <REDACTED> connected"
    assert cleaned["result"][0]["sysInfo"]["serialNumber"] == "<REDACTED>"
    assert cleaned["result"][0]["sysInfo"]["password"] == "<REDACTED>"
    # Garante que o dicionário original não foi mutado
    assert original["result"][0]["sysInfo"]["password"] == "topsecret"


def test_collect_exos_samples_writes_files_and_isolates_failures(tmp_path: Path) -> None:
    responses = {
        "show vlan": {
            "jsonrpc": "2.0",
            "id": 1,
            "result": [
                {"CLIoutput": "Default 1"},
                {"vlanProc": {"name1": "Default", "tag": 1}, "status": "SUCCESS"},
            ],
        },
        "show fdb": {
            "jsonrpc": "2.0",
            "id": 1,
            "result": [{"CLIoutput": "aa:bb:cc:dd:ee:ff Default 1"}],
        },
    }

    def fake_fetcher(host: str, cmd: str) -> dict:
        assert host == "10.0.0.1"
        if cmd == "show ospf neighbor":
            raise requests.ReadTimeout("OSPF disabled timeout")
        return responses[cmd]

    commands = {
        "show_vlan": "show vlan",
        "show_fdb": "show fdb",
        "show_ospf_neighbor": "show ospf neighbor",
    }

    results = collect_exos_samples(
        host="10.0.0.1",
        fetcher=fake_fetcher,
        output_dir=tmp_path,
        commands=commands,
    )

    assert len(results) == 3
    assert [r.ok for r in results] == [True, True, False]
    assert (tmp_path / "show_vlan.json").exists()
    assert (tmp_path / "show_fdb.json").exists()
    assert not (tmp_path / "show_ospf_neighbor.json").exists()

    meta = json.loads((tmp_path / "_metadata.json").read_text(encoding="utf-8"))
    assert meta["commands_total"] == 3
    assert meta["commands_ok"] == 2
    assert meta["samples"][0]["result_blocks"] == ["CLIoutput", "vlanProc"]
    assert "timeout" in meta["samples"][2]["error"].lower()
