"""Run: python tests/test_panel.py"""
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "sovina"))
import panel  # noqa: E402

NOW = datetime.now(timezone.utc).isoformat()


def line(mid, out, block, model="claude-sonnet-5-6"):
    usage = {"input_tokens": 1000, "cache_read_input_tokens": 1_000_000, "output_tokens": out,
             "cache_creation_input_tokens": 100_000, "cache_creation": {"ephemeral_1h_input_tokens": 100_000}}
    return json.dumps({"type": "assistant", "timestamp": NOW, "cwd": "/home/SEGREDO-projeto",
                       "message": {"id": mid, "model": model, "usage": usage, "content": [block]}}) + "\n"


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    text = line("m1", 10, {"type": "text", "text": "SEGREDO meu cpf 000.000.000-00"})
    tool = line("m1", 500, {"type": "tool_use", "id": "t1", "name": "<img src=x>", "input": {"f": "SEGREDO"}})
    (root / "a.jsonl").write_text(text + tool + "not json\n" + '{"usage": 1}\n', encoding="utf-8")
    (root / "b.jsonl").write_text(tool, encoding="utf-8")  # a resumed session repeats history
    rows = panel.read_requests(root)
    assert len(rows) == 1 and rows[0]["out"] == 500, rows
    assert panel.read_requests(root, ["a.jsonl", "b.jsonl"]) == []
    panel.add_cost(rows[0])
    # 1000*2 + 100k*4 (1 h write) + 1M*0.10 (read) + 500*10, per million
    assert abs(panel.total_usd(rows) - 0.507) < 1e-9, panel.total_usd(rows)

    # 10k tool tokens: all read from cache here (1M read), at USD 0.10 per million
    assert abs(panel.profile_saving(rows[0]) - .001) < 1e-12
    cold = dict(rows[0], cr=5000)
    assert abs(panel.profile_saving(cold) - (5000 * .1 + 5000 * 4) / 1e6) < 1e-12

    adv = root / "adv"
    adv.mkdir()
    entry = json.loads(line("m2", 10, {"type": "text", "text": "x"}))
    entry["message"]["usage"]["iterations"] = [
        {"type": "message", "output_tokens": 10},
        {"type": "advisor_message", "model": "claude-opus-5-6", "input_tokens": 1_000_000, "output_tokens": 1000}]
    (adv / "c.jsonl").write_text(json.dumps(entry) + "\n" + json.dumps(entry) + "\n", encoding="utf-8")
    both = panel.read_requests(adv)
    assert sorted(r["model"] for r in both) == ["claude-opus-5-6", "claude-sonnet-5-6"], both
    for r in both:
        panel.add_cost(r)
    advisor = next(r for r in both if r["sub"])
    assert abs(panel.total_usd([advisor]) - 4.02) < 1e-9 and panel.profile_saving(advisor) == 0
    assert panel.first_request_median(both)[1] == 1

    report = root / "r.html"
    for f in adv.iterdir():
        f.unlink()
    panel.main(["--dir", str(root), "--out", str(report), "--split", "2000-01-01"])
    page = report.read_text(encoding="utf-8")
    assert "0.51" in page and "claude-sonnet-5-6" in page
    assert "SEGREDO" not in page and "000.000.000-00" not in page, "conversation text leaked into the report"
    assert "<img" not in page and "&lt;img" in page, "tool name not escaped"
    assert "<script" not in page and "http://" not in page and "https://" not in page

    assert panel.prices_for("claude-opus-5-5", 0)[3] == .2
    assert panel.prices_for("claude-haiku-5-5", 200_000) == panel.HAIKU_55_LONG
    assert panel.prices_for("outro-modelo", 0) is None
    assert "Nenhum" in panel.render([], "pt", "1d", None)
print("ok")
