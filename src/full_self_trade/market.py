"""Public market data from Bitget. No keys, no orders, read-only."""
import json
import urllib.request
from datetime import datetime, timezone

BITGET_TICKER = "https://api.bitget.com/api/v2/spot/market/tickers?symbol={symbol}"

# Multi-asset watchlist: crypto, tokenised gold, tokenised US stocks.
WATCHLIST = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XAUTUSDT", "RNVDAUSDT", "RTSLAUSDT")


def fetch_ticker(symbol: str) -> dict:
    req = urllib.request.Request(BITGET_TICKER.format(symbol=symbol),
                                 headers={"User-Agent": "full-self-trade/0.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.load(resp)["data"][0]
    price = float(data["lastPr"])
    open24 = float(data["open"])
    return {
        "symbol": symbol,
        "price": price,
        "change24h_pct": round((price / open24 - 1) * 100, 2) if open24 else 0.0,
        "high24h": float(data["high24h"]),
        "low24h": float(data["low24h"]),
        "quote_volume24h": float(data.get("usdtVolume") or 0),
    }


def fetch_price(symbol: str = "BTCUSDT") -> float:
    return fetch_ticker(symbol)["price"]


def symbol_for_hour(now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    return WATCHLIST[now.hour % len(WATCHLIST)]


def fetch_trend(symbol: str) -> dict:
    """Daily candles: 7d/30d moving averages and realised volatility."""
    url = ("https://api.bitget.com/api/v2/spot/market/candles"
           f"?symbol={symbol}&granularity=1day&limit=31")
    req = urllib.request.Request(url, headers={"User-Agent": "full-self-trade/0.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        rows = json.load(resp)["data"]
    closes = [float(r[4]) for r in rows]
    if len(closes) < 8:
        return {}
    ma7 = sum(closes[-7:]) / 7
    ma30 = sum(closes[-30:]) / min(30, len(closes))
    rets = [closes[i] / closes[i-1] - 1 for i in range(1, len(closes))]
    mean = sum(rets) / len(rets)
    vol = (sum((r - mean) ** 2 for r in rets) / len(rets)) ** 0.5
    return {"ma7": ma7, "ma30": ma30, "daily_vol_pct": round(vol * 100, 2)}
