"""Cria no GitHub a estrutura do planeamento do Digital Twin.

Passos (idempotentes; o que já existe é ignorado):
  --labels      labels de tipo, fase, prioridade e processo
  --milestones  milestones M1 … M8 com datas
  --issues      epics e tickets (com sub-issues e dependências ligadas)
  --project     adiciona os issues ao GitHub Project e preenche Sprint, Estimativa e Prioridade
  --ruleset     protege a main (requer dono/admin do repositório)

Requisitos: GitHub CLI autenticado (`gh auth login` + `gh auth refresh -s project`).

Exemplos:
  python scripts/github/bootstrap_github.py --all --dry-run
  python scripts/github/bootstrap_github.py --labels --milestones --issues --project
  python scripts/github/bootstrap_github.py --ruleset
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPRINT1_START = date(2026, 12, 7)
N_SPRINTS = 26
ID_RE = re.compile(r"\b(E-INT|E\d|INT-\d{2}|F\d-(?:S\d|R\d|\d{2}))\b")

LABELS: dict[str, tuple[str, str]] = {
    "type:epic": ("5319e7", "Epic (fase de desenvolvimento)"),
    "type:spike": ("fbca04", "Investigação com timebox que resulta num ADR"),
    "type:task": ("0e8a16", "Implementação, validação ou revisão"),
    "type:docs": ("0075ca", "Documentação"),
    "type:bug": ("d73a4a", "Bug encontrado durante o desenvolvimento"),
    "fase:1": ("c5def5", "Fase 1 — Topologia L2 e GNS3 remoto"),
    "fase:2": ("c5def5", "Fase 2 — Estado lógico e provisionamento"),
    "fase:3": ("c5def5", "Fase 3 — Multi-vendor"),
    "fase:4": ("c5def5", "Fase 4 — Persistência e dashboard"),
    "fase:5": ("c5def5", "Fase 5 — What-If e MCP"),
    "fase:6": ("c5def5", "Fase 6 — Validação e relatório"),
    "mcp": ("7057ff", "Extensão MCP / IA"),
    "relatorio": ("006b75", "Relatório do projeto"),
    "entrega:intermedia": ("e99695", "Necessário para a entrega intermédia (30/01/2027)"),
    "prio:must": ("b60205", "Obrigatório"),
    "prio:should": ("d93f0b", "Importante"),
    "prio:could": ("fef2c0", "Opcional"),
    "refinado": ("2ea44f", "Critérios finais gerados com /definir-criterios"),
}

DOD_SECTION = {
    "spike": "§2.2 (Spike)",
    "review": "§2.3 (Revisão de ADRs)",
    "validation": "§2.4 (Validação, lab e benchmarks)",
    "task": "§2.1 (Task de código)",
    "docs": "§2.5 (Documentação)",
    "report": "§2.6 (Relatório)",
    "epic": "§2.8 (Epic)",
}

DEVLOG_LINE = (
    "- [ ] Progresso documentado em `docs/devlog.md` "
    "(o que foi feito, como foi testado, próximo passo){extra}\n"
    "  > Recomendado: ao terminar, correr a skill `/registar-devlog {id}`"
)
REPORT_LINE = (
    "- [ ] Capítulo/secção do relatório atualizado em `docs/relatorio/`{extra}\n"
    "  > Recomendado: correr a skill `/escrever-relatorio {epic}` e rever o rascunho gerado"
)

PROJECT_FIELDS_QUERY = """
query($login: String!, $number: Int!) {
  user(login: $login) {
    projectV2(number: $number) {
      id
      fields(first: 50) {
        nodes {
          __typename
          ... on ProjectV2Field { id name dataType }
          ... on ProjectV2SingleSelectField { id name options { id name } }
          ... on ProjectV2IterationField {
            id name
            configuration {
              iterations { id title startDate }
              completedIterations { id title startDate }
            }
          }
        }
      }
    }
  }
}
"""

ADD_SUB_ISSUE = """
mutation($parent: ID!, $child: ID!) {
  addSubIssue(input: {issueId: $parent, subIssueId: $child}) { issue { number } }
}
"""


class Gh:
    def __init__(self, repo: str, dry_run: bool) -> None:
        self.repo = repo
        self.dry_run = dry_run
        self._fake = 9000

    def read(self, *args: str) -> str:
        res = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
        return res.stdout

    def read_json(self, *args: str):
        out = self.read(*args)
        return json.loads(out) if out.strip() else None

    def write(self, *args: str, body: str | None = None) -> str:
        cmd = ["gh", *args]
        if self.dry_run:
            shown = " ".join(a if len(a) < 80 else a[:77] + "..." for a in cmd)
            print(f"  [dry-run] {shown}")
            self._fake += 1
            return f"https://github.com/{self.repo}/issues/{self._fake}"
        if body is not None:
            with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
                fh.write(body)
                path = fh.name
            cmd = [a if a != "@BODY" else path for a in cmd]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"{' '.join(cmd[:4])}…: {res.stderr.strip()}")
        return res.stdout.strip()


def fmt_hours(h: float | None) -> str:
    if h is None:
        return "?"
    return (f"{h:.1f}".rstrip("0").rstrip(".")).replace(".", ",")


def issue_title(t: dict) -> str:
    if t["kind"] == "epic":
        return f"[{t['id']}] [EPIC] {t['title']}"
    return f"[{t['id']}] {t['title']}"


def dod_kind(t: dict) -> str:
    if t["kind"] == "epic":
        return "epic"
    if t["kind"] == "spike":
        return "spike"
    if re.search(r"-R\d$", t["id"]):
        return "review"
    if t["kind"] == "docs":
        return "report" if "relatorio" in t["labels"] else "docs"
    if re.search(r"Validação|Benchmark|E2E|lab do IPT", t["title"]):
        return "validation"
    return "task"


def linkify(text: str, numbers: dict[str, int]) -> str:
    def repl(m: re.Match) -> str:
        key = m.group(1)
        return f"#{numbers[key]} ({key})" if key in numbers else key

    return ID_RE.sub(repl, text)


def build_body(t: dict, epic_of: dict[str, str], numbers: dict[str, int]) -> str:
    epic = t["id"] if t["kind"] == "epic" else (t.get("epic") or "—")
    meta = [f"**{t['id']}**"]
    if t["kind"] != "epic":
        meta.append(f"Epic: {epic}")
    meta += [f"Milestone: {t['milestone']}", f"Sprint sugerido: {t.get('sprint') or '—'}"]
    meta.append(f"Estimativa: {fmt_hours(t.get('hours'))} h")
    if t.get("priority"):
        meta.append(f"Prioridade: {t['priority']}")

    lines = ["> " + " · ".join(meta), "", "## Descrição", t["description"] or "_Ver título._", ""]
    lines += [
        "## Critérios de aceitação (iniciais)",
        f"> Versão final a gerar no refinement com `/definir-criterios {t['id']}` "
        "(depois disso o ticket recebe a label `refinado`).",
        "",
    ]
    report_epic = epic_of.get(t["id"], epic)
    for item in t["ca"]:
        if "`[devlog]`" in item or "`[relatorio]`" in item:
            extra = item.replace("`[devlog]`", "").replace("`[relatorio]`", "").strip(" ·")
            extra = f" {extra}" if extra else ""
            if "`[devlog]`" in item:
                lines.append(DEVLOG_LINE.format(id=t["id"], extra=extra))
            if "`[relatorio]`" in item:
                lines.append(REPORT_LINE.format(epic=report_epic, extra=""))
        else:
            lines.append(f"- [ ] {item}")
    lines += [
        "",
        "## Definition of Done",
        f"`docs/planeamento/definition-of-done.md` — base comum (§1) + {DOD_SECTION[dod_kind(t)]}.",
        "",
        "## Dependências",
        f"- {linkify(t['depends'], numbers)}" if t.get("depends") else "- Nenhuma",
    ]
    if t["kind"] == "epic":
        lines += ["", "## Tickets", "Ligados a este epic como sub-issues."]
    return "\n".join(lines) + "\n"


def do_labels(gh: Gh) -> None:
    print("== Labels")
    for name, (color, desc) in LABELS.items():
        gh.write(
            "label",
            "create",
            name,
            "--color",
            color,
            "--description",
            desc,
            "--force",
            "--repo",
            gh.repo,
        )
    print(f"  {len(LABELS)} labels criadas/atualizadas")


def do_milestones(gh: Gh, data: dict) -> None:
    print("== Milestones")
    existing = gh.read_json("api", f"repos/{gh.repo}/milestones?state=all&per_page=100") or []
    titles = {m["title"] for m in existing}
    for m in data["milestones"]:
        if m["title"] in titles:
            print(f"  = {m['title']} (já existe)")
            continue
        gh.write(
            "api",
            "-X",
            "POST",
            f"repos/{gh.repo}/milestones",
            "-f",
            f"title={m['title']}",
            "-f",
            f"due_on={m['due']}T23:59:59Z",
            "-f",
            "description=Ver docs/planeamento/planeamento.md",
        )
        print(f"  + {m['title']} (due {m['due']})")


def existing_issues(gh: Gh) -> dict[str, dict]:
    items = (
        gh.read_json(
            "issue",
            "list",
            "--repo",
            gh.repo,
            "--state",
            "all",
            "--limit",
            "1000",
            "--json",
            "number,title,url,id",
        )
        or []
    )
    found = {}
    for it in items:
        m = re.match(r"^\[([A-Z0-9-]+)\]", it["title"])
        if m:
            found[m.group(1)] = it
    return found


def do_issues(gh: Gh, data: dict) -> None:
    print("== Issues")
    ms_title = {m["key"]: m["title"] for m in data["milestones"]}
    tickets = data["tickets"]
    epic_of = {t["id"]: t["epic"] for t in tickets if t.get("epic")}
    found = existing_issues(gh)
    numbers = {k: v["number"] for k, v in found.items()}
    created: list[dict] = []

    epics = [t for t in tickets if t["kind"] == "epic"]
    ordered = epics + [t for t in tickets if t["kind"] != "epic"]
    for t in ordered:
        if t["id"] in found:
            print(f"  = {issue_title(t)} (#{found[t['id']]['number']})")
            continue
        args = [
            "issue",
            "create",
            "--repo",
            gh.repo,
            "--title",
            issue_title(t),
            "--body-file",
            "@BODY",
            "--milestone",
            ms_title[t["milestone"]],
        ]
        for label in t["labels"]:
            args += ["--label", label]
        url = gh.write(*args, body=build_body(t, epic_of, numbers))
        number = int(url.rstrip("/").rsplit("/", 1)[-1])
        numbers[t["id"]] = number
        created.append(t)
        print(f"  + #{number} {issue_title(t)}")
        if not gh.dry_run:
            time.sleep(1)  # evita limites secundários da API

    if gh.dry_run:
        print(f"  ({len(created)} issues seriam criados; sub-issues e dependências omitidos)")
        return

    found = existing_issues(gh)
    print("== Sub-issues (epic → tickets)")
    for t in tickets:
        if t["kind"] == "epic" or not t.get("epic") or t["epic"] not in found:
            continue
        try:
            gh.write(
                "api",
                "graphql",
                "-H",
                "GraphQL-Features: sub_issues",
                "-f",
                f"query={ADD_SUB_ISSUE}",
                "-f",
                f"parent={found[t['epic']]['id']}",
                "-f",
                f"child={found[t['id']]['id']}",
            )
        except RuntimeError as exc:
            if "already" not in str(exc).lower():
                print(f"  ! {t['id']}: {exc}")

    print("== Dependências (IDs → links)")
    for t in created:
        if t.get("depends"):
            gh.write(
                "issue",
                "edit",
                str(numbers[t["id"]]),
                "--repo",
                gh.repo,
                "--body-file",
                "@BODY",
                body=build_body(t, epic_of, numbers),
            )
    print(f"  {len(created)} issues criados")


def project_fields(gh: Gh, owner: str, number: int) -> tuple[str, dict[str, dict]]:
    res = gh.read_json(
        "api",
        "graphql",
        "-f",
        f"query={PROJECT_FIELDS_QUERY}",
        "-f",
        f"login={owner}",
        "-F",
        f"number={number}",
    )
    proj = res["data"]["user"]["projectV2"]
    return proj["id"], {f["name"]: f for f in proj["fields"]["nodes"] if f.get("name")}


def sprint_start(sprint: str) -> date:
    return SPRINT1_START + timedelta(weeks=int(sprint[1:]) - 1)


def do_project(gh: Gh, data: dict, owner: str, number: int) -> None:
    print("== GitHub Project")
    pid, fields = project_fields(gh, owner, number)
    wanted = {
        "Estimativa (h)": ["--data-type", "NUMBER"],
        "Prioridade": [
            "--data-type",
            "SINGLE_SELECT",
            "--single-select-options",
            "must,should,could",
        ],
    }
    if "Sprint" not in fields:
        opts = ",".join(f"S{i}" for i in range(1, N_SPRINTS + 1))
        wanted["Sprint"] = ["--data-type", "SINGLE_SELECT", "--single-select-options", opts]
    for name, extra in wanted.items():
        if name not in fields:
            gh.write(
                "project", "field-create", str(number), "--owner", owner, "--name", name, *extra
            )
            print(f"  + campo '{name}'")
    if gh.dry_run:
        print("  (dry-run: itens não adicionados)")
        return
    pid, fields = project_fields(gh, owner, number)

    def option(field: str, name: str) -> str | None:
        for o in fields.get(field, {}).get("options", []):
            if o["name"].lower() == name.lower():
                return o["id"]
        return None

    sprint_field = fields["Sprint"]
    iterations = {}
    if sprint_field["__typename"] == "ProjectV2IterationField":
        conf = sprint_field["configuration"]
        for it in conf["iterations"] + conf["completedIterations"]:
            iterations[it["startDate"]] = it["id"]

    found = existing_issues(gh)
    for t in data["tickets"]:
        issue = found.get(t["id"])
        if not issue:
            continue
        item = gh.read_json(
            "project",
            "item-add",
            str(number),
            "--owner",
            owner,
            "--url",
            issue["url"],
            "--format",
            "json",
        )
        base = ["project", "item-edit", "--id", item["id"], "--project-id", pid]
        if t.get("hours") is not None:
            gh.write(
                *base, "--field-id", fields["Estimativa (h)"]["id"], "--number", str(t["hours"])
            )
        if t.get("priority") and option("Prioridade", t["priority"]):
            gh.write(
                *base,
                "--field-id",
                fields["Prioridade"]["id"],
                "--single-select-option-id",
                option("Prioridade", t["priority"]),
            )
        if t.get("sprint") and t["kind"] != "epic":
            if iterations:
                it_id = iterations.get(sprint_start(t["sprint"]).isoformat())
                if it_id:
                    gh.write(*base, "--field-id", sprint_field["id"], "--iteration-id", it_id)
            elif option("Sprint", t["sprint"]):
                gh.write(
                    *base,
                    "--field-id",
                    sprint_field["id"],
                    "--single-select-option-id",
                    option("Sprint", t["sprint"]),
                )
        if "Status" in fields and option("Status", "Backlog"):
            gh.write(
                *base,
                "--field-id",
                fields["Status"]["id"],
                "--single-select-option-id",
                option("Status", "Backlog"),
            )
        print(f"  ✓ {t['id']}")
    if not option("Status", "Backlog"):
        print("  ! Status sem opção 'Backlog': configurar as colunas no Project (ver APLICAR.md)")


def do_ruleset(gh: Gh) -> None:
    print("== Ruleset da main")
    rules = gh.read_json("api", f"repos/{gh.repo}/rulesets") or []
    current = next((r for r in rules if r["name"] == "Proteger main"), None)
    path = str(HERE / "ruleset-main.json")
    if current:
        gh.write("api", "-X", "PUT", f"repos/{gh.repo}/rulesets/{current['id']}", "--input", path)
        print("  ~ ruleset 'Proteger main' atualizado")
    else:
        gh.write("api", "-X", "POST", f"repos/{gh.repo}/rulesets", "--input", path)
        print("  + ruleset 'Proteger main' criado")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--repo", default="Sparda120/Digital-Twin")
    p.add_argument("--project-owner", default="ArthurSimoesFerreira")
    p.add_argument("--project-number", type=int, default=2)
    p.add_argument("--data", default=str(HERE / "issues.json"))
    p.add_argument("--dry-run", action="store_true", help="mostra o que seria feito")
    for step in ("labels", "milestones", "issues", "project", "ruleset"):
        p.add_argument(f"--{step}", action="store_true")
    p.add_argument("--all", action="store_true", help="labels, milestones, issues e project")
    a = p.parse_args()

    if a.all:
        a.labels = a.milestones = a.issues = a.project = True
    if not any((a.labels, a.milestones, a.issues, a.project, a.ruleset)):
        p.error("escolhe pelo menos um passo (ou --all)")

    data = json.loads(Path(a.data).read_text(encoding="utf-8"))
    gh = Gh(a.repo, a.dry_run)
    try:
        if a.labels:
            do_labels(gh)
        if a.milestones:
            do_milestones(gh, data)
        if a.issues:
            do_issues(gh, data)
        if a.project:
            do_project(gh, data, a.project_owner, a.project_number)
        if a.ruleset:
            do_ruleset(gh)
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or str(exc)
        print(f"Erro: {detail}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
