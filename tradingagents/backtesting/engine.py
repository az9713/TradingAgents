"""Backtesting Engine - Main orchestrator for historical backtests."""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import yfinance as yf

from .portfolio import BacktestPortfolio, Trade, PortfolioSnapshot
from .metrics import calculate_all_metrics
from .report import BacktestReporter


@dataclass
class BacktestResult:
    """Container for backtest results and metrics."""
    ticker: str
    start_date: str
    end_date: str
    initial_capital: float
    final_value: float
    trades: List[Trade]
    portfolio_history: List[PortfolioSnapshot]
    metrics: Dict[str, float]
    signals: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "ticker": self.ticker,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "initial_capital": self.initial_capital,
            "final_value": self.final_value,
            "metrics": self.metrics,
            "trades": [t.to_dict() if hasattr(t, 'to_dict') else t for t in self.trades],
            "portfolio_history": [s.to_dict() if hasattr(s, 'to_dict') else s for s in self.portfolio_history],
            "signals": self.signals,
        }

    def get_reporter(self) -> BacktestReporter:
        """Get reporter for this result."""
        return BacktestReporter(self)


class BacktestEngine:
    """Non-invasive backtesting wrapper around TradingAgentsGraph."""

    def __init__(
        self,
        graph,
        initial_capital: float = 100000.0,
        position_size_pct: float = 0.1,
        transaction_cost_pct: float = 0.001,
    ):
        """
        Initialize backtest engine.

        Args:
            graph: TradingAgentsGraph instance
            initial_capital: Starting capital
            position_size_pct: Percentage of portfolio for each trade (0.1 = 10%)
            transaction_cost_pct: Transaction cost percentage
        """
        self.graph = graph
        self.initial_capital = initial_capital
        self.position_size_pct = position_size_pct
        self.transaction_cost_pct = transaction_cost_pct

    def run(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        frequency: str = "weekly",
    ) -> BacktestResult:
        """
        Run backtest over date range.

        Args:
            ticker: Stock ticker to backtest
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            frequency: "daily", "weekly", or "monthly"

        Returns:
            BacktestResult with all metrics and trades
        """
        ticker = ticker.upper()

        # Initialize portfolio
        portfolio = BacktestPortfolio(
            initial_capital=self.initial_capital,
            transaction_cost_pct=self.transaction_cost_pct,
        )

        # Get trading dates
        trading_dates = self._get_trading_dates(ticker, start_date, end_date, frequency)

        if not trading_dates:
            raise ValueError(f"No trading dates found for {ticker} between {start_date} and {end_date}")

        # Get historical price data for the entire period
        price_data = self._get_price_data(ticker, start_date, end_date)

        signals = []

        print(f"\nStarting backtest for {ticker}")
        print(f"Period: {start_date} to {end_date}")
        print(f"Trading dates: {len(trading_dates)}")
        print("-" * 50)

        for i, trade_date in enumerate(trading_dates):
            date_str = trade_date.strftime("%Y-%m-%d")
            print(f"[{i+1}/{len(trading_dates)}] Analyzing {date_str}...", end=" ")

            try:
                # Run TradingAgents analysis
                final_state, signal = self.graph.propagate(ticker, date_str)

                # Get price for this date
                price = self._get_price_for_date(price_data, trade_date)
                if price is None:
                    print(f"No price data for {date_str}, skipping")
                    continue

                # Record signal
                signals.append({
                    "date": date_str,
                    "signal": signal,
                    "price": price,
                    "reasoning": final_state.get("final_trade_decision", "")[:200],
                })

                # Execute trade based on signal
                self._execute_signal(
                    portfolio=portfolio,
                    ticker=ticker,
                    signal=signal,
                    price=price,
                    trade_date=trade_date,
                    reasoning=final_state.get("final_trade_decision", ""),
                )

                # Take portfolio snapshot
                portfolio.snapshot(trade_date, {ticker: price})

                print(f"Signal: {signal}, Price: ${price:.2f}")

            except Exception as e:
                print(f"Error on {date_str}: {e}")
                continue

        # Calculate final metrics
        returns = portfolio.get_returns()
        portfolio_values = portfolio.get_portfolio_values()
        trade_dicts = [t.to_dict() for t in portfolio.trades]

        final_value = portfolio_values[-1] if portfolio_values else self.initial_capital

        metrics = calculate_all_metrics(
            returns=returns,
            portfolio_values=portfolio_values,
            trades=trade_dicts,
            initial_value=self.initial_capital,
            final_value=final_value,
        )

        result = BacktestResult(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
            initial_capital=self.initial_capital,
            final_value=final_value,
            trades=portfolio.trades,
            portfolio_history=portfolio.history,
            metrics=metrics,
            signals=signals,
        )

        # Print summary
        result.get_reporter().print_summary()

        return result

    def run_multi_ticker(
        self,
        tickers: List[str],
        start_date: str,
        end_date: str,
        frequency: str = "weekly",
    ) -> Dict[str, BacktestResult]:
        """
        Run backtest across multiple tickers.

        Args:
            tickers: List of stock tickers
            start_date: Start date
            end_date: End date
            frequency: Trading frequency

        Returns:
            Dictionary mapping tickers to their BacktestResults
        """
        results = {}

        for ticker in tickers:
            print(f"\n{'='*60}")
            print(f"BACKTESTING {ticker}")
            print('='*60)

            try:
                results[ticker] = self.run(ticker, start_date, end_date, frequency)
            except Exception as e:
                print(f"Failed to backtest {ticker}: {e}")
                continue

        return results

    def _get_trading_dates(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        frequency: str,
    ) -> List[date]:
        """Get list of trading dates based on frequency."""
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()

        # Get actual trading days from yfinance
        ticker_obj = yf.Ticker(ticker)
        hist = ticker_obj.history(start=start_date, end=end_date)

        if hist.empty:
            return []

        # Get all trading days
        all_trading_days = [d.date() for d in hist.index]

        if frequency == "daily":
            return all_trading_days

        elif frequency == "weekly":
            # Get first trading day of each week
            weekly_dates = []
            current_week = None
            for d in all_trading_days:
                week = d.isocalendar()[1]
                if week != current_week:
                    weekly_dates.append(d)
                    current_week = week
            return weekly_dates

        elif frequency == "monthly":
            # Get first trading day of each month
            monthly_dates = []
            current_month = None
            for d in all_trading_days:
                if d.month != current_month:
                    monthly_dates.append(d)
                    current_month = d.month
            return monthly_dates

        else:
            raise ValueError(f"Unknown frequency: {frequency}")

    def _get_price_data(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
    ) -> Dict[date, float]:
        """Get historical close prices."""
        ticker_obj = yf.Ticker(ticker)
        hist = ticker_obj.history(start=start_date, end=end_date)

        prices = {}
        for idx, row in hist.iterrows():
            prices[idx.date()] = row['Close']

        return prices

    def _get_price_for_date(
        self,
        price_data: Dict[date, float],
        trade_date: date,
    ) -> Optional[float]:
        """Get price for a specific date, or nearest available."""
        if trade_date in price_data:
            return price_data[trade_date]

        # Look for nearest previous date
        for i in range(1, 10):
            check_date = trade_date - timedelta(days=i)
            if check_date in price_data:
                return price_data[check_date]

        return None

    def _execute_signal(
        self,
        portfolio: BacktestPortfolio,
        ticker: str,
        signal: str,
        price: float,
        trade_date: date,
        reasoning: str = "",
    ):
        """Execute a trading signal."""
        signal = signal.upper()

        if signal == "BUY":
            # Calculate position size
            portfolio_value = portfolio.cash + portfolio.get_position_value({ticker: price})
            allocation = portfolio_value * self.position_size_pct
            quantity = int(allocation / price)

            if quantity > 0:
                portfolio.buy(
                    ticker=ticker,
                    price=price,
                    quantity=quantity,
                    trade_date=trade_date,
                    reasoning=reasoning[:200],
                )

        elif signal == "SELL":
            # Sell entire position
            if ticker in portfolio.positions and portfolio.positions[ticker]["quantity"] > 0:
                quantity = portfolio.positions[ticker]["quantity"]
                portfolio.sell(
                    ticker=ticker,
                    price=price,
                    quantity=quantity,
                    trade_date=trade_date,
                    reasoning=reasoning[:200],
                )

        # HOLD does nothing


def quick_backtest(
    ticker: str,
    start_date: str,
    end_date: str,
    config: Dict[str, Any] = None,
    initial_capital: float = 100000.0,
    frequency: str = "weekly",
) -> BacktestResult:
    """
    Convenience function for running a quick backtest.

    Args:
        ticker: Stock ticker
        start_date: Start date
        end_date: End date
        config: TradingAgents config (uses default if None)
        initial_capital: Starting capital
        frequency: Trading frequency

    Returns:
        BacktestResult
    """
    from tradingagents.graph.trading_graph import TradingAgentsGraph

    # Create graph
    graph = TradingAgentsGraph(
        selected_analysts=["market", "news", "fundamentals"],
        config=config,
        debug=False,
    )

    # Create engine and run
    engine = BacktestEngine(
        graph=graph,
        initial_capital=initial_capital,
    )

    return engine.run(ticker, start_date, end_date, frequency)
