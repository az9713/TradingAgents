"""Backtest Portfolio - Simplified portfolio for backtesting."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Dict, List, Optional, Any


@dataclass
class Trade:
    """Record of a single trade."""
    date: date
    ticker: str
    action: str  # "BUY" or "SELL"
    quantity: float
    price: float
    value: float
    transaction_cost: float
    signal_confidence: Optional[float] = None
    reasoning: Optional[str] = None
    pnl: float = 0.0  # Realized P&L for sells

    def to_dict(self) -> Dict[str, Any]:
        """Convert trade to dictionary."""
        return {
            "date": self.date.isoformat() if isinstance(self.date, date) else self.date,
            "ticker": self.ticker,
            "action": self.action,
            "quantity": self.quantity,
            "price": self.price,
            "value": self.value,
            "transaction_cost": self.transaction_cost,
            "signal_confidence": self.signal_confidence,
            "reasoning": self.reasoning,
            "pnl": self.pnl,
        }


@dataclass
class PortfolioSnapshot:
    """Snapshot of portfolio at a point in time."""
    date: date
    cash: float
    positions_value: float
    total_value: float
    daily_return: float
    cumulative_return: float
    positions: Dict[str, Dict[str, float]]  # ticker -> {quantity, avg_cost, value}

    def to_dict(self) -> Dict[str, Any]:
        """Convert snapshot to dictionary."""
        return {
            "date": self.date.isoformat() if isinstance(self.date, date) else self.date,
            "cash": self.cash,
            "positions_value": self.positions_value,
            "total_value": self.total_value,
            "daily_return": self.daily_return,
            "cumulative_return": self.cumulative_return,
            "positions": self.positions,
        }


class BacktestPortfolio:
    """Portfolio optimized for backtesting."""

    def __init__(
        self,
        initial_capital: float = 100000.0,
        transaction_cost_pct: float = 0.001,
    ):
        """
        Initialize backtest portfolio.

        Args:
            initial_capital: Starting capital
            transaction_cost_pct: Transaction cost as percentage
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.transaction_cost_pct = transaction_cost_pct

        self.positions: Dict[str, Dict[str, float]] = {}  # ticker -> {quantity, avg_cost}
        self.trades: List[Trade] = []
        self.history: List[PortfolioSnapshot] = []

        self._prev_total_value = initial_capital

    def buy(
        self,
        ticker: str,
        price: float,
        quantity: float,
        trade_date: date,
        reasoning: str = "",
    ) -> Optional[Trade]:
        """
        Execute a buy order.

        Args:
            ticker: Stock ticker
            price: Execution price
            quantity: Number of shares
            trade_date: Date of trade
            reasoning: Trade reasoning

        Returns:
            Trade record or None if failed
        """
        ticker = ticker.upper()
        value = price * quantity
        transaction_cost = value * self.transaction_cost_pct
        total_cost = value + transaction_cost

        if total_cost > self.cash:
            print(f"Insufficient cash for buy: need ${total_cost:.2f}, have ${self.cash:.2f}")
            return None

        self.cash -= total_cost

        # Update position
        if ticker not in self.positions:
            self.positions[ticker] = {"quantity": 0, "avg_cost": 0}

        pos = self.positions[ticker]
        total_shares = pos["quantity"] + quantity
        if total_shares > 0:
            pos["avg_cost"] = (pos["quantity"] * pos["avg_cost"] + value) / total_shares
        pos["quantity"] = total_shares

        trade = Trade(
            date=trade_date,
            ticker=ticker,
            action="BUY",
            quantity=quantity,
            price=price,
            value=value,
            transaction_cost=transaction_cost,
            reasoning=reasoning,
        )
        self.trades.append(trade)
        return trade

    def sell(
        self,
        ticker: str,
        price: float,
        quantity: float,
        trade_date: date,
        reasoning: str = "",
    ) -> Optional[Trade]:
        """
        Execute a sell order.

        Args:
            ticker: Stock ticker
            price: Execution price
            quantity: Number of shares (or None to sell all)
            trade_date: Date of trade
            reasoning: Trade reasoning

        Returns:
            Trade record or None if failed
        """
        ticker = ticker.upper()

        if ticker not in self.positions or self.positions[ticker]["quantity"] == 0:
            print(f"No position in {ticker} to sell")
            return None

        pos = self.positions[ticker]
        quantity = min(quantity, pos["quantity"])

        value = price * quantity
        transaction_cost = value * self.transaction_cost_pct
        proceeds = value - transaction_cost

        # Calculate P&L
        cost_basis = pos["avg_cost"] * quantity
        pnl = proceeds - cost_basis

        self.cash += proceeds
        pos["quantity"] -= quantity

        # Remove position if fully closed
        if pos["quantity"] == 0:
            del self.positions[ticker]

        trade = Trade(
            date=trade_date,
            ticker=ticker,
            action="SELL",
            quantity=quantity,
            price=price,
            value=value,
            transaction_cost=transaction_cost,
            reasoning=reasoning,
            pnl=pnl,
        )
        self.trades.append(trade)
        return trade

    def get_position_value(self, prices: Dict[str, float]) -> float:
        """Get total value of all positions."""
        total = 0.0
        for ticker, pos in self.positions.items():
            price = prices.get(ticker, pos["avg_cost"])
            total += pos["quantity"] * price
        return total

    def get_total_value(self, prices: Dict[str, float]) -> float:
        """Get total portfolio value."""
        return self.cash + self.get_position_value(prices)

    def snapshot(self, trade_date: date, prices: Dict[str, float]) -> PortfolioSnapshot:
        """
        Record portfolio state at a point in time.

        Args:
            trade_date: Date of snapshot
            prices: Current prices for all positions

        Returns:
            PortfolioSnapshot object
        """
        positions_value = self.get_position_value(prices)
        total_value = self.cash + positions_value

        # Calculate returns
        daily_return = (total_value - self._prev_total_value) / self._prev_total_value if self._prev_total_value > 0 else 0
        cumulative_return = (total_value - self.initial_capital) / self.initial_capital

        # Create positions snapshot
        positions_snapshot = {}
        for ticker, pos in self.positions.items():
            price = prices.get(ticker, pos["avg_cost"])
            positions_snapshot[ticker] = {
                "quantity": pos["quantity"],
                "avg_cost": pos["avg_cost"],
                "current_price": price,
                "value": pos["quantity"] * price,
                "unrealized_pnl": (price - pos["avg_cost"]) * pos["quantity"],
            }

        snapshot = PortfolioSnapshot(
            date=trade_date,
            cash=self.cash,
            positions_value=positions_value,
            total_value=total_value,
            daily_return=daily_return,
            cumulative_return=cumulative_return,
            positions=positions_snapshot,
        )

        self.history.append(snapshot)
        self._prev_total_value = total_value

        return snapshot

    def get_returns(self) -> List[float]:
        """Get list of daily returns."""
        return [s.daily_return for s in self.history]

    def get_portfolio_values(self) -> List[float]:
        """Get list of portfolio values over time."""
        return [s.total_value for s in self.history]

    def get_realized_pnl(self) -> float:
        """Get total realized P&L."""
        return sum(t.pnl for t in self.trades if t.action == "SELL")

    def get_total_transaction_costs(self) -> float:
        """Get total transaction costs."""
        return sum(t.transaction_cost for t in self.trades)

    def get_summary(self) -> Dict[str, Any]:
        """Get portfolio summary."""
        if not self.history:
            return {
                "initial_capital": self.initial_capital,
                "current_value": self.cash,
                "total_return": 0,
                "total_return_pct": 0,
                "num_trades": 0,
            }

        final = self.history[-1]
        return {
            "initial_capital": self.initial_capital,
            "final_value": final.total_value,
            "total_return": final.total_value - self.initial_capital,
            "total_return_pct": final.cumulative_return * 100,
            "cash": self.cash,
            "positions_value": final.positions_value,
            "num_trades": len(self.trades),
            "num_positions": len(self.positions),
            "realized_pnl": self.get_realized_pnl(),
            "transaction_costs": self.get_total_transaction_costs(),
        }
