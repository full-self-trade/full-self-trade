"""fst — run one league cycle against live public prices."""
import argparse

from .league import League
from .market import fetch_ticker, symbol_for_hour


def main() -> None:
    parser = argparse.ArgumentParser(prog="fst")
    parser.add_argument("--symbol", default=None,
                        help="default: rotate the watchlist by hour")
    parser.add_argument("--price", type=float, default=None,
                        help="override price (offline/testing)")
    args = parser.parse_args()
    symbol = args.symbol or symbol_for_hour()
    if args.price is not None:
        price, context = args.price, None
    else:
        context = fetch_ticker(symbol)
        price = context["price"]
    table = League().cycle(symbol, price, context)
    print(f"{symbol} @ {price}")
    for name, equity in sorted(table.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<14} ${equity:,.2f}")


if __name__ == "__main__":
    main()
