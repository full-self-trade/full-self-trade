"""Human-set limits. Agents propose; this code decides.

Changing anything here is a human-only act (the "self-" rule).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Policy:
    starting_equity: float = 1000.0      # virtual USD per strategy
    max_risk_per_trade: float = 0.01     # 1% of equity
    max_drawdown_brake: float = 0.10     # halt at -10% from peak
    fee_rate: float = 0.001              # 0.1% paper fee
    slippage_rate: float = 0.0005        # 0.05% paper slippage
    cycle_hours: int = 1
    live_trading: bool = False           # human flips this, never an agent

    def check_order(self, equity: float, notional: float) -> tuple[bool, str]:
        if notional <= 0:
            return False, "notional must be positive"
        if notional > equity * self.max_risk_per_trade * 100:
            return False, "position too large for equity"
        return True, "ok"
