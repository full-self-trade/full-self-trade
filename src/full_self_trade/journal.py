"""Append-only journal. Every decision, fill and verdict, forever."""
import json
from datetime import datetime, timezone
from pathlib import Path


class Journal:
    def __init__(self, path: str | Path = "data/journal.jsonl") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, kind: str, payload: dict) -> dict:
        row = {"ts": datetime.now(timezone.utc).isoformat(),
               "kind": kind, **payload}
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
