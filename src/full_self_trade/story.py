"""Serialised mini-stories from the journal, like Book850/ELI5 chapters.

Each cycle becomes an episode: the five heads speak, the council decides,
the monkey waits. Deterministic text from real journal rows, no invention.
"""
import json
from pathlib import Path

JOURNAL = Path("data/journal.jsonl")
SITE = Path.home() / "projects" / "full-self-trade.github.io" / "story.json"


def episodes(journal: Path = JOURNAL) -> list[dict]:
    rows = [json.loads(l) for l in journal.read_text().splitlines()] \
        if journal.exists() else []
    out, views = [], []
    for r in rows:
        if r.get("kind") == "view":
            views.append(r)
        elif r.get("kind") == "cycle":
            lines = [f"{v['head']}: {v['score']:+.2f} — {v['rationale']}"
                     for v in views if v["symbol"] == r["symbol"]]
            table = ", ".join(f"{k} ${v:,.2f}" for k, v in
                              sorted(r["equity"].items(), key=lambda kv: -kv[1]))
            out.append({
                "ts": r["ts"], "symbol": r["symbol"], "price": r["price"],
                "title": f"{r['symbol']} at {r['price']:,.2f}: council {r['council_score']:+.2f}",
                "body": "\n".join(lines + [f"Table: {table}.",
                                           "The monkey says nothing. To be continued."]),
            })
            views = []
    return out


def export_story() -> list[dict]:
    eps = episodes()[-50:]
    if SITE.parent.exists():
        SITE.write_text(json.dumps({"episodes": eps}, indent=1))
        from xml.sax.saxutils import escape
        items = "".join(
            f"<item><title>{escape(e['title'])}</title>"
            f"<link>https://fst.sok.lv/</link>"
            f"<guid>{escape(e['ts'])}</guid>"
            f"<pubDate>{escape(e['ts'])}</pubDate>"
            f"<description>{escape(e['body'])}</description></item>"
            for e in reversed(eps))
        (SITE.parent / "rss.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<rss version="2.0"><channel>'
            "<title>Full Self Trade³ — the serial</title>"
            "<link>https://fst.sok.lv/</link>"
            "<description>Five AI heads vs a monkey, hourly episodes.</description>"
            f"{items}</channel></rss>")
    return eps


if __name__ == "__main__":
    print(len(export_story()), "episodes")
