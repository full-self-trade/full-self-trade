"""Public market data from Bitget. No keys, no orders, read-only."""
import json
import urllib.request

BITGET_TICKER = "https://api.bitget.com/api/v2/spot/market/tickers?symbol={symbol}"


def fetch_price(symbol: str = "BTCUSDT") -> float:
    req = urllib.request.Request(BITGET_TICKER.format(symbol=symbol),
                                 headers={"User-Agent": "full-self-trade/0.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.load(resp)
    return float(data["data"][0]["lastPr"])
