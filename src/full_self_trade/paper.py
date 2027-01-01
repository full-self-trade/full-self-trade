"""Paper engine: virtual balance, fees and slippage, no real orders."""
from dataclasses import dataclass, field

from .policy import Policy


@dataclass
class PaperAccount:
    name: str
    policy: Policy = field(default_factory=Policy)
    cash: float = 0.0
    positions: dict[str, float] = field(default_factory=dict)  # symbol -> qty
    peak_equity: float = 0.0
    halted: bool = False

    def __post_init__(self) -> None:
        if self.cash == 0.0:
            self.cash = self.policy.starting_equity
        self.peak_equity = max(self.peak_equity, self.cash)

    def equity(self, prices: dict[str, float]) -> float:
        return self.cash + sum(q * prices[s] for s, q in self.positions.items())

    def buy(self, symbol: str, price: float, notional: float) -> dict:
        fill = price * (1 + self.policy.slippage_rate)
        fee = notional * self.policy.fee_rate
        if self.halted:
            return {"ok": False, "reason": "halted by drawdown brake"}
        if notional + fee > self.cash:
            return {"ok": False, "reason": "insufficient paper cash"}
        qty = notional / fill
        self.cash -= notional + fee
        self.positions[symbol] = self.positions.get(symbol, 0.0) + qty
        return {"ok": True, "side": "buy", "symbol": symbol, "qty": qty,
                "fill": fill, "fee": fee}

    def sell_all(self, symbol: str, price: float) -> dict:
        qty = self.positions.pop(symbol, 0.0)
        if qty == 0.0:
            return {"ok": False, "reason": "no position"}
        fill = price * (1 - self.policy.slippage_rate)
        proceeds = qty * fill
        fee = proceeds * self.policy.fee_rate
        self.cash += proceeds - fee
        return {"ok": True, "side": "sell", "symbol": symbol, "qty": qty,
                "fill": fill, "fee": fee}

    def mark(self, prices: dict[str, float]) -> float:
        eq = self.equity(prices)
        self.peak_equity = max(self.peak_equity, eq)
        if eq < self.peak_equity * (1 - self.policy.max_drawdown_brake):
            self.halted = True
        return eq
