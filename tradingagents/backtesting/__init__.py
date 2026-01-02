"""Backtesting Engine Module.

Provides historical backtesting capabilities for TradingAgents.
"""

from .engine import BacktestEngine, BacktestResult
from .portfolio import BacktestPortfolio, Trade
from .metrics import (
    calculate_sharpe_ratio,
    calculate_max_drawdown,
    calculate_win_rate,
    calculate_profit_factor,
    calculate_sortino_ratio,
    calculate_calmar_ratio,
    calculate_all_metrics,
)
from .report import BacktestReporter

__all__ = [
    "BacktestEngine",
    "BacktestResult",
    "BacktestPortfolio",
    "Trade",
    "calculate_sharpe_ratio",
    "calculate_max_drawdown",
    "calculate_win_rate",
    "calculate_profit_factor",
    "calculate_sortino_ratio",
    "calculate_calmar_ratio",
    "calculate_all_metrics",
    "BacktestReporter",
]
