"""Self-scoring and bounded weight evolution, every 4 hours.

Deterministic: a head earns when its score sign matched the next cycle's
price move for that symbol. Weights move in small bounded steps.
"""
import json
from pathlib import Path

from .heads import HEADS

JOURNAL = Path("data/journal.jsonl")
WEIGHTS = Path("data/weights.json")
STEP, LO, HI = 0.05, 0.2, 3.0


def load_weights() -> dict:
    if WEIGHTS.exists():
        return json.loads(WEIGHTS.read_text())
    return {h: 1.0 for h in HEADS}


def score_heads(journal: Path = JOURNAL) -> dict:
    rows = [json.loads(l) for l in journal.read_text().splitlines()] \
        if journal.exists() else []
    cycles = [r for r in rows if r.get("kind") == "cycle"]
    views = [r for r in rows if r.get("kind") == "view"]
    hits = {h: 0.0 for h in HEADS}
    for i, cyc in enumerate(cycles):
        # Next cycle of the same symbol, whenever rotation brings it back.
        nxt = next((c for c in cycles[i + 1:] if c["symbol"] == cyc["symbol"]),
                   None)
        if nxt is None:
            continue
        move = nxt["price"] - cyc["price"]
        for v in views:
            if v["ts"][:13] == cyc["ts"][:13] and v["symbol"] == cyc["symbol"]:
                hits[v["head"]] += (1 if (v["score"] > 0) == (move > 0)
                                    and v["score"] != 0 else -1)
    return hits


def evolve() -> dict:
    # Idempotent: score_heads() counts the whole journal, so weights are
    # rebuilt from the 1.0 base each time. Adding STEP*hits onto the
    # previous weights would re-apply every past hit every 4 hours.
    hits = score_heads()
    weights = {h: min(HI, max(LO, 1.0 + STEP * hits[h])) for h in HEADS}
    WEIGHTS.parent.mkdir(exist_ok=True)
    WEIGHTS.write_text(json.dumps(weights, indent=1))
    return {"weights": weights, "hits": hits}


if __name__ == "__main__":
    print(evolve())
