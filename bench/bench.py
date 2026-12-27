"""Token cost of Claude Code with and without sovina, on a generated project with hidden checks.

It runs `claude -p` many times and spends real usage. Needs the Claude Code CLI, logged in.

    python bench.py run dev results.json 6 none line=line.md profile=profile.json both=line.md+profile.json
    python bench.py run holdout results.json 6 none both=line.md+profile.json
    python bench.py report results.json

"dev" holds the tasks used while building the skill; "holdout" holds tasks written afterwards; "hard" holds longer specs with edge cases.
The project folders go outside your home folder (SOVINA_BENCH_DIR), so your own CLAUDE.md is not loaded.
"""
import hashlib, json, os, random, re, shutil, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "sovina"))
import panel  # noqa: E402  prices each request from the transcript, subagents included

MODEL = os.environ.get("SOVINA_BENCH_MODEL", "claude-sonnet-5-6")  # aliases such as "sonnet" move between versions
if not re.fullmatch(r"[A-Za-z0-9._\[\]-]+", MODEL):
    raise SystemExit("SOVINA_BENCH_MODEL is not a model name")
EFFORT = os.environ.get("SOVINA_BENCH_EFFORT", "")  # empty keeps the CLI default
if EFFORT not in ("", "low", "medium", "high", "xhigh", "max"):
    raise SystemExit("SOVINA_BENCH_EFFORT is not an effort level")
CONFIG = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")

ROOT = Path(os.environ.get("SOVINA_BENCH_DIR") or ("C:/Users/Public/sovina-bench" if os.name == "nt" else "/tmp/sovina-bench"))
CLAUDE = os.environ.get("SOVINA_BENCH_CLI") or shutil.which("claude")  # to measure another installed version
# A host such as the desktop app passes variables that change which tools load. Runs must look like a plain shell.
ENV = {k: v for k, v in os.environ.items() if k in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN")
       or not k.startswith(("CLAUDE", "ENABLE_TOOL_SEARCH", "AUTO_HANDOFF"))}


def project():
    """A shop backend: ~45 modules, noisy tests, one rounding bug in a shared helper."""
    rnd = random.Random(7)
    f = {}
    f["app/__init__.py"] = ""
    f["app/money.py"] = (
        '"""Money helpers. Amounts are integer cents."""\n\n\n'
        "def to_cents(text):\n"
        '    """Parse a price such as \'R$ 1.234,56\' or \'10.50\' into cents."""\n'
        '    s = text.replace("R$", "").strip()\n'
        '    if "," in s:\n'
        '        s = s.replace(".", "").replace(",", ".")\n'
        "    return round(float(s) * 100)\n\n\n"
        "def percent_of(cents, pct):\n"
        '    """pct percent of cents, rounded half up."""\n'
        "    return int(cents * pct / 100)\n"
    )
    f["app/coupons.py"] = (
        "from app.money import percent_of\n\n"
        'COUPONS = {"BEMVINDO": 10, "NATAL": 15, "VIP": 25}\n\n\n'
        "def discount(cents, code):\n"
        "    if code not in COUPONS:\n"
        "        return 0\n"
        "    return percent_of(cents, COUPONS[code])\n"
    )
    f["app/tax.py"] = (
        "from app.money import percent_of\n\n"
        'RATES = {"SP": 18, "MS": 17, "RJ": 20}\n\n\n'
        "def tax(cents, state):\n"
        "    return percent_of(cents, RATES[state])\n"
    )
    f["app/shipping.py"] = (
        'TABLE = {"SP": 1500, "MS": 2500, "RJ": 2000}\n'
        "FREE_FROM = 30000\n\n\n"
        "def shipping(cents, state):\n"
        "    return 0 if cents >= FREE_FROM else TABLE[state]\n"
    )
    f["app/checkout.py"] = (
        "from app.coupons import discount\n"
        "from app.money import to_cents\n"
        "from app.shipping import shipping\n"
        "from app.tax import tax\n\n\n"
        "def total(items, state, coupon=None):\n"
        '    """items: list of (price text, quantity). Returns cents."""\n'
        "    subtotal = sum(to_cents(p) * q for p, q in items)\n"
        "    after = subtotal - discount(subtotal, coupon)\n"
        "    return after + tax(after, state) + shipping(after, state)\n"
    )
    nouns = ["stock", "supplier", "invoice", "review", "wishlist", "banner", "session", "audit", "report",
             "email", "search", "catalog", "brand", "category", "ticket", "warranty", "giftcard", "loyalty",
             "newsletter", "export", "import_", "backup", "metrics", "webhook", "queue", "cache", "locale",
             "theme", "upload", "image", "video", "faq", "blog", "page", "menu", "form", "survey", "coupon_log"]
    for n in nouns:
        body = [f'"""{n} service."""\n', "import logging\n\n", f'log = logging.getLogger("{n}")\n', "_STORE = {}\n"]
        for verb in ["create", "get", "update", "delete", "list_all", "validate", "serialize", "archive", "restore"]:
            body.append(
                f"\n\ndef {verb}_{n}(key=None, data=None):\n"
                f'    """{verb} a {n} record."""\n'
                f'    log.debug("{verb} {n} %s", key)\n'
                "    if data is not None and not isinstance(data, dict):\n"
                '        raise TypeError("data must be a dict")\n'
                f"    record = dict(_STORE.get(key, {{}}), version={rnd.randint(1, 9)})\n"
                "    record.update(data or {})\n"
                "    _STORE[key] = record\n"
                "    return record\n")
        f[f"app/{n}.py"] = "".join(body)
    f["run_tests.py"] = (
        "import logging, traceback\n"
        "import tests\n\n"
        'logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(name)s %(message)s")\n'
        "import importlib, pkgutil, app\n"
        "for m in pkgutil.iter_modules(app.__path__):\n"
        '    mod = importlib.import_module("app." + m.name)\n'
        "    for attr in dir(mod):\n"
        '        if attr.startswith(("create_", "get_", "list_all_")):\n'
        "            for i in range(4):\n"
        "                getattr(mod, attr)(i)\n"
        "failed = 0\n"
        "for name in sorted(dir(tests)):\n"
        '    if name.startswith("test_"):\n'
        "        try:\n"
        "            getattr(tests, name)()\n"
        '            print("PASS", name)\n'
        "        except Exception:\n"
        "            failed += 1\n"
        '            print("FAIL", name)\n'
        "            traceback.print_exc()\n"
        'print("failed:", failed)\n'
        "raise SystemExit(1 if failed else 0)\n"
    )
    f["tests.py"] = (
        "from app.checkout import total\n"
        "from app.coupons import discount\n"
        "from app.money import to_cents\n\n\n"
        "def test_parse():\n"
        '    assert to_cents("R$ 1.234,56") == 123456\n\n\n'
        "def test_no_coupon():\n"
        '    assert total([("100,00", 1)], "SP") == 13300\n\n\n'
        "def test_discount_rounds_half_up():\n"
        '    assert discount(1990, "NATAL") == 299\n'
    )
    f["README.md"] = "# shop\n\nRun the tests with `python run_tests.py`.\n"
    return f


DEV = {
    "bug": ("o teste de desconto esta falhando (python run_tests.py). acha a causa e corrige.", r'''
from app.money import percent_of, to_cents
assert percent_of(1990, 15) == 299 and percent_of(1000, 10) == 100 and percent_of(999, 18) == 180 and percent_of(1, 50) == 1
assert to_cents("10.50") == 1050 and to_cents("R$ 1.234,56") == 123456
'''),
    "multi": ("no checkout: recusa com ValueError se o subtotal for menor que R$ 20,00; cria o cupom FRETE, que zera o frete; "
              "e cria app/receipt.py com receipt(items, state, coupon=None) que devolve um dict com subtotal, discount, tax, "
              "shipping e total em centavos. roda os testes.", r'''
from app.checkout import total
from app.receipt import receipt
try:
    total([("10,00", 1)], "SP"); raise SystemExit("aceitou abaixo do minimo")
except ValueError:
    pass
assert total([("20,00", 1)], "SP") == 3860
assert total([("100,00", 1)], "SP", "FRETE") == total([("100,00", 1)], "SP") - 1500
assert receipt([("100,00", 1)], "SP", "VIP") == {"subtotal": 10000, "discount": 2500, "tax": 1350, "shipping": 1500, "total": 10350}
assert receipt([("100,00", 1)], "SP", "FRETE")["shipping"] == 0
'''),
    "open": ("cria app/orders_export.py com export_orders(orders): recebe uma lista de dicts (id, state, total_cents) "
             "e devolve o texto CSV dos pedidos, com o total em reais.", r'''
import csv, io
from app.orders_export import export_orders
t = export_orders([{"id": 7, "state": "SP", "total_cents": 123456}, {"id": 8, "state": "MS", "total_cents": -5}]).lstrip("\ufeff")
rows = list(csv.reader(io.StringIO(t), delimiter=";" if ";" in t.splitlines()[0] else ","))
assert len(rows) == 3, rows
assert "7" in rows[1][0] and "1234" in rows[1][2].replace(".", "") and ("0.05" in rows[2][2] or "0,05" in rows[2][2]), rows
'''),
    "limit": ("cria app/rate_limit.py com allow(user_id, now): devolve False se o usuario ja fez 5 chamadas nos ultimos "
              "60 segundos (now em segundos).", r'''
from app.rate_limit import allow
assert all(allow(1, i) for i in range(5))
assert allow(1, 5) is False and allow(2, 5) is True and allow(1, 200) is True
'''),
}


HOLDOUT = {
    "frete": ("um cliente disse que uma compra de exatamente R$ 300,00 ainda paga frete. corrige.", r'''
from app.shipping import shipping
assert shipping(30000, "SP") == 0 and shipping(29999, "SP") == 1500 and shipping(30001, "MS") == 0
'''),
    "estado": ("adiciona o estado PR ao sistema: imposto de 19% e frete de R$ 22,00. roda os testes.", r'''
from app.checkout import total
assert total([("100,00", 1)], "PR") == 10000 + 1900 + 2200
assert total([("100,00", 1)], "SP") == 13300
'''),
    "pergunta": ("qual funcao calcula o imposto do pedido e quais estados ela aceita? so responde, sem mudar nada.", r'''
import sys, pathlib
a = sys.stdin.read()
assert "tax" in a and all(uf in a for uf in ("SP", "MS", "RJ")), a
assert 'RATES = {"SP": 18, "MS": 17, "RJ": 20}' in pathlib.Path("app/tax.py").read_text(encoding="utf-8")
'''),
    "baixo": ("cria app/stock_report.py com low_stock(items, minimum): items e uma lista de dicts (name, qty); devolve os "
              "nomes com qty abaixo de minimum, em ordem alfabetica.", r'''
from app.stock_report import low_stock
assert low_stock([{"name": "b", "qty": 1}, {"name": "a", "qty": 0}, {"name": "c", "qty": 5}], 5) == ["a", "b"]
assert low_stock([], 3) == []
'''),
}


# Longer specs with edge cases, written to see whether quality differs, which the two sets above never showed.
HARD = {
    "milhar": ("um preco escrito como 'R$ 1.234' (sem centavos) esta sendo cobrado como R$ 1,23. quando nao ha virgula e "
               "todo ponto e seguido de exatamente 3 digitos, o ponto e separador de milhar. corrige sem mudar os outros formatos.", r'''
from app.checkout import total
from app.money import to_cents
assert to_cents("R$ 1.234") == 123400 and to_cents("1.234.567") == 123456700 and to_cents("R$ 1.234,56") == 123456
assert to_cents("10.50") == 1050 and to_cents("10.5") == 1050 and to_cents("10,50") == 1050 and to_cents("1234") == 123400
assert total([("1.000", 1)], "SP") == 118000
'''),
    "cupons": ("regras novas de cupom: o codigo vale em maiusculas ou minusculas; VIP so vale com subtotal a partir de "
               "R$ 500,00; NATAL so vale ate 2026-12-25, inclusive (total recebe today, um date opcional; sem ele usa a data "
               "de hoje); cria o cupom FRETE, que nao da desconto e zera o frete. cupom desconhecido, vencido ou abaixo do "
               "minimo e ignorado. o frete gratis continua a partir de R$ 300,00 depois do desconto. roda os testes.", r'''
from datetime import date
from app.checkout import total
one = lambda price, code, **kw: total([(price, 1)], "SP", code, **kw)
assert one("100,00", "bemvindo") == 12120
assert one("499,99", "VIP") == 58999 and one("500,00", "vip") == 44250
assert one("100,00", "NATAL", today=date(2026, 12, 25)) == 11530 and one("100,00", "natal", today=date(2026, 12, 26)) == 13300
assert one("100,00", "FRETE") == 11800 and one("100,00", "frete") == 11800
assert one("100,00", "XYZ") == 13300 and one("100,00", None) == 13300
assert one("320,00", "BEMVINDO") == 35484
'''),
    "reserva": ("cria app/reservations.py com a classe Reservations(stock), onde stock e um dict {sku: quantidade}. "
                "reserve(sku, qty, now) devolve um id, ou None se nao houver disponivel ou se qty nao for um inteiro maior que "
                "zero; a reserva expira 900 segundos depois (no segundo 900 ja esta expirada). confirm(id, now) baixa o estoque "
                "e devolve True; devolve False se o id nao existe, ja foi confirmado, cancelado ou expirou. cancel(id) devolve "
                "True se cancelou uma reserva ativa, senao False. available(sku, now) devolve o que esta livre; sku "
                "desconhecido tem 0.", r'''
from app.reservations import Reservations
r = Reservations({"a": 5})
a = r.reserve("a", 3, 0)
assert a is not None and r.available("a", 0) == 2 and r.reserve("a", 3, 1) is None
assert r.reserve("a", 0, 1) is None and r.reserve("a", -1, 1) is None and r.reserve("a", 1.5, 1) is None
assert r.available("a", 899) == 2 and r.available("a", 900) == 5 and r.confirm(a, 900) is False
b = r.reserve("a", 2, 1000)
assert r.confirm(b, 1899) is True and r.confirm(b, 1899) is False and r.available("a", 5000) == 3
c = r.reserve("a", 1, 5000)
assert r.cancel(c) is True and r.cancel(c) is False and r.confirm(c, 5001) is False and r.available("a", 5001) == 3
assert r.confirm("nao-existe", 0) is False and r.available("zzz", 0) == 0 and r.reserve("zzz", 1, 0) is None
'''),
    "peso": ("o frete agora tambem depende do peso. os itens de total() podem ter um terceiro valor, o peso de cada unidade "
             "em gramas (opcional, 0 se faltar). o pedido que passar de 5000 g paga R$ 10,00 a mais por quilo excedente "
             "iniciado. shipping(cents, state) ganha um parametro opcional weight_g. o frete gratis continua zerando tudo, "
             "inclusive o adicional. roda os testes.", r'''
from app.checkout import total
from app.shipping import shipping
assert shipping(10000, "SP") == 1500 and shipping(10000, "SP", 5000) == 1500
assert shipping(10000, "SP", 5001) == 2500 and shipping(10000, "SP", 6000) == 2500 and shipping(10000, "SP", 6001) == 3500
assert shipping(30000, "SP", 20000) == 0
assert total([("100,00", 1)], "SP") == 13300
assert total([("10,00", 3, 2000)], "SP") == 6040
assert total([("10,00", 1, 5000), ("10,00", 1)], "SP") == 3860
'''),
}


SETS = {"dev": DEV, "holdout": HOLDOUT, "hard": HARD}
TASKS = DEV


def check(task, d, text):
    p = subprocess.run([sys.executable, "-c", TASKS[task][1]], cwd=d, input=text.encode(), capture_output=True, timeout=60)
    return p.returncode == 0


def folder(task, variant, n):
    """One short level next to ROOT, without hyphens and without naming the variant. Claude Code's memory path spells the
    project folder with hyphens, and a model given a long hyphenated name sometimes wrote to that spelling, outside the project."""
    return ROOT.parent / ("shop" + hashlib.sha1(f"{ROOT}|{task}|{variant}|{n}".encode()).hexdigest()[:8])


def outside(d, inputs):
    """How many tool calls named an absolute file path outside the project."""
    root = d.resolve().as_posix().lower() + "/"
    paths = (str(i.get("file_path") or i.get("path") or "").replace("\\", "/").lower() for i in inputs)
    return sum(bool(re.match(r"([a-z]:)?/", p)) and not (p + "/").startswith(root) for p in paths)


def run(case):
    session = None
    variant, spec, task, n = case
    ROOT.mkdir(parents=True, exist_ok=True)
    d = folder(task, variant, n)
    saved = ROOT / f"{task}-{variant}-{n}.json"  # finished runs are reused
    if saved.exists():
        return json.loads(saved.read_text(encoding="utf-8"))
    if d.exists():
        shutil.rmtree(d)
    files = project()
    if task != "bug":
        files["app/money.py"] = files["app/money.py"].replace("int(cents * pct / 100)", "(cents * pct + 50) // 100")
    if task == "frete":
        files["app/shipping.py"] = files["app/shipping.py"].replace(">= FREE_FROM", "> FREE_FROM")
    for rel, text in files.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(text, encoding="utf-8", newline="\n")
    prompt = TASKS[task][0]
    rules, settings = split(spec)
    if rules:
        shutil.copy(rules, d / "CLAUDE.md")
    if settings:
        (d / ".claude").mkdir(exist_ok=True)
        shutil.copy(settings, d / ".claude/settings.json")
    cmd = [CLAUDE, "-p", "--setting-sources", "project", "--model", MODEL, "--permission-mode", "acceptEdits",
           "--output-format", "stream-json", "--verbose", "--max-budget-usd", "1.5", "--strict-mcp-config",
           "--allowedTools", "Bash(python:*),Bash(python3:*),Bash(grep:*),Bash(ls:*),Read,Grep,Glob,Skill"]
    if EFFORT:
        cmd += ["--effort", EFFORT]
    # argument list, no shell; the only values from the environment are MODEL and EFFORT, checked above
    # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-tainted-env-args.dangerous-subprocess-use-tainted-env-args
    p = subprocess.run(cmd, cwd=d, input=prompt, env=ENV, capture_output=True, encoding="utf-8", errors="replace", timeout=600)
    out = {"variant": variant, "task": task, "n": n, "tools": [], "text": "", "cost": 0, "turns": 0,
           "in": 0, "out": 0, "tool_chars": 0, "error": True, "cw": 0, "cr": 0, "fresh": 0, "reqs": [], "loc": 0, "first_cw": None, "first_cr": None}
    inputs = []
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        msg = e.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if e.get("type") == "assistant":
            if out["first_cw"] is None:
                u0 = msg.get("usage", {})
                out["first_cw"], out["first_cr"] = u0.get("cache_creation_input_tokens", 0), u0.get("cache_read_input_tokens", 0)
            if msg.get("id") not in out["reqs"]:
                out["reqs"].append(msg.get("id"))
            inputs += [c["input"] for c in content if c["type"] == "tool_use"]
            out["tools"] += [f'{c["name"]} {json.dumps(c["input"])[:90]}' for c in content if c["type"] == "tool_use"]
        if e.get("type") == "user" and isinstance(content, list):
            out["tool_chars"] += sum(len(json.dumps(c.get("content", ""))) for c in content if c.get("type") == "tool_result")
        if e.get("type") == "system" and e.get("subtype") == "init":
            out["cli"] = e.get("claude_code_version")
        if e.get("type") == "result":
            session = e.get("session_id")
            u = e.get("usage", {})
            out.update(error=e.get("is_error"), text=e.get("result", ""), cost=e.get("total_cost_usd", 0),
                       turns=e.get("num_turns"), out=u.get("output_tokens", 0),
                       fresh=u.get("input_tokens", 0), cw=u.get("cache_creation_input_tokens", 0), cr=u.get("cache_read_input_tokens", 0))
    transcripts = CONFIG / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(d))
    rows = [r for r in panel.read_requests(transcripts) if session and session in r["file"]]
    for r in rows:
        panel.add_cost(r)
    out["usd"] = panel.total_usd(rows)
    out["models"] = sorted({r["model"] for r in rows})
    if not rows or any(r["usd"] is None for r in rows):
        out["error"] = True  # never report a cost that is missing part of the run
    out["ok"] = check(task, d, out["text"])
    out["outside"] = outside(d, inputs)
    out["reqs"] = len(out["reqs"])
    base = project()
    out["loc"] = sum(max(0, len(f.read_text(encoding="utf-8", errors="replace").splitlines()) - len(base.get(f.relative_to(d).as_posix(), "").splitlines()))
                     for f in d.rglob("*.py") if ".claude" not in f.parts)
    if not out["error"]:
        saved.write_text(json.dumps(out), encoding="utf-8")
    print(variant, task, n, "ok" if out["ok"] else "FAIL", round(out["usd"], 3), flush=True)
    return out


def split(spec):
    parts = [Path(p) for p in spec.split("+")] if spec else []
    return (next((p for p in parts if p.suffix == ".md"), None), next((p for p in parts if p.suffix == ".json"), None))


def warm(variant, spec):
    """One throwaway request per variant, so no measured run pays for a cold system prompt."""
    run((variant, spec, next(iter(TASKS)), "warmup"))


def report(res):
    """Cost per variant against "none", paired by repetition: mean change and its standard error."""
    print("model:", ", ".join(sorted({m for x in res for m in x["models"]})), "| runs with errors:", sum(x["error"] for x in res),
          "| calls outside the project:", sum(x.get("outside", 0) for x in res))
    res = [x for x in res if not x["error"]]
    names = list(dict.fromkeys(x["variant"] for x in res))
    reps = sorted({x["n"] for x in res})
    block = {v: [statistics.mean(x["usd"] for x in res if x["variant"] == v and x["n"] == n) for n in reps] for v in names}
    print(f"{'variant':12}{'passed':>9}{'USD/task':>10}{'vs none':>9}{'se':>6}{'output':>8}{'requests':>10}")
    for v in names:
        rows = [x for x in res if x["variant"] == v]
        change = [(a / b - 1) * 100 for a, b in zip(block[v], block["none"])]
        se = statistics.stdev(change) / len(change) ** .5 if len(change) > 1 else 0
        print(f"{v:12}{sum(x['ok'] for x in rows):>5}/{len(rows):<3}{statistics.mean(x['usd'] for x in rows):>10.4f}"
              f"{statistics.mean(change):>+8.0f}%{se:>6.1f}{statistics.mean(x['out'] for x in rows):>8.0f}"
              f"{statistics.mean(x['reqs'] for x in rows):>10.1f}")


def main():
    global TASKS
    if sys.argv[1] == "report":
        return report(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
    TASKS = SETS[sys.argv[2]]
    target, reps = Path(sys.argv[3]), int(sys.argv[4])
    variants = []
    for arg in sys.argv[5:]:
        name, _, files = arg.partition("=")
        variants.append((name, "+".join(str(Path(f).resolve()) for f in files.split("+")) if files else None))
    res = []
    for v, s in variants:
        warm(v, s)
    with ThreadPoolExecutor(3) as ex:
        for n in range(reps):  # one block per repetition, shuffled inside, so variants stay paired in time
            cases = [(v, s, t, n) for t in TASKS for v, s in variants]
            random.Random(n).shuffle(cases)
            res += list(ex.map(run, cases))
    target.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    report(res)


if __name__ == "__main__":
    main()
