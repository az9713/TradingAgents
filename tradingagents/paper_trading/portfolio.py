"""Virtual Portfolio for Paper Trading."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
import uuid


class OrderType(Enum):
    """Types of orders supported."""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"


class OrderStatus(Enum):
    """Status of an order."""
    PENDING = "pending"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    EXPIRED = "expired"


@dataclass
class Order:
    """Represents a trading order."""
    id: str
    ticker: str
    order_type: OrderType
    side: str  # "buy" or "sell"
    quantity: float
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    filled_at: Optional[datetime] = None
    filled_price: Optional[float] = None
    filled_quantity: float = 0.0
    reasoning: str = ""
    signal_source: str = ""  # e.g., "TradingAgents", "Manual"

    def to_dict(self) -> Dict[str, Any]:
        """Convert order to dictionary."""
        return {
            "id": self.id,
            "ticker": self.ticker,
            "order_type": self.order_type.value,
            "side": self.side,
            "quantity": self.quantity,
            "limit_price": self.limit_price,
            "stop_price": self.stop_price,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "filled_at": self.filled_at.isoformat() if self.filled_at else None,
            "filled_price": self.filled_price,
            "filled_quantity": self.filled_quantity,
            "reasoning": self.reasoning,
            "signal_source": self.signal_source,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Order":
        """Create order from dictionary."""
        return cls(
            id=data["id"],
            ticker=data["ticker"],
            order_type=OrderType(data["order_type"]),
            side=data["side"],
            quantity=data["quantity"],
            limit_price=data.get("limit_price"),
            stop_price=data.get("stop_price"),
            status=OrderStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            filled_at=datetime.fromisoformat(data["filled_at"]) if data.get("filled_at") else None,
            filled_price=data.get("filled_price"),
            filled_quantity=data.get("filled_quantity", 0.0),
            reasoning=data.get("reasoning", ""),
            signal_source=data.get("signal_source", ""),
        )


@dataclass
class Position:
    """Tracks a position in a security."""
    ticker: str
    quantity: float
    avg_cost: float
    realized_pnl: float = 0.0
    first_purchase_date: Optional[datetime] = None
    last_update_date: Optional[datetime] = None

    @property
    def cost_basis(self) -> float:
        """Total cost basis for the position."""
        return self.quantity * self.avg_cost

    def get_market_value(self, current_price: float) -> float:
        """Get current market value."""
        return self.quantity * current_price

    def get_unrealized_pnl(self, current_price: float) -> float:
        """Get unrealized P&L."""
        return (current_price - self.avg_cost) * self.quantity

    def get_unrealized_pnl_pct(self, current_price: float) -> float:
        """Get unrealized P&L as percentage."""
        if self.avg_cost == 0:
            return 0.0
        return ((current_price - self.avg_cost) / self.avg_cost) * 100

    def update(self, quantity_delta: float, price: float) -> float:
        """
        Update position with a new trade.

        Args:
            quantity_delta: Positive for buys, negative for sells
            price: Execution price

        Returns:
            Realized P&L from this trade (if closing/reducing position)
        """
        realized_pnl = 0.0
        now = datetime.now()

        if quantity_delta > 0:
            # Buying - update average cost
            total_cost = (self.quantity * self.avg_cost) + (quantity_delta * price)
            self.quantity += quantity_delta
            self.avg_cost = total_cost / self.quantity if self.quantity > 0 else 0

            if self.first_purchase_date is None:
                self.first_purchase_date = now

        elif quantity_delta < 0:
            # Selling - realize P&L on sold shares
            shares_sold = abs(quantity_delta)
            if shares_sold > self.quantity:
                shares_sold = self.quantity  # Can't sell more than we have

            realized_pnl = (price - self.avg_cost) * shares_sold
            self.realized_pnl += realized_pnl
            self.quantity -= shares_sold

        self.last_update_date = now
        return realized_pnl

    def to_dict(self) -> Dict[str, Any]:
        """Convert position to dictionary."""
        return {
            "ticker": self.ticker,
            "quantity": self.quantity,
            "avg_cost": self.avg_cost,
            "realized_pnl": self.realized_pnl,
            "first_purchase_date": self.first_purchase_date.isoformat() if self.first_purchase_date else None,
            "last_update_date": self.last_update_date.isoformat() if self.last_update_date else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Position":
        """Create position from dictionary."""
        return cls(
            ticker=data["ticker"],
            quantity=data["quantity"],
            avg_cost=data["avg_cost"],
            realized_pnl=data.get("realized_pnl", 0.0),
            first_purchase_date=datetime.fromisoformat(data["first_purchase_date"]) if data.get("first_purchase_date") else None,
            last_update_date=datetime.fromisoformat(data["last_update_date"]) if data.get("last_update_date") else None,
        )


class VirtualPortfolio:
    """Virtual portfolio for paper trading."""

    def __init__(
        self,
        portfolio_id: str,
        initial_cash: float = 100000.0,
        transaction_cost_pct: float = 0.001,
    ):
        """
        Initialize virtual portfolio.

        Args:
            portfolio_id: Unique identifier for this portfolio
            initial_cash: Starting cash balance
            transaction_cost_pct: Transaction cost as percentage (0.001 = 0.1%)
        """
        self.portfolio_id = portfolio_id
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.transaction_cost_pct = transaction_cost_pct

        self.positions: Dict[str, Position] = {}
        self.pending_orders: List[Order] = []
        self.order_history: List[Order] = []
        self.transaction_history: List[Dict[str, Any]] = []

        self.created_at = datetime.now()
        self.last_updated = datetime.now()

    def place_order(
        self,
        ticker: str,
        side: str,
        quantity: float,
        order_type: OrderType = OrderType.MARKET,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        reasoning: str = "",
        signal_source: str = "Manual",
    ) -> Order:
        """
        Place a new order.

        Args:
            ticker: Stock ticker symbol
            side: "buy" or "sell"
            quantity: Number of shares
            order_type: Type of order
            limit_price: Price for limit orders
            stop_price: Price for stop orders
            reasoning: Reason for the trade
            signal_source: Source of the signal

        Returns:
            The created Order object
        """
        order = Order(
            id=str(uuid.uuid4())[:8],
            ticker=ticker.upper(),
            order_type=order_type,
            side=side.lower(),
            quantity=quantity,
            limit_price=limit_price,
            stop_price=stop_price,
            reasoning=reasoning,
            signal_source=signal_source,
        )

        self.pending_orders.append(order)
        self.last_updated = datetime.now()
        return order

    def cancel_order(self, order_id: str) -> bool:
        """Cancel a pending order."""
        for i, order in enumerate(self.pending_orders):
            if order.id == order_id:
                order.status = OrderStatus.CANCELLED
                self.order_history.append(order)
                self.pending_orders.pop(i)
                self.last_updated = datetime.now()
                return True
        return False

    def execute_trade(
        self,
        ticker: str,
        side: str,
        quantity: float,
        price: float,
        order_id: Optional[str] = None,
        reasoning: str = "",
    ) -> Dict[str, Any]:
        """
        Execute a trade directly (used by TradeExecutor).

        Args:
            ticker: Stock ticker
            side: "buy" or "sell"
            quantity: Number of shares
            price: Execution price
            order_id: Associated order ID if any
            reasoning: Trade reasoning

        Returns:
            Transaction record
        """
        ticker = ticker.upper()
        transaction_cost = price * quantity * self.transaction_cost_pct
        realized_pnl = 0.0

        if side.lower() == "buy":
            total_cost = (price * quantity) + transaction_cost
            if total_cost > self.cash:
                raise ValueError(f"Insufficient cash. Need ${total_cost:.2f}, have ${self.cash:.2f}")

            self.cash -= total_cost

            if ticker not in self.positions:
                self.positions[ticker] = Position(ticker=ticker, quantity=0, avg_cost=0)

            self.positions[ticker].update(quantity, price)

        elif side.lower() == "sell":
            if ticker not in self.positions or self.positions[ticker].quantity < quantity:
                available = self.positions.get(ticker, Position(ticker, 0, 0)).quantity
                raise ValueError(f"Insufficient shares. Want to sell {quantity}, have {available}")

            realized_pnl = self.positions[ticker].update(-quantity, price)
            proceeds = (price * quantity) - transaction_cost
            self.cash += proceeds

            # Remove position if fully closed
            if self.positions[ticker].quantity == 0:
                del self.positions[ticker]

        # Record transaction
        transaction = {
            "id": str(uuid.uuid4())[:8],
            "order_id": order_id,
            "ticker": ticker,
            "side": side.lower(),
            "quantity": quantity,
            "price": price,
            "value": price * quantity,
            "transaction_cost": transaction_cost,
            "realized_pnl": realized_pnl,
            "cash_after": self.cash,
            "timestamp": datetime.now().isoformat(),
            "reasoning": reasoning,
        }
        self.transaction_history.append(transaction)
        self.last_updated = datetime.now()

        return transaction

    def get_position(self, ticker: str) -> Optional[Position]:
        """Get current position for a ticker."""
        return self.positions.get(ticker.upper())

    def get_total_value(self, prices: Dict[str, float]) -> float:
        """
        Calculate total portfolio value.

        Args:
            prices: Dictionary mapping tickers to current prices
        """
        total = self.cash
        for ticker, position in self.positions.items():
            price = prices.get(ticker, position.avg_cost)
            total += position.get_market_value(price)
        return total

    def get_unrealized_pnl(self, prices: Dict[str, float]) -> float:
        """Calculate total unrealized P&L."""
        total = 0.0
        for ticker, position in self.positions.items():
            price = prices.get(ticker, position.avg_cost)
            total += position.get_unrealized_pnl(price)
        return total

    def get_realized_pnl(self) -> float:
        """Get total realized P&L."""
        return sum(t.get("realized_pnl", 0) for t in self.transaction_history)

    def get_total_transaction_costs(self) -> float:
        """Get total transaction costs paid."""
        return sum(t.get("transaction_cost", 0) for t in self.transaction_history)

    def get_summary(self, prices: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """Get portfolio summary."""
        prices = prices or {}

        # Use avg_cost for any missing prices
        for ticker in self.positions:
            if ticker not in prices:
                prices[ticker] = self.positions[ticker].avg_cost

        total_value = self.get_total_value(prices)
        unrealized_pnl = self.get_unrealized_pnl(prices)
        realized_pnl = self.get_realized_pnl()
        total_pnl = unrealized_pnl + realized_pnl

        return {
            "portfolio_id": self.portfolio_id,
            "cash": self.cash,
            "positions_value": total_value - self.cash,
            "total_value": total_value,
            "initial_value": self.initial_cash,
            "total_return": total_value - self.initial_cash,
            "total_return_pct": ((total_value - self.initial_cash) / self.initial_cash) * 100,
            "unrealized_pnl": unrealized_pnl,
            "realized_pnl": realized_pnl,
            "total_pnl": total_pnl,
            "total_transaction_costs": self.get_total_transaction_costs(),
            "num_positions": len(self.positions),
            "num_trades": len(self.transaction_history),
            "pending_orders": len(self.pending_orders),
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat(),
        }

    def to_dict(self) -> Dict[str, Any]:
        """Serialize portfolio to dictionary."""
        return {
            "portfolio_id": self.portfolio_id,
            "initial_cash": self.initial_cash,
            "cash": self.cash,
            "transaction_cost_pct": self.transaction_cost_pct,
            "positions": {k: v.to_dict() for k, v in self.positions.items()},
            "pending_orders": [o.to_dict() for o in self.pending_orders],
            "order_history": [o.to_dict() for o in self.order_history],
            "transaction_history": self.transaction_history,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VirtualPortfolio":
        """Deserialize portfolio from dictionary."""
        portfolio = cls(
            portfolio_id=data["portfolio_id"],
            initial_cash=data["initial_cash"],
            transaction_cost_pct=data.get("transaction_cost_pct", 0.001),
        )
        portfolio.cash = data["cash"]
        portfolio.positions = {k: Position.from_dict(v) for k, v in data.get("positions", {}).items()}
        portfolio.pending_orders = [Order.from_dict(o) for o in data.get("pending_orders", [])]
        portfolio.order_history = [Order.from_dict(o) for o in data.get("order_history", [])]
        portfolio.transaction_history = data.get("transaction_history", [])
        portfolio.created_at = datetime.fromisoformat(data["created_at"])
        portfolio.last_updated = datetime.fromisoformat(data["last_updated"])
        return portfolio
