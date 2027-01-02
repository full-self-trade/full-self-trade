"""OpenRouter heads: five analysts on the free-models router.

Public data only goes to free-tier models (charter rule 8).
No key or any failure -> neutral stub views; the league never crashes
because a free model had a bad hour.
"""
import asyncio
import json
import os
import re

from .heads import HEADS, View, stub_views

MODEL = os.environ.get("FST_MODEL", "openrouter/free")


def calendar_context() -> str:
    """Seasonality the heads should know; small effects, honest weights."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    month = now.strftime("%B")
    weekend = "weekend, crypto usually quieter" if now.weekday() >= 5 else "weekday"
    return (f" Calendar: {month} {now.year}, {weekend}. Seasonality: "
            "January BTC median +0.7%, gold strongest month; February BTC "
            "friendlier (+9.9% avg); September weak; Sell in May shrank "
            "after publication; 2027 is year 3 of the US presidential "
            "cycle (S&P 500 +17.2% avg since 1950, small sample). "
            "Treat calendar effects as weak priors, not signals.")

HEAD_BRIEFS = {
    "macro": "macro regime: rates, dollar, risk appetite",
    "onchain": "on-chain flows, exchange reserves, whale movement",
    "sentiment": "market sentiment, funding, fear and greed",
    "technical": "technical picture: trend, momentum, volatility",
    "news": "latest crypto and market news flow",
}


async def _ask_head(client, head: str, symbol: str, price: float,
                    context: dict | None = None, brief: str = "") -> View:
    from openrouter_agent import call_model, step_count_is

    ctx = ""
    if context:
        ctx = (f" 24h change {context['change24h_pct']}%, range "
               f"{context['low24h']}-{context['high24h']}, "
               f"quote volume ${context['quote_volume24h']:,.0f}.")
    prompt = (
        f"You are the {head} analyst head ({HEAD_BRIEFS[head]}) in a paper-trading "
        f"league. {symbol} trades at {price}.{ctx}{calendar_context()} "
        f"Live {head} data: {brief[:1000]} Reply with ONLY JSON: "
        '{"score": <-1..1>, "rationale": "<one short sentence>"}'
    )
    result = call_model(
        client,
        {"model": MODEL, "input": prompt, "stop_when": step_count_is(1)},
    )
    text = await result.get_text()
    match = re.search(r"\{.*\}", text, re.S)
    data = json.loads(match.group(0)) if match else {}
    score = max(-1.0, min(1.0, float(data.get("score", 0.0))))
    return View(head, symbol, score, str(data.get("rationale", ""))[:200])


async def _all_heads(symbol: str, price: float,
                     context: dict | None = None) -> list[View]:
    from openrouter_agent import OpenRouter

    client = OpenRouter(api_key=os.environ["OPENROUTER_API_KEY"])
    from .signal import head_briefs
    briefs = head_briefs(symbol)
    return list(await asyncio.gather(
        *(_ask_head(client, h, symbol, price, context, briefs.get(h, ""))
          for h in HEADS)))


def agent_views(symbol: str, price: float,
                context: dict | None = None) -> list[View]:
    if not os.environ.get("OPENROUTER_API_KEY"):
        return stub_views(symbol)
    try:
        return asyncio.run(_all_heads(symbol, price, context))
    except Exception as exc:  # free tier: expect weather
        return [View(h, symbol, 0.0, f"agent unavailable: {type(exc).__name__}")
                for h in HEADS]
