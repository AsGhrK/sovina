# Segurança / Security

## O que a skill faz e não faz

- A skill é texto e um script (`skills/sovina/panel.py`), Python da biblioteca padrão.
- Sem rede, sem telemetria, sem hooks, sem servidor MCP, sem `allowed-tools`, sem comandos `!` no `SKILL.md`, sem instalador.
- `bench/bench.py` não faz parte da skill: serve para repetir o teste, chama `claude -p` várias vezes (usa a rede pelo Claude Code e gasta uso) e apaga e recria pastas dentro de `SOVINA_BENCH_DIR`.
- `docs/charts.py` e `docs/demo_panel.py` só geram as imagens do README; não fazem parte da skill.
- `panel.py` lê os registros locais do Claude Code e grava um único arquivo HTML, sem scripts nem recursos externos.
- `sovina perfil` só acrescenta uma entrada em `permissions.deny` do projeto, e só depois do seu sim. `sovina perfil off` a remove.

Leia os arquivos antes de instalar, como em qualquer skill. Fixe um commit se quiser saber o que roda.

## Relatar um problema

Use o relato privado de vulnerabilidade do GitHub ("Security" > "Report a vulnerability"). Não cole trechos de conversas reais. Só a versão mais recente recebe correção.

## English

- The skill is text plus one script (`skills/sovina/panel.py`), Python standard library only.
- No network, no telemetry, no hooks, no MCP server, no `allowed-tools`, no `!` commands in `SKILL.md`, no installer.
- `bench/bench.py` is not part of the skill: it repeats the benchmark, runs `claude -p` many times (network through Claude Code, real usage) and deletes and recreates folders under `SOVINA_BENCH_DIR`.
- `docs/charts.py` and `docs/demo_panel.py` only make the README images; they are not part of the skill.
- `panel.py` reads local Claude Code transcripts and writes one HTML file, with no scripts or external resources.
- `sovina profile` only adds one entry to the project's `permissions.deny`, and only after you say yes. `sovina profile off` removes it.

Read the files before installing, as with any skill. Pin a commit if you want to know what runs.

Report through GitHub private vulnerability reporting ("Security" > "Report a vulnerability"). Do not paste real conversation excerpts. Only the latest version is fixed.
