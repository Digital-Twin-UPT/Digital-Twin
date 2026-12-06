---
name: escrever-relatorio
description: Escreve ou atualiza o capítulo do relatório final do projeto Digital Twin correspondente a um epic, a partir dos ADRs, do devlog e das issues fechadas. Usar ao fechar um epic, em tickets de relatório, quando o utilizador diz "escreve o relatório da fase X", "atualiza o capítulo" ou invoca /escrever-relatorio <EPIC>.
---

# Escrever capítulo do relatório

Argumento: ID do epic (ex.: `E3`) ou de um ticket de relatório (ex.: `INT-02`). Indicações extra são opcionais.

## 1. Mapear
- `mapa-capitulos.md` (nesta pasta): capítulo(s) alvo, ficheiro(s) em `docs/relatorio/`, ADRs e intervalo de datas.

## 2. Ler fontes
- ADRs da fase em `docs/decisions/`.
- Entradas de `docs/devlog.md` no intervalo do epic.
- Issues fechadas do epic e respetivos critérios de aceitação (`gh issue list --state closed --milestone "<milestone>" --json number,title,body`).
- Código relevante: estrutura de `src/`, assinaturas e docstrings principais (não colar código longo).
- Evidências: `benchmarks/`, `docs/evidencias/`, resultados de testes.
- Capítulos já escritos em `docs/relatorio/` (coerência, sem repetir) e `docs/relatorio/referencias.md`.
- Para os cap. 1–2: proposta do projeto (`docs/` ou fornecida pelo utilizador) e referências bibliográficas.

## 3. Estrutura primeiro
- Propõe os subtítulos da secção e espera validação.

## 4. Escrever
- PT-PT, registo académico, 3.ª pessoa ou impessoal.
- Fluxo por secção: **contexto → decisão (citar ADR) → implementação → validação e resultados**.
- Só factos presentes nas fontes. O que faltar fica como `> TODO: …` (ex.: medição em falta, figura em falta).
- Números com unidade e origem (ex.: "969 bytes em 3,30 s no X460-24t, devlog 05/12/2026").
- Referências: `[n]` com entrada em `docs/relatorio/referencias.md`.
- Se o epic alterou a arquitetura, propõe a atualização do cap. 3.

## 5. Pendentes
No fim do ficheiro:
```markdown
---
### Pendentes
- [ ] Figuras: <lista, com sugestão de tipo (PlantUML sequência, C4, gráfico)>
- [ ] TODOs: <lista>
- [ ] Referências a confirmar: <lista>
```

## 6. Gravar
- Mostra o rascunho e grava após confirmação.
- Atualiza o estado do capítulo em `docs/relatorio/README.md` (`rascunho`).
- Sugere commitar com a skill `commit` (`docs(<ID>): escreve secção <n> do relatório`).

## Output
Ficheiro do capítulo + resumo no chat: secções escritas, nº aproximado de palavras e pendentes.
