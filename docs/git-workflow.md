# Fluxo Git — commits, PRs e proteção da `main`

> Complementa `.claude/skills/`. Define a convenção de commits, o template de PR, as skills `commit` e `pull-request` (ativadas por linguagem natural) e as regras de proteção da `main`.

---

## 1. Fluxo resumido

```
main (protegida)
  └── <tipo>/<ID>-<slug>          ex.: feat/F2-04-fdb-arp-hosts
        commits  → skill commit        ("faz commit disto")
        push     → só para a branch
        PR       → skill pull-request  ("abre o PR")
        CI verde + 1 aprovação do outro membro
        squash merge (feito por um humano no GitHub)
```

**Nomes de branch:** `<tipo>/<ID>-<slug-curto>`. Exemplos: `feat/F1-01-gns3-auth`, `docs/F2-S1-adr-provisionamento`, `fix/BUG-12-timeout-x460`.

---

## 2. Convenção de commits

Mantém o estilo atual do repo (Conventional Commits em PT-PT, verbo no presente: "adiciona", "corrige"), acrescentando o ID do ticket como scope.

```
<tipo>(<ID>): <resumo, minúsculas, ≤ 72 caracteres, sem ponto final>

<corpo opcional: o quê e porquê, linhas ≤ 72>

Refs: #<nº do issue>
```

| Tipo | Uso |
|---|---|
| `feat` | funcionalidade nova |
| `fix` | correção de bug |
| `refactor` | mudança de código sem mudar comportamento |
| `test` | só testes |
| `docs` | devlog, ADRs, README, relatório |
| `perf` | desempenho |
| `ci` | GitHub Actions, ruff, pytest config |
| `chore` | dependências, limpeza, ficheiros de config |

Sem ticket associado (raro): scope = área, ex. `ci(deps): …`.

**Exemplo:**
```
feat(F2-04): adiciona inferência de hosts a partir de FDB e ARP

Cruza MAC→porta (show fdb) com MAC→IP (show iparp) e ignora MACs
aprendidos em portas com vizinho LLDP, para não criar hosts falsos
nos uplinks entre switches.

Refs: #23
```

Ficheiro de apoio no repo: `.gitmessage` (configurável com `git config commit.template .gitmessage`).

---

## 3. Template de PR (`.github/pull_request_template.md`)

```markdown
## Ticket
Closes #<nº> · <ID> — <título do ticket>

## Porquê
<!-- Problema ou objetivo. Porque é que esta mudança é necessária agora? Ligar ao ADR se existir. -->

## O quê
<!-- Lista curta do que muda (ficheiros/módulos principais). -->

## Como
<!-- Abordagem técnica e decisões tomadas durante a implementação. Alternativas rejeitadas, se relevante. -->

## Testes
**Automatizados**
- [ ] `ruff check .` · `ruff format --check .`
- [ ] `pytest -q` → <nº> passed
- Testes novos: <lista>

**Manuais / lab**
<!-- Comandos executados, ambiente (lab físico, EXOS-VM, projeto GNS3 de teste) e resultado. -->

## Possíveis efeitos secundários
<!-- Escopo de não-regressão (ver definition-of-done.md §3): o que pode ser afetado e como foi verificado.
     Mudanças em .env, dependências, formato de dados, comandos CLI ou comportamento da réplica. -->

## Evidência
<!-- Logs, prints do GNS3/dashboard, quando aplicável. -->

## Checklist
- [ ] Critérios de aceitação do ticket cumpridos
- [ ] Definition of Done do tipo cumprida
- [ ] Progresso registado em `docs/devlog.md`
- [ ] Sem credenciais, IPs sensíveis ou ficheiros com copyright
- [ ] README / `.env.example` / docs atualizados se necessário
```

Como o merge é **squash**, o **título do PR** passa a ser a mensagem do commit na `main`. Por isso o título segue a mesma convenção: `<tipo>(<ID>): <resumo>`.

---

## 4. Skill `commit` (ativação natural)

**Ativa-se quando:** o utilizador pede para commitar em linguagem natural ("faz commit", "commita isto", "guarda as alterações no git", "commit these changes") ou invoca `/commit`.

### Input
- Alterações no working tree (staged ou não).
- Opcional: ID do ticket e indicações ("só os testes", "separa em dois commits").

### Passos
1. **Branch:** se estiver na `main`, **não commita**. Propõe criar `<tipo>/<ID>-<slug>` a partir do ticket e muda para ela.
2. **Ticket:** deduz o ID pelo nome da branch; se não conseguir, pergunta.
3. **Inspeção:** `git status`, `git diff` (e `--staged`). Bloqueia e avisa se aparecer `.env`, credenciais, ficheiros grandes/binários ou ficheiros com copyright.
4. **Qualidade:** corre `ruff check .`, `ruff format --check .` e `pytest -q`. Se falhar, mostra o erro e pergunta se corrige primeiro (não commita código partido sem confirmação explícita).
5. **Agrupamento:** se as alterações misturarem assuntos (ex.: feature + refactor + devlog), propõe commits separados.
6. **Mensagem:** gera segundo a convenção da secção 2, com `Refs: #<nº>` (obtido via `gh issue list --search "<ID> in:title"`).
7. **Confirmação:** mostra ficheiros + mensagem(ns) e só commita depois do "ok".
8. **Push (opcional):** oferece `git push -u origin <branch>`. Nunca para a `main`, nunca `--force` sem pedido explícito.
9. Se o ticket parecer terminado, sugere `/registar-devlog <ID>` e depois abrir o PR.

### Output
Commit(s) criados na branch do ticket + resumo (hash, mensagem, resultado dos testes).

### Esqueleto `SKILL.md`
```markdown
---
name: commit
description: Cria commits no repositório Digital Twin seguindo a convenção do projeto (<tipo>(<ID>): resumo em PT-PT, com Refs ao issue). Usar SEMPRE que o utilizador pedir para fazer commit, commitar, guardar alterações no git ou "commit these changes", mesmo sem /commit. Nunca commita nem faz push na main.
---

# Commit

1. Se a branch atual for `main`, não commites: propõe criar `<tipo>/<ID>-<slug>` e muda para ela.
2. Deduz o ID do ticket pelo nome da branch; se não der, pergunta.
3. Lê `git status` e `git diff`. Recusa adicionar .env, credenciais, binários grandes ou ficheiros com copyright.
4. Corre `ruff check .`, `ruff format --check .` e `pytest -q`. Se falhar, mostra e pergunta antes de continuar.
5. Se as alterações misturarem assuntos, propõe commits separados.
6. Escreve a mensagem segundo docs/git-workflow.md §2 (tipo, scope = ID, resumo ≤ 72 caracteres, corpo com o porquê, `Refs: #<nº>`).
7. Mostra ficheiros e mensagem; só commita após confirmação.
8. Oferece `git push -u origin <branch>`. Nunca faças push para main nem uses --force sem pedido explícito.
9. Se o ticket parecer concluído, sugere /registar-devlog e abrir o PR.
```

---

## 5. Skill `pull-request` (ativação natural)

**Ativa-se quando:** o utilizador pede um PR em linguagem natural ("abre o PR", "cria um pull request", "manda isto para review", "open a PR") ou invoca `/pull-request`.

### Input
- Branch atual (com commits à frente da `main`).
- Opcional: reviewer, indicação de draft.

### O que a skill lê
1. `git log main..HEAD` e `git diff main...HEAD --stat`.
2. O issue do ticket (pelo ID da branch): descrição e **critérios de aceitação** (gerados pelo `/definir-criterios`).
3. `docs/planeamento/definition-of-done.md` §3, para preencher **Possíveis efeitos secundários** a partir do escopo tocado.
4. `docs/devlog.md`: confirma se há entrada para o ticket (se não houver, propõe `/registar-devlog` primeiro).
5. ADRs referenciados pelo ticket (para o "Porquê").

### Passos
1. Garante que não está na `main` e que a branch está atualizada com a `main` (propõe `git rebase origin/main` ou merge se estiver atrasada).
2. Corre `ruff` e `pytest`, guardando os números para a secção Testes.
3. Verifica os CA do issue um a um: marca os cumpridos e lista os que faltam. Se faltar algum, propõe abrir como **draft**.
4. Preenche o template da secção 3 (Porquê, O quê, Como, Testes, Possíveis efeitos secundários, Evidência, Checklist), **sem inventar testes que não correram**.
5. Título: `<tipo>(<ID>): <resumo>` (vai ser a mensagem do squash merge).
6. Mostra o PR completo e pede confirmação.
7. `git push -u origin <branch>` e `gh pr create --base main --title … --body-file … --reviewer <outro membro> [--draft]`, com as labels do issue.
8. **Nunca faz merge** (o merge é humano, depois de aprovação e CI verde).

### Output
PR aberto (link), reviewer atribuído, issue ligado com `Closes #<nº>`, e lista de pendentes se ficou em draft.

### Esqueleto `SKILL.md`
```markdown
---
name: pull-request
description: Abre um pull request no repositório Digital Twin com o template do projeto (Porquê, O quê, Como, Testes, Possíveis efeitos secundários, Evidência, Checklist), ligado ao issue do ticket. Usar SEMPRE que o utilizador pedir para abrir/criar um PR, pull request, mandar para review ou "open a PR", mesmo sem /pull-request. Nunca faz merge.
---

# Pull request

1. Recusa abrir PR a partir da `main`. Confirma que a branch está atualizada com origin/main.
2. Lê `git log main..HEAD`, `git diff main...HEAD --stat`, o issue do ticket (ID pelo nome da branch) e os seus critérios de aceitação.
3. Corre `ruff check .`, `ruff format --check .` e `pytest -q`.
4. Verifica cada critério de aceitação; se faltar algum, propõe PR em draft e lista o que falta.
5. Confirma que há entrada no devlog para o ticket; se não, sugere /registar-devlog primeiro.
6. Preenche .github/pull_request_template.md. Em "Possíveis efeitos secundários" usa o mapa de não-regressão de docs/planeamento/definition-of-done.md §3 para as áreas tocadas. Não inventes testes.
7. Título `<tipo>(<ID>): <resumo>`. Body com `Closes #<nº>`.
8. Mostra tudo e só cria após confirmação: `gh pr create --base main --reviewer <outro membro>` (+ `--draft` se aplicável).
9. Nunca faças merge nem aproves o PR.
```

---

## 6. Ativação natural: como garantir

As skills são escolhidas automaticamente pelo assistente com base no campo **`description`** do `SKILL.md`. Por isso as descrições acima incluem as frases típicas ("faz commit", "abre o PR", em PT e EN) e a palavra **SEMPRE**.

Para reforçar, um **`CLAUDE.md` na raiz do repo** (carregado automaticamente pelo Claude Code em todas as sessões nessa pasta):

```markdown
# Regras do repositório Digital Twin

## Git
- Para qualquer commit usa a skill `commit`; para qualquer pull request usa a skill `pull-request`, mesmo que o pedido não use /.
- Nunca commits nem faças push diretamente para `main`. Trabalha sempre numa branch `<tipo>/<ID>-<slug>`.
- Nunca faças merge de PRs nem uses `git push --force` sem pedido explícito.
- Mensagens de commit e títulos de PR: `<tipo>(<ID>): <resumo>` em PT-PT (ver docs/git-workflow.md).

## Processo
- Ao concluir um ticket, sugere `/registar-devlog <ID>`.
- Testes com escrita (sync, provisionamento, simulação) só contra projetos GNS3 de teste ou a réplica, nunca contra a rede física.
- Planeamento em docs/planeamento/; Definition of Done em docs/planeamento/definition-of-done.md.
```

**Camada extra opcional:** um hook em `.claude/settings.json` (PreToolUse no Bash) que bloqueia comandos `git push … main` e `git commit` quando a branch atual é `main`. Não é obrigatório porque o GitHub já bloqueia (secção 7), mas evita o erro mais cedo.

---

## 7. Proteção da `main` (GitHub Ruleset)

**Regras pedidas:**
1. Não é possível fazer merge sem **pelo menos 1 aprovação**.
2. Não é possível fazer **push direto** nem **merge direto** para a `main` (tudo via PR).

**Regras adicionais recomendadas:** CI obrigatório e verde, aprovação invalidada quando há commits novos, conversas resolvidas, sem force-push nem eliminação da branch, só squash merge, **sem exceções (nem para admins)**.

> Quem cria: o **dono do repo (Sparda120)** ou um admin. Rulesets são gratuitos em repositórios públicos; num repo privado exigem GitHub Pro/Team.

### Opção A — Interface
Settings → Rules → Rulesets → **New branch ruleset**:
- Name: `Proteger main` · Enforcement: **Active** · Bypass list: **vazia**
- Target branches: **Include default branch**
- ✔ Restrict deletions
- ✔ Block force pushes
- ✔ Require a pull request before merging
  - Required approvals: **1**
  - ✔ Dismiss stale pull request approvals when new commits are pushed
  - ✔ Require approval of the most recent reviewable push
  - ✔ Require conversation resolution before merging
  - Allowed merge methods: **Squash**
- ✔ Require status checks to pass
  - ✔ Require branches to be up to date before merging
  - Checks: `Lint & Code Style`, `Unit Tests (Python 3.11)`, `Unit Tests (Python 3.12)`

### Opção B — `gh` CLI
Ficheiro `ruleset-main.json`:
```json
{
  "name": "Proteger main",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {
    "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": false,
        "require_last_push_approval": true,
        "required_review_thread_resolution": true,
        "allowed_merge_methods": ["squash"]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "Lint & Code Style" },
          { "context": "Unit Tests (Python 3.11)" },
          { "context": "Unit Tests (Python 3.12)" }
        ]
      }
    }
  ]
}
```

```bash
gh api -X POST repos/Sparda120/Digital-Twin/rulesets --input ruleset-main.json
```

Os nomes dos checks vêm de `.github/workflows/ci.yml`; se os jobs mudarem de nome, o ruleset tem de ser atualizado.

### Verificação (critérios de aceitação do F1-07)
- `git push origin main` com um commit de teste → **rejeitado**
- PR sem aprovação → botão de merge bloqueado
- PR aprovado mas com CI vermelho → merge bloqueado
- Novo commit depois da aprovação → aprovação invalidada

### Nota para equipa de 2
O autor nunca pode aprovar o próprio PR, por isso **cada PR precisa do outro membro**. Se um estiver indisponível vários dias, os merges ficam parados. É intencional, mas convém combinar um tempo máximo de review (ex.: 24 h) no refinement.
