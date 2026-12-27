#!/usr/bin/env python3
"""sovina panel: token usage from local Claude Code transcripts, as one offline HTML file.

Privacy: the report holds only dates, model names, token numbers and tool names. Prompt and
reply text, file paths and project names are never copied into it. No network access.
"""
import argparse
import html
import json
import os
import statistics
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

# USD per million tokens: input, cache write 5 min, cache write 1 h, cache read, output.
# platform.claude.com/docs/en/about-claude/pricing, read on PRICE_DATE.
PRICE_DATE = "2026-12-24"
PRICES = {
    "claude-fable-5-2": (8, 10, 16, .2, 40),
    "claude-fable-5-1": (10, 12.5, 20, .25, 50),
    "claude-fable-5": (10, 12.5, 20, 1, 50),
    "claude-opus-5-6": (4, 5, 8, .2, 20),
    "claude-opus-5-5": (4, 5, 8, .2, 20),
    "claude-opus-5": (5, 6.25, 10, .5, 25),
    "claude-opus-4-8": (5, 6.25, 10, .5, 25),
    "claude-opus-4-7": (5, 6.25, 10, .5, 25),
    "claude-opus-4-6": (5, 6.25, 10, .5, 25),
    "claude-sonnet-5-6": (2, 2.5, 4, .1, 10),
    "claude-sonnet-5-5": (2, 2.5, 4, .1, 10),
    "claude-sonnet-5": (2, 2.5, 4, .2, 10),
    "claude-sonnet-4": (3, 3.75, 6, .3, 15),
    "claude-haiku-5-5": (.1, .125, .2, .01, .5),
    "claude-haiku-4-5": (1, 1.25, 2, .1, 5),
}
HAIKU_55_LONG = (.5, .625, 1, .05, 2.5)  # prompts over 100k tokens

KINDS = ("cr", "cw", "out", "fresh")
PROFILE_TOOLS = ("Artifact",)
# Tokens the profile saves per request when Artifact is loaded: about 10,400 in Claude Code 2.1.358 and
# 20,000 in 2.1.268. Many sessions never load it, so the panel words the estimate as conditional.
PROFILE_TOKENS = 10000

TEXT = {
    "pt": {
        "title": "sovina: painel de uso", "period": "Período", "all": "todo o histórico",
        "cost": "Custo estimado (preço de API)", "requests": "Pedidos ao modelo", "sessions": "Sessões",
        "first": "Contexto no 1º pedido (mediana)", "cr": "Releitura de cache", "cw": "Gravação de cache",
        "out": "Saída", "fresh": "Entrada sem cache", "daily": "Custo por dia, por tipo de token",
        "table": "Ver tabela", "day": "Dia", "model": "Modelo", "tokens": "Tokens", "usd": "US$",
        "models": "Por modelo", "tools": "Ferramentas mais usadas", "tool": "Ferramenta", "calls": "Chamadas",
        "profile": "Perfil sem Artifact: estimativa",
        "profile_used": "Você usou o Artifact no período ({n} chamadas). O perfil tiraria essa função.",
        "profile_unused": "Nenhuma chamada a Artifact no período.",
        "profile_text": "Se a definição esteve em todos os pedidos, tirá-la teria poupado cerca de "
                        "US$ {usd} ({pct}%). Conta releitura e gravação de cache e assume {tok} tokens por pedido. "
                        "É uma estimativa, não uma medição: muitas sessões não carregam o Artifact, e nelas a economia é zero.",
        "split": "Antes e depois de {d}", "before": "Antes", "after": "Depois",
        "per_req": "US$ por pedido", "out_req": "Tokens de saída por pedido",
        "split_text": "Comparação observada, não prova de causa: as tarefas e os modelos mudam entre os períodos.",
        "note": "Calculado neste computador a partir dos registros locais do Claude Code. Preços de tabela de {d}; "
                "em plano de assinatura isto não é o que você paga. O relatório não guarda texto de conversa, "
                "caminho de arquivo nem nome de projeto.",
        "unknown": "{n} pedidos de modelos sem preço na tabela ficaram fora do custo.",
        "empty": "Nenhum pedido encontrado no período.",
    },
    "en": {
        "title": "sovina: usage panel", "period": "Period", "all": "all history",
        "cost": "Estimated cost (API list price)", "requests": "Model requests", "sessions": "Sessions",
        "first": "Context in 1st request (median)", "cr": "Cache read", "cw": "Cache write",
        "out": "Output", "fresh": "Uncached input", "daily": "Cost per day, by token type",
        "table": "Show table", "day": "Day", "model": "Model", "tokens": "Tokens", "usd": "USD",
        "models": "By model", "tools": "Most used tools", "tool": "Tool", "calls": "Calls",
        "profile": "Profile without Artifact: estimate",
        "profile_used": "You used Artifact in the period ({n} calls). The profile would remove that feature.",
        "profile_unused": "No Artifact calls in the period.",
        "profile_text": "If the definition was in every request, removing it would have saved about "
                        "USD {usd} ({pct}%). Counts cache reads and writes and assumes {tok} tokens per request. "
                        "This is an estimate, not a measurement: many sessions never load Artifact, and there the saving is zero.",
        "split": "Before and after {d}", "before": "Before", "after": "After",
        "per_req": "USD per request", "out_req": "Output tokens per request",
        "split_text": "Observed comparison, not proof of cause: tasks and models differ between periods.",
        "note": "Computed on this computer from local Claude Code transcripts. List prices of {d}; on a "
                "subscription this is not what you pay. The report holds no conversation text, file path "
                "or project name.",
        "unknown": "{n} requests from models missing from the price table are not in the cost.",
        "empty": "No requests found in the period.",
    },
}


def prices_for(model, prompt_tokens):
    key = max((k for k in PRICES if model.startswith(k)), key=len, default=None)
    if key == "claude-haiku-5-5" and prompt_tokens > 100_000:
        return HAIKU_55_LONG
    return PRICES.get(key or "")


def transcript_files(root):
    root = os.path.abspath(root)
    if os.name == "nt" and not root.startswith("\\\\"):
        root = "\\\\?\\" + root  # session folders easily pass Windows' 260 character limit
    for folder, _, names in os.walk(root):
        for name in names:
            if name.endswith(".jsonl"):
                yield os.path.join(folder, name), os.path.basename(folder) == "subagents"


def record(requests, key, when, model, path, is_sub, use):
    """Add one model call, or raise its numbers: a streamed reply repeats them as they grow."""
    r = requests.setdefault(key, {"when": when, "model": model, "file": path, "sub": is_sub,
                                  "fresh": 0, "cw": 0, "cw1h": 0, "cr": 0, "out": 0, "tools": {}})
    for field, value in (("fresh", use.get("input_tokens")), ("cr", use.get("cache_read_input_tokens")),
                         ("cw", use.get("cache_creation_input_tokens")), ("out", use.get("output_tokens")),
                         ("cw1h", (use.get("cache_creation") or {}).get("ephemeral_1h_input_tokens"))):
        r[field] = max(r[field], value or 0)
    return r


def read_requests(root, exclude=()):
    """One record per model request, keyed by message id (a reply spans several lines and files)."""
    requests = {}
    for path, is_sub in transcript_files(root):
        if any(part in path for part in exclude):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"usage"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                    msg = entry["message"]
                    use, model, mid = msg["usage"], msg["model"], msg["id"]
                    when = datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00"))
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
                if entry.get("type") != "assistant" or model == "<synthetic>":
                    continue
                r = record(requests, mid, when, model, path, is_sub, use)
                # advisor calls are billed apart and are missing from the totals above
                for i, extra in enumerate(use.get("iterations") or []):
                    if isinstance(extra, dict) and extra.get("type") == "advisor_message" and extra.get("model"):
                        record(requests, f"{mid}:advisor:{i}", when, extra["model"], path, True, extra)
                content = msg.get("content")
                for block in content if isinstance(content, list) else []:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        r["tools"][block.get("id")] = str(block.get("name"))
    return list(requests.values())


def add_cost(r):
    price = prices_for(r["model"], r["fresh"] + r["cw"] + r["cr"])
    r["usd"] = None
    if price:
        p_in, p_5m, p_1h, p_read, p_out = price
        long_write = min(r["cw1h"], r["cw"])
        r["usd"] = {"fresh": r["fresh"] * p_in / 1e6, "cr": r["cr"] * p_read / 1e6, "out": r["out"] * p_out / 1e6,
                    "cw": (long_write * p_1h + (r["cw"] - long_write) * p_5m) / 1e6}
        r["p_read"], r["p_write"] = p_read, p_1h if long_write else p_5m


def profile_saving(r):
    """USD the profile's tool definitions cost in this request. Tools open the prompt, so they are
    the first tokens read from cache and, when the cache holds less than that, written to it."""
    read = min(PROFILE_TOKENS, r["cr"])
    written = min(PROFILE_TOKENS - read, r["cw"])
    return (read * r["p_read"] + written * r["p_write"]) / 1e6


def total_usd(rows):
    return sum(sum(r["usd"].values()) for r in rows if r["usd"])


def first_request_median(rows):
    first = {}
    for r in rows:
        if not r["sub"] and (r["file"] not in first or r["when"] < first[r["file"]]["when"]):
            first[r["file"]] = r
    sizes = [r["fresh"] + r["cw"] + r["cr"] for r in first.values()]
    return int(statistics.median(sizes)) if sizes else 0, len(sizes)


def table(head, rows):
    cells = lambda tag, row: "".join(f"<{tag}>{html.escape(str(c))}</{tag}>" for c in row)
    return (f"<table><tr>{cells('th', head)}</tr>"
            + "".join(f"<tr>{cells('td', row)}</tr>" for row in rows) + "</table>")


def chart(days, t):
    """Stacked bars, one per day, hover text through SVG <title> (no scripts)."""
    width, height, left, base = 900, 260, 52, 230
    top = max((sum(v.values()) for v in days.values()), default=0) or 1
    step = (width - left) / max(len(days), 1)
    bar = max(min(step - 2, 28), 1)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(t["daily"])}">']
    for share in (0, .5, 1):
        y = base - share * 200
        parts.append(f'<line x1="{left}" x2="{width}" y1="{y}" y2="{y}" class="grid"/>'
                     f'<text x="{left - 6}" y="{y + 4}" text-anchor="end">{top * share:.2f}</text>')
    label_every = max(len(days) // 10, 1)
    for i, (day, values) in enumerate(sorted(days.items())):
        x, y = left + i * step, base
        tip = html.escape(f"{day}: {sum(values.values()):.2f} | "
                          + " | ".join(f"{t[k]} {values[k]:.2f}" for k in KINDS))
        parts.append(f"<g><title>{tip}</title>")
        for k in KINDS:
            h = values[k] / top * 200
            if h >= .5:
                y -= h
                parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar:.1f}" height="{max(h - 2, .5):.1f}" class="{k}"/>')
        parts.append("</g>")
        if i % label_every == 0:
            parts.append(f'<text x="{x:.1f}" y="{base + 18}">{day[5:]}</text>')
    legend = "".join(f'<span><i class="{k}"></i>{html.escape(t[k])}</span>' for k in KINDS)
    return f'<div class="legend">{legend}</div>' + "".join(parts) + "</svg>"


CSS = """
:root{--bg:#fff;--ink:#111;--muted:#666;--line:#e3e3e3;--cr:#111;--cw:#6e6e6e;--out:#a9a9a9;--fresh:#d8d8d8}
@media(prefers-color-scheme:dark){:root{--bg:#191919;--ink:#efefef;--muted:#9c9c9c;--line:#383838;
--cr:#f2f2f2;--cw:#a8a8a8;--out:#6e6e6e;--fresh:#454545}}
body{margin:0 auto;max-width:960px;padding:24px 16px;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
h1{font-size:22px;margin:0}h2{font-size:17px;margin:32px 0 8px}p,small,th{color:var(--muted)}
.tiles{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}
.tile{border:1px solid var(--line);border-radius:8px;padding:12px 16px;min-width:150px}
.tile b{display:block;font-size:24px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:4px 8px;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left;overflow-wrap:anywhere}
svg{width:100%;height:auto}svg text{fill:var(--muted);font-size:11px}.grid{stroke:var(--line)}
rect.cr,i.cr{fill:var(--cr);background:var(--cr)}rect.cw,i.cw{fill:var(--cw);background:var(--cw)}
rect.out,i.out{fill:var(--out);background:var(--out)}rect.fresh,i.fresh{fill:var(--fresh);background:var(--fresh)}
.legend span{margin-right:16px}.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
"""


def render(rows, lang, period, split):
    t = TEXT[lang]
    esc = html.escape
    num = lambda n: f"{n:,}".replace(",", "." if lang == "pt" else ",")
    head = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{esc(t['title'])}</title><style>{CSS}</style></head><body>"
            f"<h1>{esc(t['title'])}</h1><small>{esc(t['period'])}: {esc(period)}</small>")
    if not rows:
        return head + f"<p>{esc(t['empty'])}</p></body></html>"

    days = defaultdict(lambda: dict.fromkeys(KINDS, 0.0))
    models = defaultdict(lambda: [0, 0, 0.0])
    tools = Counter()
    for r in rows:
        day = r["when"].astimezone().date().isoformat()
        for k in KINDS:
            days[day][k] += r["usd"][k] if r["usd"] else 0
        m = models[r["model"]]
        m[0] += 1
        m[1] += r["fresh"] + r["cw"] + r["cr"] + r["out"]
        m[2] += sum(r["usd"].values()) if r["usd"] else 0
        tools.update(r["tools"].values())
    day = date.fromisoformat(min(days))
    while day.isoformat() < max(days):
        day += timedelta(days=1)
        days[day.isoformat()]  # defaultdict: creates the empty day
    usd = total_usd(rows)
    median_first, sessions = first_request_median(rows)

    out = [head, '<div class="tiles">']
    for label, value in ((t["cost"], f"{'US$' if lang == 'pt' else 'USD'} {usd:.2f}"), (t["requests"], num(len(rows))),
                         (t["sessions"], num(sessions)), (t["first"], num(median_first))):
        out.append(f'<div class="tile"><small>{esc(label)}</small><b>{value}</b></div>')
    out.append('</div><div class="tiles">')
    for k in KINDS:
        tokens = sum(r[k] for r in rows)
        cost = sum(r["usd"][k] for r in rows if r["usd"])
        out.append(f'<div class="tile"><small>{esc(t[k])}</small><b>{cost / usd * 100 if usd else 0:.0f}%</b>'
                   f"<small>{num(tokens)} {esc(t['tokens'].lower())}</small></div>")
    out.append(f"</div><h2>{esc(t['daily'])}</h2>{chart(days, t)}")
    out.append(f"<details><summary>{esc(t['table'])}</summary>"
               + table([t["day"], *[t[k] for k in KINDS], t["usd"]],
                       [[d, *[f"{v[k]:.2f}" for k in KINDS], f"{sum(v.values()):.2f}"] for d, v in sorted(days.items())])
               + "</details>")
    out.append(f"<h2>{esc(t['models'])}</h2>" + table(
        [t["model"], t["requests"], t["tokens"], t["usd"]],
        [[m, num(v[0]), num(v[1]), f"{v[2]:.2f}"] for m, v in sorted(models.items(), key=lambda x: -x[1][2])]))
    unknown = sum(1 for r in rows if not r["usd"])
    if unknown:
        out.append(f"<p>{esc(t['unknown'].format(n=num(unknown)))}</p>")

    used = sum(tools[name] for name in PROFILE_TOOLS)
    saved = sum(profile_saving(r) for r in rows if r["usd"])
    out.append(f"<h2>{esc(t['profile'])}</h2><p>"
               + esc(t["profile_used"].format(n=used) if used else t["profile_unused"]) + "</p><p>"
               + esc(t["profile_text"].format(usd=f"{saved:.2f}", pct=f"{saved / usd * 100 if usd else 0:.1f}",
                                              tok=num(PROFILE_TOKENS))) + "</p>")

    if split:
        sides = [[r for r in rows if r["when"].astimezone().date() < split],
                 [r for r in rows if r["when"].astimezone().date() >= split]]
        stat = lambda s: [num(len(s)), num(first_request_median(s)[0]),
                          f"{total_usd(s) / max(sum(1 for r in s if r['usd']), 1):.4f}",
                          num(sum(r["out"] for r in s) // max(len(s), 1))]
        labels = [t["requests"], t["first"], t["per_req"], t["out_req"]]
        out.append(f"<h2>{esc(t['split'].format(d=split.isoformat()))}</h2>"
                   + table(["", t["before"], t["after"]], list(zip(labels, stat(sides[0]), stat(sides[1]))))
                   + f"<p>{esc(t['split_text'])}</p>")

    out.append(f"<h2>{esc(t['tools'])}</h2>" + table([t["tool"], t["calls"]],
                                                   [[n, num(c)] for n, c in tools.most_common(25)]))
    out.append(f"<p>{esc(t['note'].format(d=PRICE_DATE))}</p></body></html>")
    return "".join(out)


def main(argv=None):
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    ap = argparse.ArgumentParser(description="Token usage panel from local Claude Code transcripts.")
    ap.add_argument("--dir", default=os.path.join(config, "projects"), help="transcript folder")
    ap.add_argument("--days", type=int, default=30, help="last N days; 0 means everything")
    ap.add_argument("--exclude", action="append", default=[], metavar="TEXT",
                    help="skip transcript folders whose path contains TEXT (repeatable)")
    ap.add_argument("--split", help="YYYY-MM-DD: compare before and after this date")
    ap.add_argument("--lang", choices=sorted(TEXT), default="pt")
    ap.add_argument("--out", default="sovina-painel.html")
    args = ap.parse_args(argv)
    split = datetime.strptime(args.split, "%Y-%m-%d").date() if args.split else None

    rows = read_requests(args.dir, args.exclude)
    if args.days:
        since = datetime.now(timezone.utc) - timedelta(days=args.days)
        rows = [r for r in rows if r["when"] >= since]
    for r in rows:
        add_cost(r)
    period = f"{args.days}d" if args.days else TEXT[args.lang]["all"]
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(rows, args.lang, period, split))
    print(f"{len(rows)} requests, USD {total_usd(rows):.2f} -> {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
