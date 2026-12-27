"""Draws the README images from bench/results.csv. Run: python docs/charts.py"""
import csv
import statistics as s
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader((ROOT / "bench/results.csv").open(encoding="utf-8")))
OUT = ROOT / "docs/img"

INK, MUTED, LINE, GRAY, SOFT = "#111111", "#6b6b6b", "#e3e3e3", "#bdbdbd", "#f4f4f4"  # black and white only
T95 = {4: 3.182, 6: 2.571, 10: 2.262, 20: 2.093}  # two-sided 95% Student t for 4, 6, 10 and 20 repetitions
NEW, OLD = "claude-sonnet-5-6", "claude-sonnet-5"
LATEST = "2.1.358"  # headline figures: the line alone, on the newest version measured
MODELS = [("claude-haiku-5-5", "Haiku 5.5"), ("claude-sonnet-5-6", "Sonnet 5.6"),
          ("claude-opus-5-6", "Opus 5.6"), ("claude-fable-5-2", "Fable 5.2")]
TASKS = ["bug", "multi", "open", "limit", "frete", "estado", "pergunta", "baixo"]

TEXT = {
    "pt": {
        "tag": "Menos tokens no Claude Code, com medição", "big": "custo por tarefa no Sonnet 5.6",
        "ci": "só a linha no CLAUDE.md  ·  Claude Code 2.1.358  ·  intervalo de 95%: {a} a {b}%  ·  320 rodadas, todas corretas",
        "models": "Com o Artifact carregado (2.1.268): custo por tarefa, linha + perfil (IC de 95%)",
        "cols": ["Modelo · esforço", "US$ sem → com", "Corretas sem · com"],
        "forest": "Mudança no custo contra não usar nada (intervalo de 95%)",
        "key": "preto: intervalo não inclui zero · vazado: inclui zero", "less": "← mais barato", "more": "mais caro →",
        "old": "Claude Code 2.1.268, com o Artifact carregado:", "r_ls": "Sonnet 5.6 · só a linha · 2.1.358", "r_lh": "Haiku 5.5 · só a linha · 2.1.358",
        "r_all": "Sonnet 5.6 · linha + perfil · 8 tarefas", "r_dev": "Sonnet 5.6 · linha + perfil · desenvolvimento",
        "r_new": "Sonnet 5.6 · linha + perfil · tarefas novas", "r_line": "Sonnet 5 · só a linha",
        "r_prof": "Sonnet 5 · só o perfil", "r_both": "Sonnet 5 · linha + perfil · desenvolvimento",
        "r_both2": "Sonnet 5 · linha + perfil · tarefas novas",
        "bytask": "Custo médio por tarefa, Sonnet 5.6 (US$)", "without": "sem nada", "with": "com a linha",
        "names": ["corrigir arredondamento", "3 mudanças no checkout", "exportar CSV", "limite de chamadas",
                  "corrigir frete grátis", "adicionar um estado", "responder pergunta", "relatório de estoque"],
        "metrics": "O que muda em cada tarefa com a linha (média, Sonnet 5.6)",
        "m": ["Tokens relidos do cache", "Tokens de resposta", "Pedidos ao modelo", "Linhas novas de código"],
        "how": "Como funciona",
        "steps": [("1 linha no CLAUDE.md", "pede resposta curta,", "leituras em lote e só", "o que foi pedido"),
                  ("Artifact fora (opcional)", "só ajuda em sessões", "que carregam essa", "ferramenta"),
                  ("Painel local", "mostra seu consumo", "por dia, tipo e modelo,", "sem enviar nada")],
    },
    "en": {
        "tag": "Fewer tokens in Claude Code, measured", "big": "cost per task on Sonnet 5.6",
        "ci": "the CLAUDE.md line alone  ·  Claude Code 2.1.358  ·  95% interval: {a} to {b}%  ·  320 runs, all correct",
        "models": "With Artifact loaded (2.1.268): cost per task, line + profile (95% CI)",
        "cols": ["Model · effort", "USD without → with", "Correct without · with"],
        "forest": "Cost change against using nothing (95% interval)",
        "key": "black: interval excludes zero · hollow: includes zero", "less": "← cheaper", "more": "more expensive →",
        "old": "Claude Code 2.1.268, with Artifact loaded:", "r_ls": "Sonnet 5.6 · line only · 2.1.358", "r_lh": "Haiku 5.5 · line only · 2.1.358",
        "r_all": "Sonnet 5.6 · line + profile · 8 tasks", "r_dev": "Sonnet 5.6 · line + profile · development",
        "r_new": "Sonnet 5.6 · line + profile · held out", "r_line": "Sonnet 5 · line only",
        "r_prof": "Sonnet 5 · profile only", "r_both": "Sonnet 5 · line + profile · development",
        "r_both2": "Sonnet 5 · line + profile · held out",
        "bytask": "Mean cost per task, Sonnet 5.6 (USD)", "without": "nothing", "with": "with the line",
        "names": ["fix rounding bug", "3 changes in checkout", "CSV export", "rate limiter",
                  "fix free shipping", "add a state", "answer a question", "stock report"],
        "metrics": "What changes per task with the line (mean, Sonnet 5.6)",
        "m": ["Tokens reread from cache", "Reply tokens", "Model requests", "New lines of code"],
        "how": "How it works",
        "steps": [("1 line in CLAUDE.md", "asks for brief replies,", "batched reads and only", "what was asked"),
                  ("Artifact off (optional)", "only helps in", "sessions that load", "that tool"),
                  ("Local panel", "shows your usage by", "day, type and model,", "sending nothing")],
    },
}


def pick(model, variant, sets=("dev", "holdout"), effort="high", cli="2.1.268"):
    return [r for r in ROWS
            if r["model"] == model and r["cli"] == cli and r["effort"] == effort and r["variant"] == variant and r["set"] in sets]


def change(model, variant, sets, effort="high", cli="2.1.268"):
    """Mean cost change against "none", paired by repetition, with its 95% interval."""
    ours, base = pick(model, variant, sets, effort, cli), pick(model, "none", sets, effort, cli)
    reps = sorted({r["rep"] for r in ours})
    mean = lambda rows, n: s.mean(float(r["usd"]) for r in rows if r["rep"] == n)
    deltas = [(mean(ours, n) / mean(base, n) - 1) * 100 for n in reps]
    half = T95[len(reps)] * s.stdev(deltas) / len(reps) ** .5
    return s.mean(deltas), s.mean(deltas) - half, s.mean(deltas) + half


def number(value, lang, digits=0):
    text = f"{value:,.{digits}f}"
    return text.translate(str.maketrans(",.", ".,")) if lang == "pt" else text


def text(x, y, body, size=13, fill=INK, anchor="start", weight=400):
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(str(body))}</text>')


def rect(x, y, w, h, fill, rx=3):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"/>'


def svg(name, lang, width, height, parts, label, background="#ffffff"):
    OUT.mkdir(parents=True, exist_ok=True)
    body = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{escape(label)}" font-family="system-ui,Segoe UI,sans-serif">'
            f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="4" fill="{background}" stroke="{LINE}"/>'
            + "".join(parts) + "</svg>\n")
    (OUT / f"{name}.{lang}.svg").write_text(body, encoding="utf-8", newline="\n")


def banner(lang):
    t = TEXT[lang]
    mean, low, high = change(NEW, "line", ("dev", "holdout"), cli=LATEST)
    sign = "−" if mean < 0 else "+"
    parts = [text(44, 90, "sovina", 56, "#ffffff", weight=700), text(46, 124, t["tag"], 17, "#b8b8b8"),
             text(856, 100, f"{sign}{abs(mean):.0f}%", 72, "#ffffff", "end", 700), text(856, 128, t["big"], 15, "#ffffff", "end"),
             f'<line x1="46" x2="856" y1="150" y2="150" stroke="#3a3a3a"/>',
             text(46, 178, t["ci"].format(a=f"{abs(high):.0f}", b=f"{abs(low):.0f}"), 14, "#b8b8b8")]
    svg("banner", lang, 900, 200, parts, f"sovina {sign}{abs(mean):.0f}% {t['big']}", "#111111")


def forest(lang):
    t = TEXT[lang]
    rows = [("r_ls", NEW, "line", ("dev", "holdout"), LATEST), ("r_lh", "claude-haiku-5-5", "line", ("dev", "holdout"), LATEST),
            ("r_all", NEW, "both", ("dev", "holdout")), ("r_dev", NEW, "both", ("dev",)),
            ("r_new", NEW, "both", ("holdout",)), ("r_line", OLD, "line", ("dev",)),
            ("r_prof", OLD, "profile", ("dev",)), ("r_both", OLD, "both", ("dev",)),
            ("r_both2", OLD, "both", ("holdout",))]
    left, right, low_end, high_end = 330, 800, -45, 10
    x = lambda v: left + (v - low_end) / (high_end - low_end) * (right - left)
    parts = [text(24, 34, t["forest"], 16, weight=600)]
    for tick in (-40, -30, -20, -10, 0, 10):
        strong = tick == 0
        parts.append(f'<line x1="{x(tick):.0f}" x2="{x(tick):.0f}" y1="56" y2="418" stroke="{INK if strong else LINE}" '
                     f'stroke-width="{1.5 if strong else 1}"/>')
        parts.append(text(x(tick), 436, f"{tick:+d}%" if tick else "0", 12, MUTED, "middle"))
    for i, (key, model, variant, sets, *cli) in enumerate(rows):
        mean, low, high = change(model, variant, sets, cli=(cli or ["2.1.268"])[0])
        y = 76 + i * 37 + (26 if i >= 2 else 0)  # room for the version note
        if i == 2:
            parts.append(text(24, y - 26, t["old"], 12, MUTED))
        proven = high < 0  # gray and hollow: the interval includes zero
        color = INK if proven else "#9a9a9a"
        if i < 2:
            parts.append(rect(12, y - 17, 876, 34, SOFT, 6))
            parts.append(f'<line x1="{x(0):.0f}" x2="{x(0):.0f}" y1="{y - 17}" y2="{y + 17}" stroke="{INK}" stroke-width="1.5"/>')
        parts.append(text(24, y + 4, t[key], 13, weight=600 if i < 2 else 400))
        a, b = x(max(low, low_end)), x(min(high, high_end))
        parts.append(f'<line x1="{a:.0f}" x2="{b:.0f}" y1="{y}" y2="{y}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
        fill, ring = (color, "#ffffff") if proven else ("#ffffff", color)
        parts.append(f'<circle cx="{x(mean):.0f}" cy="{y}" r="6" fill="{fill}" stroke="{ring}" stroke-width="2"/>')
        parts.append(text(876, y + 4, f"{mean:+.0f}%".replace("-", "−"), 13, anchor="end", weight=600))
    parts += [text(x(0) - 10, 456, t["less"], 12, MUTED, "end"), text(x(0) + 10, 456, t["more"], 12, MUTED),
              text(24, 456, t["key"], 12, MUTED)]
    svg("results", lang, 900, 472, parts, t["forest"])


def models(lang):
    """Line and profile against nothing, the same 8 tasks on every model that was measured."""
    t = TEXT[lang]
    both = ("dev", "holdout")
    rows = [(m, f"{name} · {e}", e, change(m, "both", both, e))
            for m, name in MODELS for e in ("high", "medium", "low") if pick(m, "both", both, e)]
    low_end = 10 * ((min(c[1] for *_, c in rows) - 5) // 10)
    high_end = 10 * ((max(max(c[2] for *_, c in rows), 0) + 14) // 10)
    left, right = 450, 810
    x = lambda v: left + (v - low_end) / (high_end - low_end) * (right - left)
    bottom = 92 + len(rows) * 40
    parts = [text(24, 34, t["models"], 16, weight=600)]
    parts += [text(at, 66, col, 12, MUTED) for at, col in zip((24, 170, 320), t["cols"])]
    for tick in range(int(low_end), int(high_end) + 1, 10):
        parts.append(f'<line x1="{x(tick):.0f}" x2="{x(tick):.0f}" y1="76" y2="{bottom - 16}" '
                     f'stroke="{INK if tick == 0 else LINE}" stroke-width="{1.5 if tick == 0 else 1}"/>')
        parts.append(text(x(tick), bottom + 2, f"{tick:+d}%".replace("-", "−") if tick else "0", 12, MUTED, "middle"))
    for i, (model, name, effort, (mean, low, high)) in enumerate(rows):
        y = 96 + i * 40
        runs = [pick(model, v, both, effort) for v in ("none", "both")]
        usd = [s.mean(float(r["usd"]) for r in group) for group in runs]
        ok = [f'{sum(int(r["passed"]) for r in group)}/{len(group)}' for group in runs]
        parts += [text(24, y + 4, name, 13, weight=600),
                  text(170, y + 4, " → ".join(number(u, lang, 4 if u < 0.01 else 3) for u in usd), 13),
                  text(320, y + 4, f"{ok[0]} · {ok[1]}", 13)]
        proven = high < 0 or low > 0
        color = INK if proven else "#9a9a9a"
        parts.append(f'<line x1="{x(low):.0f}" x2="{x(high):.0f}" y1="{y}" y2="{y}" stroke="{color}" '
                     'stroke-width="3" stroke-linecap="round"/>')
        fill, ring = (color, "#ffffff") if proven else ("#ffffff", color)
        parts.append(f'<circle cx="{x(mean):.0f}" cy="{y}" r="6" fill="{fill}" stroke="{ring}" stroke-width="2"/>')
        parts.append(text(876, y + 4, f"{mean:+.0f}%".replace("-", "−"), 13, anchor="end", weight=600))
    parts.append(text(24, bottom + 26, t["key"], 12, MUTED))
    svg("models", lang, 900, bottom + 42, parts, t["models"])


def by_task(lang):
    t = TEXT[lang]
    means = {v: [s.mean(float(r["usd"]) for r in pick(NEW, v, cli=LATEST) if r["task"] == task) for task in TASKS]
             for v in ("none", "line")}
    top, left, full = max(means["none"] + means["line"]), 230, 530
    parts = [text(24, 34, t["bytask"], 16, weight=600), rect(24, 50, 12, 12, GRAY, 2), text(42, 61, t["without"], 13),
             rect(140, 50, 12, 12, INK, 2), text(158, 61, t["with"], 13)]
    for i, name in enumerate(t["names"]):
        y = 82 + i * 46
        parts.append(text(24, y + 21, name, 13))
        for j, (variant, color) in enumerate((("none", GRAY), ("line", INK))):
            w = means[variant][i] / top * full
            parts += [rect(left, y + j * 18, w, 16, color), text(left + w + 8, y + j * 18 + 13, number(means[variant][i], lang, 3), 12, MUTED)]
        delta = (means["line"][i] / means["none"][i] - 1) * 100
        parts.append(text(876, y + 21, f"{delta:+.0f}%".replace("-", "−"), 14, anchor="end", weight=600))
    svg("tasks", lang, 900, 460, parts, t["bytask"])


def metrics(lang):
    t = TEXT[lang]
    fields = [("cache_read", 0), ("output", 0), ("requests", 1), ("new_lines", 1)]
    parts = [text(24, 34, t["metrics"], 16, weight=600)]
    for i, ((field, digits), label) in enumerate(zip(fields, t["m"])):
        values = [s.mean(float(r[field]) for r in pick(NEW, v, cli=LATEST)) for v in ("none", "line")]
        x0 = 24 + i * 219
        delta = (values[1] / values[0] - 1) * 100
        parts += [text(x0, 70, label, 13, MUTED), text(x0, 108, f"{delta:+.0f}%".replace("-", "−"), 34, INK, weight=700)]
        for j, (value, color, key) in enumerate(zip(values, (GRAY, INK), ("without", "with"))):
            y = 128 + j * 42
            parts += [rect(x0, y, value / values[0] * 190, 14, color),
                      text(x0, y + 30, f"{t[key]}: {number(value, lang, digits)}", 12, MUTED)]
    svg("metrics", lang, 900, 226, parts, t["metrics"])


def how(lang):
    t = TEXT[lang]
    parts = [text(24, 34, t["how"], 16, weight=600)]
    for i, (title, *lines) in enumerate(t["steps"]):
        x0 = 24 + i * 292
        parts += [rect(x0, 54, 268, 132, SOFT, 10), f'<circle cx="{x0 + 28}" cy="82" r="14" fill="{INK}"/>',
                  text(x0 + 28, 87, i + 1, 14, "#fff", "middle", 700), text(x0 + 50, 87, title, 14, weight=600)]
        parts += [text(x0 + 18, 122 + k * 21, line, 13, MUTED) for k, line in enumerate(lines)]
    svg("how", lang, 900, 206, parts, t["how"])


if __name__ == "__main__":
    for language in TEXT:
        for draw in (banner, forest, models, by_task, metrics, how):
            draw(language)
    print(sorted(p.name for p in OUT.glob("*.svg")))
