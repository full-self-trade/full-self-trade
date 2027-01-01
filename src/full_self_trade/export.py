"""Self-reporting: export league table from journal to the public site."""
import json
from pathlib import Path

JOURNAL = Path("data/journal.jsonl")
SITE = Path.home() / "projects" / "full-self-trade.github.io" / "league.json"


def export(journal: Path = JOURNAL, site: Path = SITE) -> dict:
    cycles = []
    if journal.exists():
        for line in journal.read_text().splitlines():
            row = json.loads(line)
            if row.get("kind") == "cycle":
                cycles.append({k: row[k] for k in
                               ("ts", "symbol", "price", "council_score", "equity")})
    payload = {"cycles": cycles[-100:], "latest": cycles[-1] if cycles else None}
    if site.parent.exists():
        site.write_text(json.dumps(payload, indent=1))
    from .story import export_story
    export_story()
    return payload
