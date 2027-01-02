"""The league: heads, council, benchmarks — one hourly cycle."""
import random

from .agents import agent_views
from .heads import council
from .journal import Journal
from .paper import PaperAccount


class League:
    def __init__(self, journal: Journal | None = None) -> None:
        self.journal = journal or Journal()
        from .state import load_accounts
        self.accounts = load_accounts()
        # Seed by completed cycles: a fresh Random(42) in every hourly
        # process always drew the same first number, so the monkey
        # never traded. 42+cycle keeps the sequence public/reproducible.
        done = 0
        if self.journal.path.exists():
            done = sum(1 for line in self.journal.path.read_text().splitlines()
                       if '"kind": "cycle"' in line)
        self._rng = random.Random(42 + done)

    def cycle(self, symbol: str, price: float,
              context: dict | None = None) -> dict:
        prices = {symbol: price}
        views = agent_views(symbol, price, context)
        for v in views:
            self.journal.append("view", {"head": v.head, "symbol": symbol,
                                         "score": v.score, "rationale": v.rationale})
        from .evolve import load_weights
        score = council(views, load_weights())

        # Council: trade only on a clear signal.
        if score > 0.3 and symbol not in self.accounts["council"].positions:
            self.journal.append("fill", self.accounts["council"].buy(
                symbol, price, self.accounts["council"].cash * 0.1))
        elif score < -0.3:
            self.journal.append("fill", self.accounts["council"].sell_all(symbol, price))

        # Buy-and-hold: 10% on first sight of a symbol, never sells.
        bh = self.accounts["buy-and-hold"]
        if symbol not in bh.positions:
            self.journal.append("fill", bh.buy(symbol, price, bh.cash * 0.1))
        # Monkey: same timing and 10% size as the council, random direction.
        # The only difference from the council is the brain.
        monkey = self.accounts["monkey"]
        if self._rng.random() < 0.5 and symbol not in monkey.positions:
            self.journal.append("fill", monkey.buy(symbol, price, monkey.cash * 0.1))
        elif symbol in monkey.positions:
            self.journal.append("fill", monkey.sell_all(symbol, price))

        from .market import fetch_price
        for acc in self.accounts.values():
            for held in acc.positions:
                if held not in prices:
                    try:
                        prices[held] = fetch_price(held)
                    except Exception:
                        prices[held] = 0.0
        table = {name: round(acc.mark(prices), 2)
                 for name, acc in self.accounts.items()}
        from .state import save_accounts
        save_accounts(self.accounts)
        self.journal.append("cycle", {"symbol": symbol, "price": price,
                                      "council_score": score, "equity": table})
        from .export import export
        export()
        return table
