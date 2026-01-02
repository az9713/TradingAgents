"""Performance Metrics for Backtesting."""

from typing import List, Dict, Any
import math


def calculate_sharpe_ratio(
    returns: List[float],
    risk_free_rate: float = 0.02,
    annualization_factor: float = 252,
) -> float:
    """
    Calculate annualized Sharpe ratio.

    Args:
        returns: List of periodic returns (e.g., daily returns)
        risk_free_rate: Annual risk-free rate (default 2%)
        annualization_factor: Trading days per year (default 252)

    Returns:
        Annualized Sharpe ratio
    """
    if not returns or len(returns) < 2:
        return 0.0

    # Calculate mean and std of returns
    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
    std_return = math.sqrt(variance) if variance > 0 else 0

    if std_return == 0:
        return 0.0

    # Annualize
    annualized_return = mean_return * annualization_factor
    annualized_std = std_return * math.sqrt(annualization_factor)

    sharpe = (annualized_return - risk_free_rate) / annualized_std
    return sharpe


def calculate_max_drawdown(portfolio_values: List[float]) -> float:
    """
    Calculate maximum drawdown.

    Args:
        portfolio_values: List of portfolio values over time

    Returns:
        Maximum drawdown as a positive percentage (e.g., 0.15 = 15%)
    """
    if not portfolio_values or len(portfolio_values) < 2:
        return 0.0

    max_drawdown = 0.0
    peak = portfolio_values[0]

    for value in portfolio_values:
        if value > peak:
            peak = value
        drawdown = (peak - value) / peak if peak > 0 else 0
        max_drawdown = max(max_drawdown, drawdown)

    return max_drawdown


def calculate_win_rate(trades: List[Dict[str, Any]]) -> float:
    """
    Calculate percentage of profitable trades.

    Args:
        trades: List of trade dictionaries with 'pnl' field

    Returns:
        Win rate as percentage (0-100)
    """
    # Only count sell trades that have P&L
    sell_trades = [t for t in trades if t.get("action") == "SELL" and "pnl" in t]

    if not sell_trades:
        return 0.0

    winners = sum(1 for t in sell_trades if t.get("pnl", 0) > 0)
    return (winners / len(sell_trades)) * 100


def calculate_profit_factor(trades: List[Dict[str, Any]]) -> float:
    """
    Calculate ratio of gross profits to gross losses.

    Args:
        trades: List of trade dictionaries with 'pnl' field

    Returns:
        Profit factor (> 1 is profitable)
    """
    sell_trades = [t for t in trades if t.get("action") == "SELL" and "pnl" in t]

    if not sell_trades:
        return 0.0

    gross_profit = sum(t["pnl"] for t in sell_trades if t["pnl"] > 0)
    gross_loss = abs(sum(t["pnl"] for t in sell_trades if t["pnl"] < 0))

    if gross_loss == 0:
        return float('inf') if gross_profit > 0 else 0.0

    return gross_profit / gross_loss


def calculate_sortino_ratio(
    returns: List[float],
    risk_free_rate: float = 0.02,
    annualization_factor: float = 252,
) -> float:
    """
    Calculate Sortino ratio (uses downside deviation only).

    Args:
        returns: List of periodic returns
        risk_free_rate: Annual risk-free rate
        annualization_factor: Trading days per year

    Returns:
        Annualized Sortino ratio
    """
    if not returns or len(returns) < 2:
        return 0.0

    mean_return = sum(returns) / len(returns)

    # Calculate downside deviation (only negative returns)
    negative_returns = [r for r in returns if r < 0]
    if not negative_returns:
        return float('inf') if mean_return > 0 else 0.0

    downside_variance = sum(r ** 2 for r in negative_returns) / len(returns)
    downside_deviation = math.sqrt(downside_variance) if downside_variance > 0 else 0

    if downside_deviation == 0:
        return float('inf') if mean_return > 0 else 0.0

    # Annualize
    annualized_return = mean_return * annualization_factor
    annualized_downside = downside_deviation * math.sqrt(annualization_factor)

    sortino = (annualized_return - risk_free_rate) / annualized_downside
    return sortino


def calculate_calmar_ratio(
    returns: List[float],
    max_drawdown: float,
    annualization_factor: float = 252,
) -> float:
    """
    Calculate Calmar ratio (return / max drawdown).

    Args:
        returns: List of periodic returns
        max_drawdown: Maximum drawdown as positive decimal
        annualization_factor: Trading days per year

    Returns:
        Calmar ratio
    """
    if not returns or max_drawdown == 0:
        return 0.0

    mean_return = sum(returns) / len(returns)
    annualized_return = mean_return * annualization_factor

    return annualized_return / max_drawdown


def calculate_cagr(
    initial_value: float,
    final_value: float,
    num_days: int,
) -> float:
    """
    Calculate Compound Annual Growth Rate.

    Args:
        initial_value: Starting portfolio value
        final_value: Ending portfolio value
        num_days: Number of trading days

    Returns:
        CAGR as decimal (e.g., 0.15 = 15%)
    """
    if initial_value <= 0 or num_days <= 0:
        return 0.0

    years = num_days / 252
    if years == 0:
        return 0.0

    return (final_value / initial_value) ** (1 / years) - 1


def calculate_volatility(
    returns: List[float],
    annualization_factor: float = 252,
) -> float:
    """
    Calculate annualized volatility.

    Args:
        returns: List of periodic returns
        annualization_factor: Trading days per year

    Returns:
        Annualized volatility as decimal
    """
    if not returns or len(returns) < 2:
        return 0.0

    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
    std = math.sqrt(variance) if variance > 0 else 0

    return std * math.sqrt(annualization_factor)


def calculate_all_metrics(
    returns: List[float],
    portfolio_values: List[float],
    trades: List[Dict[str, Any]],
    initial_value: float,
    final_value: float,
) -> Dict[str, float]:
    """
    Calculate all performance metrics.

    Args:
        returns: List of daily returns
        portfolio_values: List of portfolio values
        trades: List of trade dictionaries
        initial_value: Starting portfolio value
        final_value: Ending portfolio value

    Returns:
        Dictionary of all metrics
    """
    max_dd = calculate_max_drawdown(portfolio_values)

    return {
        "total_return_pct": ((final_value - initial_value) / initial_value) * 100,
        "cagr": calculate_cagr(initial_value, final_value, len(returns)) * 100,
        "volatility": calculate_volatility(returns) * 100,
        "sharpe_ratio": calculate_sharpe_ratio(returns),
        "sortino_ratio": calculate_sortino_ratio(returns),
        "calmar_ratio": calculate_calmar_ratio(returns, max_dd),
        "max_drawdown_pct": max_dd * 100,
        "win_rate_pct": calculate_win_rate(trades),
        "profit_factor": calculate_profit_factor(trades),
        "num_trades": len(trades),
        "num_winning_trades": sum(1 for t in trades if t.get("action") == "SELL" and t.get("pnl", 0) > 0),
        "num_losing_trades": sum(1 for t in trades if t.get("action") == "SELL" and t.get("pnl", 0) < 0),
    }
