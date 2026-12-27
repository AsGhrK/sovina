"""Builds the panel from made-up transcripts, for the README screenshot.

    python docs/demo_panel.py pt demo.html
"""
import json
import random
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "sovina"))
import panel  # noqa: E402

LABEL = {"pt": "Dados de exemplo, inventados.", "en": "Made-up example data."}


def transcripts(folder):
    rnd = random.Random(4)
    start = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
    n = 0
    for day in range(14):
        for session in range(rnd.randint(1, 3)):
            model = rnd.choice(["claude-sonnet-5-6"] * 5 + ["claude-opus-5-6"] * 2 + ["claude-haiku-5-5"])
            context, lines = 52000, []
            for turn in range(rnd.randint(6, 30)):
                n += 1
                new = rnd.randint(500, 6000)
                usage = {"input_tokens": 2, "cache_read_input_tokens": context if turn else 0, "output_tokens": rnd.randint(80, 1600),
                         "cache_creation_input_tokens": new if turn else context,
                         "cache_creation": {"ephemeral_1h_input_tokens": new if turn else context}}
                tool = rnd.choice(["Bash"] * 5 + ["Read"] * 4 + ["Edit"] * 3 + ["Grep", "Write", "Glob"])
                context += new
                lines.append(json.dumps({"type": "assistant", "timestamp": (start + timedelta(days=day, minutes=turn)).isoformat(),
                                         "message": {"id": f"m{n}", "model": model, "usage": usage,
                                                     "content": [{"type": "tool_use", "id": f"t{n}", "name": tool}]}}))
            (folder / f"{day}-{session}.jsonl").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    lang, out = sys.argv[1], Path(sys.argv[2])
    with tempfile.TemporaryDirectory() as tmp:
        transcripts(Path(tmp))
        panel.main(["--dir", tmp, "--days", "0", "--lang", lang, "--out", str(out)])
    page = out.read_text(encoding="utf-8").replace("</h1>", f"</h1><p><b>{LABEL[lang]}</b></p>", 1)
    out.write_text(page, encoding="utf-8", newline="\n")
