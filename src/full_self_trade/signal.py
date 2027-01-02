"""Bitget Signal MCP: fundamental, technical, news, sentiment, on-chain.

Free, no key, public data only. One fetch per hourly cycle, cached to
data/signal-cache.json. Any failure -> empty briefs; heads still vote.
"""
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

ENDPOINT = "https://datahub.noxiaohao.com/mcp"
CACHE = Path("data/signal-cache.json")


def _calls(symbol: str) -> dict[str, tuple[str, dict]]:
    pair = symbol.replace("USDT", "/USDT")
    base = symbol.replace("USDT", "")
    return {
        "macro": ("macro_indicators", {"action": "multi_indicator"}),
        "onchain": ("network_status", {"action": "btc_mempool"}),
        "sentiment": ("sentiment_index", {"action": "current"}),
        "technical": ("technical_analysis",
                      {"action": "full_analysis", "symbol": pair}),
        "news": ("news_feed", {"action": "latest", "keyword": base}),
    }


async def _fetch(symbol: str) -> dict[str, str]:
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    briefs: dict[str, str] = {}
    async with streamable_http_client(ENDPOINT) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for head, (tool, args) in _calls(symbol).items():
                try:
                    result = await session.call_tool(tool, args)
                    text = " ".join(
                        getattr(c, "text", "") for c in result.content)
                    briefs[head] = text[:1200]
                except Exception:
                    briefs[head] = ""
    return briefs


def head_briefs(symbol: str) -> dict[str, str]:
    hour = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H")
    try:
        cached = json.loads(CACHE.read_text())
        if cached.get("hour") == hour and cached.get("symbol") == symbol:
            return cached["briefs"]
    except Exception:
        pass
    try:
        briefs = asyncio.run(_fetch(symbol))
    except Exception:
        return {}
    try:
        CACHE.parent.mkdir(exist_ok=True)
        CACHE.write_text(json.dumps(
            {"hour": hour, "symbol": symbol, "briefs": briefs}))
    except Exception:
        pass
    return briefs
