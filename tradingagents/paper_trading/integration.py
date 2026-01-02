"""Integration with TradingAgentsGraph for Paper Trading."""

from typing import Dict, Any, Optional, Tuple
from datetime import datetime

from .portfolio import VirtualPortfolio, Order, OrderType
from .execution import TradeExecutor, create_yfinance_price_provider


class PaperTradingIntegration:
    """Integrates paper trading with the TradingAgents graph."""

    def __init__(
        self,
        portfolio: VirtualPortfolio,
        position_size_pct: float = 0.1,
        use_stop_loss: bool = True,
        stop_loss_pct: float = 0.08,
    ):
        """
        Initialize paper trading integration.

        Args:
            portfolio: Virtual portfolio to trade with
            position_size_pct: Percentage of portfolio for each trade
            use_stop_loss: Whether to set stop-loss orders
            stop_loss_pct: Stop-loss percentage (0.08 = 8%)
        """
        self.portfolio = portfolio
        self.position_size_pct = position_size_pct
        self.use_stop_loss = use_stop_loss
        self.stop_loss_pct = stop_loss_pct

        # Create executor with yfinance price provider
        try:
            self.price_provider = create_yfinance_price_provider()
        except ImportError:
            self.price_provider = None
            print("Warning: yfinance not available, using manual price input")

        self.executor = None
        if self.price_provider:
            self.executor = TradeExecutor(
                portfolio=self.portfolio,
                price_provider=self.price_provider,
            )

    def analyze_and_trade(
        self,
        graph,
        ticker: str,
        trade_date: str = None,
        auto_execute: bool = False,
    ) -> Tuple[Dict[str, Any], str, Optional[Order]]:
        """
        Run TradingAgents analysis and optionally execute the trade.

        Args:
            graph: TradingAgentsGraph instance
            ticker: Stock ticker to analyze
            trade_date: Date for analysis (None for today)
            auto_execute: Whether to automatically execute the signal

        Returns:
            Tuple of (final_state, signal, order if executed)
        """
        # Use today's date if not specified
        if trade_date is None:
            trade_date = datetime.now().strftime("%Y-%m-%d")

        # Run analysis
        final_state, signal = graph.propagate(ticker, trade_date)

        order = None
        if auto_execute and signal.upper() in ["BUY", "SELL"]:
            order = self.execute_signal(
                ticker=ticker,
                signal=signal,
                reasoning=final_state.get("final_trade_decision", ""),
            )

        return final_state, signal, order

    def execute_signal(
        self,
        ticker: str,
        signal: str,
        reasoning: str = "",
        custom_quantity: Optional[float] = None,
    ) -> Optional[Order]:
        """
        Execute a trading signal.

        Args:
            ticker: Stock ticker
            signal: "BUY", "SELL", or "HOLD"
            reasoning: Reason for the trade
            custom_quantity: Override calculated quantity

        Returns:
            Order object if trade was placed, None otherwise
        """
        signal = signal.upper()

        if signal == "HOLD":
            return None

        if signal not in ["BUY", "SELL"]:
            print(f"Unknown signal: {signal}")
            return None

        # Get current price
        if self.price_provider is None:
            print("Price provider not available. Use manual trading.")
            return None

        try:
            current_price = self.price_provider(ticker)
        except Exception as e:
            print(f"Failed to get price for {ticker}: {e}")
            return None

        # Calculate quantity
        if custom_quantity is not None:
            quantity = custom_quantity
        else:
            quantity = self._calculate_position_size(ticker, signal, current_price)

        if quantity <= 0:
            print(f"Cannot execute {signal} for {ticker}: quantity is 0")
            return None

        # Place order
        order = self.portfolio.place_order(
            ticker=ticker,
            side=signal.lower(),
            quantity=quantity,
            order_type=OrderType.MARKET,
            reasoning=reasoning,
            signal_source="TradingAgents",
        )

        # Execute immediately for market orders
        if self.executor:
            self.executor.execute_market_order_now(order)
            self.portfolio.pending_orders.remove(order)
            self.portfolio.order_history.append(order)

            # Place stop-loss if configured and this is a buy
            if self.use_stop_loss and signal == "BUY":
                stop_price = current_price * (1 - self.stop_loss_pct)
                self.portfolio.place_order(
                    ticker=ticker,
                    side="sell",
                    quantity=quantity,
                    order_type=OrderType.STOP,
                    stop_price=stop_price,
                    reasoning=f"Stop-loss at {self.stop_loss_pct*100}%",
                    signal_source="TradingAgents-StopLoss",
                )

        return order

    def _calculate_position_size(
        self,
        ticker: str,
        signal: str,
        current_price: float,
    ) -> float:
        """Calculate position size based on portfolio value."""
        if signal == "BUY":
            # Calculate how many shares to buy
            portfolio_value = self.portfolio.get_total_value({ticker: current_price})
            allocation = portfolio_value * self.position_size_pct
            quantity = int(allocation / current_price)
            return max(quantity, 0)

        elif signal == "SELL":
            # Sell entire position
            position = self.portfolio.get_position(ticker)
            return position.quantity if position else 0

        return 0

    def get_portfolio_status(self) -> Dict[str, Any]:
        """Get current portfolio status with live prices."""
        prices = {}

        # Get live prices for all positions
        if self.price_provider:
            for ticker in self.portfolio.positions:
                try:
                    prices[ticker] = self.price_provider(ticker)
                except Exception:
                    prices[ticker] = self.portfolio.positions[ticker].avg_cost

        return self.portfolio.get_summary(prices)

    def process_pending_orders(self) -> int:
        """
        Process all pending orders (stop-loss, limit orders).

        Returns:
            Number of orders filled
        """
        if self.executor is None:
            return 0

        filled = self.executor.process_orders()
        return len(filled)
