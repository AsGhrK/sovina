# Changelog

## 7.1 (2026-12-27)

`/sovina lite`, `full` and `ultra` are now commands that change the level for the session. Before, with the `ultra` line saved, `/sovina full` was ignored in 2 of 3 runs; after the change it was followed in 9 of 9, and in 3 of 3 when sent alone before the task. The level named in the chat now wins over the saved line. The measured `full` line is unchanged.

## 7.0 (2026-12-24)

Renamed from `enxuto` to `sovina`: another public Claude Code project already uses the old name. Images and the panel are now black and white. First use now asks whether to keep sovina always on and at which level (lite, full, ultra), saved as one `sovina:` line in the global file; `sovina level` asks again. Adds measurements on Haiku 5.5 and Opus 5.6 and at `medium` and `low` effort (cost 15 to 26% lower across models and levels); Fable 5.2 was not measured (needs usage credits). `bench.py` accepts `SOVINA_BENCH_EFFORT`, and `results.csv` has an `effort` column. Sonnet 5.6 was measured again at all levels with short project folder names (line and profile 21% cheaper at `high`); the earlier Sonnet runs were discarded because long folder names made the model write outside the project. `bench.py` now counts such calls. The profile now denies only `Artifact` (denying `DesignSync` did not change the request size, so design sync keeps working), skips projects where `Artifact` is not loaded, and gains `sovina profile off`. Four harder tasks were added to the benchmark (all runs passed with and without; 18 to 21% cheaper on Haiku 5.5 and Sonnet 5.6). The READMEs now describe the optional third-party auto-handoff mod, with its one measurement (about 40% more expensive on a short task).

Correction (2026-12-27): the 2.1.268 runs inherited environment variables from the desktop app, which made the `Artifact` tool load. A plain headless terminal loads it in neither 2.1.268 nor 2.1.358, so the headline is now the `CLAUDE.md` line alone on 2.1.358, 10 repetitions over 8 tasks: 12% cheaper on Sonnet 5.6 (95% interval 7 to 18%; 3%, not proven, on the development tasks and 23% on the held-out ones) and 22% on Haiku 5.5 (19 to 25%), 320 of 320 runs correct. `bench.py` now removes `CLAUDE*` variables and accepts `SOVINA_BENCH_CLI`; `results.csv` has a `cli` column.

Second run (2026-12-27): the terminal CLI was updated to 2.1.358 and the same 320 runs were repeated (repetitions 10 to 19 in `results.csv`). The headline now pools both runs: 15% cheaper on Sonnet 5.6 (95% interval 12 to 19%; 7% on the development tasks, 25% on the held-out ones) and 20% on Haiku 5.5 (17 to 23%), 640 of 640 runs correct. Run alone, the second gave 18% and 17%. The largest gap between runs was Haiku on the held-out tasks: 21% then 8%, with 95% intervals that do not overlap.

## 6.0 (2026-12-24)
Adds `enxuto profile` (denies the `Artifact` and `DesignSync` tools in a project), `enxuto panel` (offline usage report) and a reproducible benchmark. Line and profile together measured 19% cheaper on Sonnet 5.6 over 8 tasks, at API list price (95% interval 5 to 34%). The 5.0 figures were measured on Sonnet 5, not Sonnet 5.6 as stated then.

## 5.0 (2026-12-24)
Cut to one measured line plus levels and the debt ledger (moved to `debt.md`). Long rule lists did not lower cost in testing. The final line, with the language sentence, measured 6% (±8) cheaper than nothing, with 24% fewer output tokens.

## 4.0 (2026-12-24)
Generic host wording (no personal agent names), clearer levels, warnings kept from test output, narrower trigger description, "stop enxuto" as the only off switch, credits moved to `NOTICE.md`.

## 3.2 (2026-12-11)
State assumptions, ask between readings that lead to different results, say when a simpler approach exists, leave pre-existing dead code alone.

## 3.1 (2026-12-10)
Session-boundary checklist, summarize before dropping, task-last prompt order, dated handoff notes.

## 3.0 (2026-12-10)
Host-neutral for Claude Code, Codex and ChatGPT.

## 2.0 (2026-11-21)
Grew from a code-writing skill into reading, investigating, verifying and long sessions.

## 1.0 (2026-11-17)
Smallest complete change, `shortcut:` debt ledger.
