"""Trade Execution Simulation."""

from typing import Callable, Dict, List, Optional
from datetime import datetime
import random

from .portfolio import VirtualPortfolio, Order, OrderType, OrderStatus


class TradeExecutor:
    """Simulates trade execution with realistic behavior."""

    def __init__(
        self,
        portfolio: VirtualPortfolio,
        price_provider: Callable[[str], float],
        slippage_pct: float = 0.001,
        fill_probability: float = 0.95,
    ):
        """
        Initialize trade executor.

        Args:
            portfolio: Virtual portfolio to execute trades on
            price_provider: Function that returns current price for a ticker
            slippage_pct: Slippage as percentage (0.001 = 0.1%)
            fill_probability: Probability of limit order filling (0-1)
        """
        self.portfolio = portfolio
        self.price_provider = price_provider
        self.slippage_pct = slippage_pct
        self.fill_probability = fill_probability

    def process_orders(self) -> List[Order]:
        """
        Process all pending orders.

        Returns:
            List of orders that were filled
        """
        filled_orders = []
        orders_to_remove = []

        for order in self.portfolio.pending_orders:
            try:
                current_price = self.price_provider(order.ticker)
            except Exception as e:
                print(f"Failed to get price for {order.ticker}: {e}")
                continue

            filled = False

            if order.order_type == OrderType.MARKET:
                filled = self._execute_market_order(order, current_price)
            elif order.order_type == OrderType.LIMIT:
                filled = self._check_limit_order(order, current_price)
            elif order.order_type == OrderType.STOP:
                filled = self._check_stop_order(order, current_price)
            elif order.order_type == OrderType.STOP_LIMIT:
                filled = self._check_stop_limit_order(order, current_price)

            if filled:
                filled_orders.append(order)
                orders_to_remove.append(order)

        # Move filled orders to history
        for order in orders_to_remove:
            self.portfolio.pending_orders.remove(order)
            self.portfolio.order_history.append(order)

        return filled_orders

    def execute_market_order_now(self, order: Order) -> bool:
        """Execute a market order immediately."""
        try:
            current_price = self.price_provider(order.ticker)
            return self._execute_market_order(order, current_price)
        except Exception as e:
            print(f"Failed to execute market order: {e}")
            order.status = OrderStatus.REJECTED
            return False

    def _execute_market_order(self, order: Order, current_price: float) -> bool:
        """Execute a market order with slippage."""
        # Apply slippage
        if order.side == "buy":
            fill_price = current_price * (1 + self.slippage_pct)
        else:
            fill_price = current_price * (1 - self.slippage_pct)

        return self._fill_order(order, fill_price)

    def _check_limit_order(self, order: Order, current_price: float) -> bool:
        """Check if limit order conditions are met."""
        if order.limit_price is None:
            return False

        # Check if price meets limit condition
        can_fill = False
        if order.side == "buy" and current_price <= order.limit_price:
            can_fill = True
        elif order.side == "sell" and current_price >= order.limit_price:
            can_fill = True

        if can_fill and random.random() < self.fill_probability:
            return self._fill_order(order, order.limit_price)

        return False

    def _check_stop_order(self, order: Order, current_price: float) -> bool:
        """Check if stop order is triggered."""
        if order.stop_price is None:
            return False

        # Check if stop is triggered
        triggered = False
        if order.side == "buy" and current_price >= order.stop_price:
            triggered = True
        elif order.side == "sell" and current_price <= order.stop_price:
            triggered = True

        if triggered:
            # Execute as market order
            return self._execute_market_order(order, current_price)

        return False

    def _check_stop_limit_order(self, order: Order, current_price: float) -> bool:
        """Check if stop-limit order conditions are met."""
        if order.stop_price is None or order.limit_price is None:
            return False

        # First check if stop is triggered
        triggered = False
        if order.side == "buy" and current_price >= order.stop_price:
            triggered = True
        elif order.side == "sell" and current_price <= order.stop_price:
            triggered = True

        if triggered:
            # Then check limit condition
            return self._check_limit_order(order, current_price)

        return False

    def _fill_order(self, order: Order, fill_price: float) -> bool:
        """Fill an order and update portfolio."""
        try:
            self.portfolio.execute_trade(
                ticker=order.ticker,
                side=order.side,
                quantity=order.quantity,
                price=fill_price,
                order_id=order.id,
                reasoning=order.reasoning,
            )

            order.status = OrderStatus.FILLED
            order.filled_at = datetime.now()
            order.filled_price = fill_price
            order.filled_quantity = order.quantity

            return True

        except ValueError as e:
            print(f"Order {order.id} rejected: {e}")
            order.status = OrderStatus.REJECTED
            return False


def create_yfinance_price_provider():
    """Create a price provider using yfinance."""
    import yfinance as yf

    def get_price(ticker: str) -> float:
        """Get current price from yfinance."""
        ticker_obj = yf.Ticker(ticker.upper())
        info = ticker_obj.info
        price = info.get('currentPrice') or info.get('regularMarketPrice')
        if price is None:
            # Fallback to historical data
            hist = ticker_obj.history(period="1d")
            if not hist.empty:
                price = hist['Close'].iloc[-1]
        if price is None:
            raise ValueError(f"Could not get price for {ticker}")
        return float(price)

    return get_price


def create_static_price_provider(prices: Dict[str, float]):
    """Create a price provider using static prices."""
    def get_price(ticker: str) -> float:
        """Get price from static dictionary."""
        ticker = ticker.upper()
        if ticker not in prices:
            raise ValueError(f"No price available for {ticker}")
        return prices[ticker]

    return get_price
