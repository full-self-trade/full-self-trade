"""Persistent league state: accounts survive between hourly cycles."""
import json
from pathlib import Path

from .paper import PaperAccount

STATE = Path("data/state.json")
NAMES = ("council", "buy-and-hold", "monkey", "sok-trade")


def load_accounts(path: Path = STATE) -> dict[str, PaperAccount]:
    accounts = {name: PaperAccount(name) for name in NAMES}
    if path.exists():
        saved = json.loads(path.read_text())
        for name, data in saved.items():
            if name in accounts:
                acc = accounts[name]
                acc.cash = data["cash"]
                acc.positions = data["positions"]
                acc.peak_equity = data["peak_equity"]
                acc.halted = data["halted"]
    return accounts


def save_accounts(accounts: dict[str, PaperAccount], path: Path = STATE) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({
        name: {"cash": a.cash, "positions": a.positions,
               "peak_equity": a.peak_equity, "halted": a.halted}
        for name, a in accounts.items()}, indent=1))
