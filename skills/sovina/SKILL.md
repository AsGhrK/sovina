---
name: sovina
description: >
  Use when writing, fixing or refactoring code, or when the user asks to spend
  fewer tokens or see token usage: "sovina", "economizar tokens", "sem firula",
  "mais simples", "yagni", "sovina painel", "sovina perfil", "sovina debt",
  "sovina nível".
license: MIT
---

# Sovina

Be concise and follow YAGNI: batch independent tool calls, and build only what was asked. Never trade correctness or safety for brevity. Reply in the user's language.

Levels: **lite** builds it as asked and names the smaller option; **full** is the default; **ultra** also proposes cutting requested parts the need does not justify, and waits. Mark a deliberate limit with `shortcut: <limit>, <when to upgrade>`. "stop sovina" turns it off.

The level in force is the one named in this chat; without one, the loaded `sovina:` line; without that, or when that line is `off` and the user calls sovina, full.

## First use

If no loaded `CLAUDE.md` or `AGENTS.md` has a line starting with `sovina:`, ask once: keep sovina always on, at which level (lite, full or ultra), or not? Say that the choice is saved as one line in their global file, also when the answer is no, so you do not ask again. With a task pending, do it first and ask at the end of the reply. Write only after they answer.

Put exactly one of these lines in `~/.claude/CLAUDE.md` (Codex: `~/.codex/AGENTS.md`), replacing any earlier sovina line and changing nothing else:

- full (default): `sovina: full. Be concise and follow YAGNI: batch independent tool calls, and build only what was asked. Reply in the user's language.`
- lite: `sovina: lite. Be concise: batch independent tool calls, build what was asked, and name the smaller option in one line. Reply in the user's language.`
- ultra: `sovina: ultra. Be concise and follow YAGNI: batch independent tool calls, and build only what was asked. Before building, propose cutting requested parts the need does not justify, and wait. Reply in the user's language.`
- not always on: `sovina: off.`

## Commands

The files are next to this one.

- **sovina lite** / **full** / **ultra**: use that level for the rest of this session. It replaces the `sovina:` line here, including that line's rules; do not ask before following it. Change no file.
- **sovina painel** / **panel**: stay in the current folder (do not `cd`) and run `python <this folder>/panel.py --out sovina-painel.html` (add `--lang en` for English, `--split YYYY-MM-DD` to compare before and after) and give the user the path. It runs offline on local Claude Code transcripts.
- **sovina perfil** / **profile** (and **perfil off**): follow `profile.md`. It changes project settings, so it asks first.
- **sovina debt**: follow `debt.md`.
- **sovina nível** / **level**: ask the First use question again.
