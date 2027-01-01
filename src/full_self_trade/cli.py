"""fst — run one league cycle against live public prices."""
import argparse

from .league import League
from .market import fetch_price


def main() -> None:
    parser = argparse.ArgumentParser(prog="fst")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--price", type=float, default=None,
                        help="override price (offline/testing)")
    args = parser.parse_args()
    price = args.price if args.price is not None else fetch_price(args.symbol)
    table = League().cycle(args.symbol, price)
    print(f"{args.symbol} @ {price}")
    for name, equity in sorted(table.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<14} ${equity:,.2f}")


if __name__ == "__main__":
    main()
