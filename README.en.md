<p align="center"><img src="docs/img/banner.en.svg" alt="sovina: 15% lower cost per task on Sonnet 5.6, with the CLAUDE.md line alone, Claude Code 2.1.358" width="900"></p>

<p align="center"><a href="README.md">Português</a> · <b>English</b></p>

**sovina** is a Claude Code skill that spends fewer tokens without skipping checks. It comes with a local panel to see your own usage, and with the benchmark behind every number on this page. ("Sovina" is Portuguese for stingy.)

- [Result](#result) · [How it works](#how-it-works) · [Install](#install) · [Use](#use) · [Panel](#panel) · [New chat](#automatic-new-chat-optional) · [What you lose](#what-you-lose) · [Limits](#where-the-gain-is-smaller) · [Method](#how-it-was-measured) · [FAQ](#faq) · [Security](#security-and-privacy)

## Result

The `CLAUDE.md` line alone, against nothing. Claude Code 2.1.358 (the newest version on 2026-12-27), headless, effort `high`, 8 coding tasks, 20 repetitions (two runs of 10, pooled):

| | Sonnet 5.6 | Haiku 5.5 |
|---|---|---|
| Mean cost per task (USD), without → with | 0.0867 → 0.0732 | 0.0068 → 0.0055 |
| **Change in cost** (95% interval) | **−15%** (−19 to −12) | **−20%** (−23 to −17) |
| Reply tokens | −30% | −25% |
| Model requests | −17% | −26% |
| Tokens reread from cache | −20% | −30% |
| New lines of code | −50% | −39% |
| Passed the hidden tests, without · with (of 160) | 160 · 160 | 160 · 160 |

**How much you save depends on the task.** On Sonnet the gain came more from the 4 tasks written after tuning (−25%, −30 to −20) than from the 4 used for tuning (−7%, −12 to −2). Task by task, it ranged from +6% (more expensive) to −43%. On Haiku it was the other way round: −23% on the tuning tasks and −14% on the new ones. Opus was not measured on this version.

**One run can mislead.** The same test, repeated on the same day and version, gave −12% then −18% on Sonnet, and −22% then −17% on Haiku. The figures above pool both. The biggest gap was Haiku on the 4 new tasks: −21% in one run and −8% in the other. We do not know why, and the pooled 95% interval does not fully cover this variation between runs.

![What changes in each task](docs/img/metrics.en.svg)

![Cost per task](docs/img/tasks.en.svg)

## How it works

![How it works](docs/img/how.en.svg)

A coding task takes several model requests, and each one resends the system prompt, the tools and the conversation. With the line, the model batches reads into one request, writes less and builds only what was asked: fewer requests, fewer rereads, less output.

**1. One line in `CLAUDE.md`**

```
Be concise and follow YAGNI: batch independent tool calls, and build only what was asked. Reply in the user's language.
```

This is what produces the figures above. On first use `/sovina` asks before saving; if you pick `full`, it saves this line prefixed `sovina: full.`. The last sentence keeps replies in your language.

**2. Optional: remove `Artifact`, in the project's `.claude/settings.json`**

```json
{"permissions": {"deny": ["Artifact"]}}
```

This only helps if your session loads the `Artifact` tool, which takes about 10,000 tokens per request in 2.1.358 (20,000 in 2.1.268). In our tests a plain headless terminal did not load it, in 2.1.268 or 2.1.358; it showed up in sessions started by the desktop app, not in all of them, and in 1 of the 2 interactive terminal sessions (2.1.268) we checked. `/sovina profile` checks before changing anything.

## Install

You need Claude Code. The panel needs Python 3 (tested with 3.11 on Windows).

Download the repository (**Code** > **Download ZIP**, or `git clone`) and, inside the folder:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse -Force skills\sovina "$HOME\.claude\skills\"
```

```bash
mkdir -p ~/.claude/skills && cp -r skills/sovina ~/.claude/skills/
```

The first block is for Windows PowerShell, the second for macOS and Linux. For Codex copy to `~/.agents/skills/` (only the line and the shortcut list apply there).

Then run `/sovina`, answer the first-use question and start a new session. The profile (`/sovina profile`) is optional.

## Use

On first use, sovina asks whether it should stay **always on** and at which level. The answer becomes one `sovina:` line in `~/.claude/CLAUDE.md` (Codex: `~/.codex/AGENTS.md`), and it does not ask again. Only the `full` level was measured.

| Level | What changes |
|---|---|
| `lite` | builds it as asked and names the smaller option in one line |
| `full` (default) | builds only what was asked |
| `ultra` | also proposes cutting what the need does not justify, and waits |

In a test with an over-scoped request (export four formats for someone who only uses Excel), `ultra` always stopped and proposed a cut. `lite`, `full` and even sovina set to `off` built all four and suggested CSV: there is hardly any difference between them in that case. Since `ultra` waits for an answer, do not use it in unattended runs.

| Command | What it does |
|---|---|
| `/sovina` | applies the savings in the current session |
| `/sovina lite`, `full` or `ultra` | uses that level for this session only, changing no file |
| `/sovina level` | asks again whether it stays always on, and at which level |
| `/sovina profile` | says what you lose, shows the JSON and applies it only after you say yes |
| `/sovina profile off` | undoes the profile in the project |
| `/sovina panel` | builds the usage panel |
| `/sovina debt` | lists shortcuts marked `shortcut:` in the code, with each limit and when to upgrade |
| `stop sovina` | turns it off |

To uninstall: delete `skills/sovina`, remove the `sovina:` line from `CLAUDE.md` and the `Artifact` entry from `settings.json` (or run `/sovina profile off` first).

## Panel

![Panel with example data](docs/img/panel.en.png)

<sub>Screenshot with made-up data from `docs/demo_panel.py`.</sub>

One HTML file, built on your computer from Claude Code transcripts: estimated cost, requests, sessions, first-request context, cost per day and token type, by model, most used tools, what the profile would have saved (only if `Artifact` was loaded), and before and after a date. It counts subagents and `advisor` calls. On the Sonnet 5 runs its cost matched Claude Code's own.

```bash
python ~/.claude/skills/sovina/panel.py --days 30 --lang en
```

| Option | Purpose |
|---|---|
| `--days 30` | period; `0` is everything |
| `--split 2026-12-24` | compare before and after the date |
| `--exclude TEXT` | skip folders whose path contains the text (repeatable) |
| `--out file.html` | where to write |

The before and after view is observation only: your tasks change between periods.

## Automatic new chat (optional)

Not part of sovina. It is the [claude-auto-handoff](https://github.com/alexknowshtml/claude-auto-handoff) mod (MIT), by another author. When the context passes a limit, Haiku writes a brief, the chat is cleared and carries on by itself. It needs a Claude Code build with mods: it worked in the desktop app (2.1.358); the 2.1.268 terminal has none.

One test in the app, Sonnet 5.6, reading six large files in order, limit 140k:

| | without | with |
|---|---|---|
| Chat switches | 0 | 2 |
| Model requests | 9 | 15 |
| Cache write tokens | 206k | 327k |
| Cache read tokens | 1.25M | 1.17M |
| Output tokens | 1.8k | 3.6k |
| Six codes and the agreed word | correct | correct |

**On this short task switching cost about 40% more**, not counting the Haiku briefs: each new chat writes the base context again and rereads files. One run each, in different folders. Savings on long conversations were **not measured**.

Before using it:

- It also replaces auto-compaction. A chat already over the limit is cleared on its next message; the old conversation stays on disk.
- By default it opens a page server (`tailscale:3846`). Leave the `viewer` field blank to turn it off.
- The limit comes from `AUTO_HANDOFF_TOKENS`. After two switches in a row with no message from you, it pauses.

Installation is in the mod's README.

## What you lose

The line in `CLAUDE.md` removes no feature. The profile removes one, only in the project where you apply it:

| Situation | Publish artifacts | Sync designs |
|---|---|---|
| Without the profile | works | works |
| With the profile | **does not work** | works |

- **If you publish artifacts in this project, do not apply the profile.** The line still applies.
- **To go back:** `/sovina profile off` and a new session.
- **You cannot have both** (tested on 2.1.268): the saving comes from the tool definition not being sent. We tried deferring the load (`ENABLE_TOOL_SEARCH`) and the request did not shrink.

## Where the gain is smaller

- **It depends on the task.** On Sonnet 5.6 one group of tasks gave −25% and the other −7%.
- **Long sessions** and projects with many plugins and MCP servers were not measured.
- **Subscriptions (Pro, Max).** Figures are API price. We do not know how they change your usage limit.
- **Not measured:** cost in the interactive terminal, the line in the desktop app, Opus on 2.1.358, Codex, Fable.
- **The skill itself was not measured.** What was measured is the line in `CLAUDE.md`, alone or with `settings.json`. In earlier tests, long versions of the skill cost the same or more.

## How it was measured

![All measurements](docs/img/results.en.svg)

- **Setup:** headless, no MCP and no user plugins or personal instructions; cache warmed first. For the 2.1.358 runs the desktop app's environment variables were removed, so they behave like a plain terminal. There are two runs: one with the executable bundled in the app, one with the terminal's after updating it.
- **Project:** a made-up shop in Python, 45 modules, generated by the script.
- **Tasks:** four used while tuning the skill, four written afterwards. Prompts were in Portuguese.
- **Correctness:** each task has a hidden test.
- **Comparison:** paired by repetition, 95% interval (Student t).
- **Cost:** transcript tokens at API list price, subagents included.

| Model | Tasks | Variant | Cost against nothing | Passed |
|---|---|---|---|---|
| Sonnet 5.6 | 8 (20 repetitions) | **line only** | **−15%** (±1.8) | 160/160 |
| Sonnet 5.6 | 4 development | line only | −7% (±2.5) | 80/80 |
| Sonnet 5.6 | 4 held out | line only | −25% (±2.5) | 80/80 |
| Haiku 5.5 | 8 (20 repetitions) | **line only** | **−20%** (±1.4) | 160/160 |

`±` is the standard error.

### With `Artifact` loaded

From here to the end of this section, everything was measured on 2.1.268 started from inside the desktop app. Those runs inherited the app's variables, which make `Artifact` load. The bigger cuts only apply to sessions like that. On the 8 tasks the profile denied `Artifact` and `DesignSync`; denying only `Artifact` gives the same request size.

| Model | Tasks | Variant | Cost against nothing | Passed |
|---|---|---|---|---|
| Sonnet 5.6 | 8 (4 repetitions) | line and profile | −21% (±2.5) | 32/32 |
| Sonnet 5.6 | 4 development | line and profile | −18% (±4.4) | 16/16 |
| Sonnet 5.6 | 4 held out | line and profile | −24% (±2.2) | 16/16 |
| Sonnet 5 | 4 development (6 repetitions) | line only | −10% (±3.6), weak | 24/24 |
| Sonnet 5 | 4 development | profile only | −8% (±3.3), not proven | 24/24 |
| Sonnet 5 | 4 development | line and profile | −24% (±2.4) | 24/24 |
| Sonnet 5 | 4 held out | line and profile | −29% (±2.8) | 24/24 |

In the last row one run without sovina started a subagent; without it the gain is 25%.

### By model and effort

![Cost change by model and effort](docs/img/models.en.svg)

The same 8 tasks, 4 repetitions, line and profile against nothing. With `Artifact` loaded. `high` is the effort Claude Code 2.1.268 used by default here; `medium` and `low` were set with `--effort`.

**How to read the table:**

- **USD per task, without → with:** mean cost of one task without sovina and with it.
- **Cost with sovina:** the difference between the two, with the 95% interval.
- **Passed, without · with:** how many of the 32 runs passed the hidden test, without sovina and with it. `32 · 32` means both got everything right.

So many `32 · 32` show that these 8 tasks are easy: they measure cost, but barely help to compare quality. That is what the [hard tasks](#hard-tasks) are for.

| Model | Effort | USD per task, without → with | Cost with sovina (95% CI) | Passed, without · with |
|---|---|---|---|---|
| Haiku 5.5 | high | 0.0076 → 0.0056 | **−26%** (−32 to −21) | 32 · 32 |
| Haiku 5.5 | medium | 0.0065 → 0.0050 | **−22%** (−34 to −11) | 31 · 32 |
| Haiku 5.5 | low | 0.0056 → 0.0047 | **−16%** (−21 to −12) | 31 · 32 |
| Sonnet 5.6 | high | 0.112 → 0.089 | **−21%** (−29 to −13) | 32 · 32 |
| Sonnet 5.6 | medium | 0.101 → 0.083 | **−18%** (−22 to −14) | 32 · 32 |
| Sonnet 5.6 | low | 0.102 → 0.083 | **−19%** (−28 to −10) | 32 · 32 |
| Opus 5.6 | high | 0.169 → 0.144 | **−15%** (−23 to −7) | 32 · 32 |
| Opus 5.6 | medium | 0.172 → 0.128 | **−25%** (−30 to −20) | 32 · 32 |
| Opus 5.6 | low | 0.167 → 0.129 | **−22%** (−37 to −8) | 32 · 32 |

**Which effort to use** with sovina, against `high`, from what was measured on short tasks:

| Model | Suggestion | Cost against `high` (95% CI) |
|---|---|---|
| Sonnet 5.6 | `medium` | −6% (−13 to 0): a small gain, close to noise |
| Opus 5.6 | `medium` | −11% (−20 to −2) |
| Haiku 5.5 | `low` | −17% (−23 to −10), on a task that costs under one cent |

- **For long or hard tasks, stay on `high`:** none of this was measured on them, and at lower effort the model checks its own work less.
- **The Haiku and Opus levels ran at different times**; the Sonnet levels ran together.
- **A first Sonnet run was thrown away.** The long folder names of the test made the model write outside the project, which raised cost and caused failures. Folders now have short names, Sonnet was measured again at all three levels and no call left the project. Haiku and Opus had no such call in those runs. In the second 2.1.358 run, 9 calls named a path outside the project: the same folder written the Git Bash way, or a checking script in the temp folder.
- **Fable 5.2 was not measured:** on the plan used it requires usage credits.

### Hard tasks

To see whether sovina lowers quality, we wrote 4 more demanding tasks, with crossing rules and edge cases: an ambiguous price format, coupon rules with an expiry date, stock reservations that expire, and shipping by weight. Each hidden test was checked first: it fails on the untouched project and passes with a correct solution.

| Model | USD per task, without → with | Cost with sovina (95% CI) | Passed, without · with (of 16) |
|---|---|---|---|
| Haiku 5.5 | 0.0102 → 0.0083 | **−18%** (−27 to −9) | 16 · 16 |
| Sonnet 5.6 | 0.146 → 0.116 | **−21%** (−23 to −18) | 16 · 16 |

Measured with `Artifact` loaded. **All passed, with and without.** Sovina made nothing worse on these tasks, but we still do not know what happens on a task the model usually gets wrong: none of these was hard enough for that. Opus was not measured here.

To run it again (uses your Claude Code account and real usage):

```bash
cd bench
python bench.py run dev dev.json 10 none line=line.md
python bench.py run holdout new.json 10 none line=line.md
```

`SOVINA_BENCH_MODEL` picks the model, `SOVINA_BENCH_EFFORT` the effort and `SOVINA_BENCH_CLI` another Claude Code install. The script removes `CLAUDE*` variables, so it does not repeat the runs with `Artifact` loaded. Raw results are in [bench/results.csv](bench/results.csv); `python docs/charts.py` redraws the charts from them.

## FAQ

**Does quality drop?** Of the 1424 runs in the results file, 1422 passed; the 2 failures were Haiku without sovina, from errors in the code. The tasks are small, so this is no guarantee for a large project.

**Why not just ask the model to talk less?** The reply is a small share of the cost. The line also asks for batched reads and only what was asked, which is what cuts the number of requests.

**Why does the profile remove only `Artifact`?** It is the definition that weighs. Removing `DesignSync` and others barely changed the request size.

**Does it work with Opus?** Only measured with `Artifact` loaded (−15% to −25%). The line alone was not measured on Opus.

**Does it send data anywhere?** No. Neither the skill nor the panel uses the network.

## Security and privacy

Text and standard-library Python only: no hooks, MCP, telemetry or installer. The panel uses dates, model names, usage numbers and tool names; it never copies conversation text, file paths or project names. See [SECURITY.md](SECURITY.md) and [PRIVACY.md](PRIVACY.md).

## Repository

```
skills/sovina/   the skill: SKILL.md, profile.md, debt.md, panel.py
bench/           benchmark and raw results
docs/            images and the scripts that make them
tests/           panel test (python tests/test_panel.py)
```

## License and credits

MIT. sovina reuses ideas and passages from other open projects, listed in [NOTICE.md](skills/sovina/NOTICE.md). Changes in [CHANGELOG.md](CHANGELOG.md).
