"""The five analyst heads (Bitget Signal roles) and the AI council.

Heads produce views; the council (sixth face of the cube) combines them.
LLM wiring via OpenRouter Agent SDK lands in phase 1; the deterministic
stubs here keep the league honest and testable offline.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class View:
    head: str
    symbol: str
    score: float          # -1 bearish .. +1 bullish
    rationale: str


HEADS = ("macro", "onchain", "sentiment", "technical", "news")


def stub_views(symbol: str) -> list[View]:
    return [View(h, symbol, 0.0, "awaiting phase-1 agent wiring") for h in HEADS]


def council(views: list[View], weights: dict[str, float] | None = None) -> float:
    """Weighted mean of head scores; weights evolve by scored performance."""
    if not views:
        return 0.0
    weights = weights or {}
    total = sum(weights.get(v.head, 1.0) for v in views)
    return sum(v.score * weights.get(v.head, 1.0) for v in views) / total
