import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from full_self_trade.heads import council, stub_views
from full_self_trade.league import League
from full_self_trade.journal import Journal
from full_self_trade.paper import PaperAccount


def test_buy_sell_roundtrip_loses_fees():
    acc = PaperAccount("t")
    assert acc.buy("BTCUSDT", 100.0, 500.0)["ok"]
    assert acc.sell_all("BTCUSDT", 100.0)["ok"]
    assert acc.cash < 1000.0  # fees + slippage


def test_drawdown_brake():
    acc = PaperAccount("t")
    acc.buy("BTCUSDT", 100.0, 990.0)
    acc.mark({"BTCUSDT": 80.0})
    assert acc.halted


def test_council_neutral_on_stubs():
    assert council(stub_views("BTCUSDT")) == 0.0


def test_league_cycle(tmp_path):
    league = League(Journal(tmp_path / "j.jsonl"))
    table = league.cycle("BTCUSDT", 100.0)
    assert set(table) == {"council", "buy-and-hold", "monkey", "sok-trade"}
