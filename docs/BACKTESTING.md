# Backtesting Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework. Backtesting is one of the extended features added to this fork.

A comprehensive guide to the TradingAgents Backtesting Engine for historical strategy validation.

---

## Overview

The Backtesting Engine enables you to test trading strategies against historical market data. This helps validate that your approach would have worked in the past before risking real capital.

**Key Benefits:**
- **Validate Strategies** - Test ideas against real historical data
- **Measure Performance** - Calculate Sharpe ratio, drawdown, win rate, and more
- **Optimize Parameters** - Find the best settings for your strategy
- **Build Confidence** - Understand how your strategy performs across market conditions

---

## Quick Start

### One-Line Backtest

```python
from tradingagents.backtesting import quick_backtest

results = quick_backtest(
    ticker="AAPL",
    start_date="2024-01-01",
    end_date="2024-06-30",
    initial_capital=100000
)

print(f"Total Return: {results.total_return:.2%}")
print(f"Sharpe Ratio: {results.sharpe_ratio:.2f}")
print(f"Max Drawdown: {results.max_drawdown:.2%}")
```

Output:
```
Total Return: 15.23%
Sharpe Ratio: 1.45
Max Drawdown: 8.72%
```

---

## Core Concepts

### How Backtesting Works

```
┌─────────────────────────────────────────────────────────────┐
│                     Backtesting Flow                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Load Historical Data                                     │
│     └── Price data, fundamentals, news for date range       │
│                                                              │
│  2. Initialize Portfolio                                     │
│     └── Starting capital, positions, metrics                 │
│                                                              │
│  3. For Each Trading Day:                                    │
│     ├── Run TradingAgents analysis                          │
│     ├── Generate trading signal (BUY/SELL/HOLD)             │
│     ├── Execute trades with slippage/commission             │
│     └── Update portfolio value                               │
│                                                              │
│  4. Calculate Performance Metrics                            │
│     └── Sharpe, drawdown, win rate, etc.                    │
│                                                              │
│  5. Generate Report                                          │
│     └── Equity curve, trade log, statistics                 │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Key Metrics Explained

| Metric | Formula | Good Value | Interpretation |
|--------|---------|------------|----------------|
| **Total Return** | (End - Start) / Start | > 0% | Overall profitability |
| **Sharpe Ratio** | (Return - Rf) / StdDev * sqrt(252) | > 1.0 | Risk-adjusted returns |
| **Sortino Ratio** | (Return - Rf) / DownsideStdDev | > 1.5 | Downside risk-adjusted |
| **Max Drawdown** | max((Peak - Trough) / Peak) | < 20% | Worst decline from peak |
| **Calmar Ratio** | Annual Return / Max Drawdown | > 0.5 | Return per unit of risk |
| **Win Rate** | Winning Trades / Total Trades | > 50% | Consistency |
| **Profit Factor** | Gross Profits / Gross Losses | > 1.5 | Profit efficiency |

---

## Basic Usage

### Single Stock Backtest

```python
from tradingagents.backtesting import BacktestEngine
from tradingagents.graph.trading_graph import TradingAgentsGraph

# Create strategy using TradingAgents
ta = TradingAgentsGraph(config=config)

class MyStrategy:
    def generate_signal(self, date: str, ticker: str):
        state, decision = ta.propagate(ticker, date)
        if "BUY" in decision:
            return "BUY"
        elif "SELL" in decision:
            return "SELL"
        return "HOLD"

# Run backtest
engine = BacktestEngine(
    strategy=MyStrategy(),
    initial_capital=100000,
    commission=0.001,   # 0.1%
    slippage=0.0005     # 0.05%
)

results = engine.run(
    ticker="AAPL",
    start_date="2024-01-01",
    end_date="2024-06-30"
)

# View results
print(f"Total Return: {results.total_return:.2%}")
print(f"Sharpe Ratio: {results.sharpe_ratio:.2f}")
print(f"Max Drawdown: {results.max_drawdown:.2%}")
print(f"Win Rate: {results.win_rate:.1%}")
print(f"Total Trades: {results.total_trades}")
```

### Multi-Stock Backtest

```python
# Test across multiple stocks
results = engine.run_multi_ticker(
    tickers=["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"],
    start_date="2024-01-01",
    end_date="2024-06-30",
    rebalance_frequency="weekly"  # "daily", "weekly", "monthly"
)

# Portfolio-level results
print(f"Portfolio Return: {results.total_return:.2%}")
print(f"Portfolio Sharpe: {results.sharpe_ratio:.2f}")

# Per-ticker breakdown
print("\nPer-Ticker Performance:")
for ticker, perf in results.per_ticker.items():
    print(f"  {ticker}: {perf.total_return:>8.2%} (Sharpe: {perf.sharpe_ratio:.2f})")
```

---

## Configuration Options

### BacktestConfig

```python
from tradingagents.backtesting import BacktestEngine, BacktestConfig

config = BacktestConfig(
    # Capital
    initial_capital=100000,

    # Costs
    commission=0.001,          # 0.1% per trade
    slippage=0.0005,           # 0.05% price impact

    # Position Sizing
    position_sizing="fixed_fraction",  # Options: "fixed_shares", "fixed_fraction", "volatility_scaled"
    position_size=0.1,         # 10% of portfolio per trade
    max_positions=5,           # Maximum concurrent positions

    # Risk Management
    stop_loss=0.05,            # 5% stop loss
    take_profit=0.15,          # 15% take profit
    trailing_stop=None,        # Optional trailing stop

    # Execution
    execution_delay=0,         # Days delay for execution (0 = same day)
    allow_shorting=False,      # Allow short selling

    # Data
    data_frequency="daily",    # "daily", "hourly", "minute"
)

engine = BacktestEngine(config=config)
```

### Position Sizing Methods

| Method | Description | Use Case |
|--------|-------------|----------|
| `fixed_shares` | Same number of shares per trade | Simple testing |
| `fixed_fraction` | Fixed % of portfolio per trade | Standard approach |
| `volatility_scaled` | Position size inversely proportional to volatility | Risk parity |
| `kelly` | Kelly Criterion optimal sizing | Maximum growth |

```python
# Fixed fraction example
config = BacktestConfig(
    position_sizing="fixed_fraction",
    position_size=0.1  # 10% per trade
)

# Volatility-scaled example
config = BacktestConfig(
    position_sizing="volatility_scaled",
    target_volatility=0.15  # Target 15% annualized vol
)
```

---

## Advanced Usage

### Walk-Forward Analysis

Test strategy robustness with rolling windows:

```python
from tradingagents.backtesting import walk_forward_analysis

results = walk_forward_analysis(
    strategy=MyStrategy(),
    ticker="AAPL",
    start_date="2023-01-01",
    end_date="2024-06-30",
    train_period="6M",    # 6 months training
    test_period="1M",     # 1 month testing
    step="1M"             # Roll forward 1 month
)

# Results for each window
for window in results.windows:
    print(f"{window.test_start} to {window.test_end}:")
    print(f"  Return: {window.return_pct:.2%}")
    print(f"  Sharpe: {window.sharpe:.2f}")
```

### Monte Carlo Simulation

Test strategy under randomized conditions:

```python
from tradingagents.backtesting import monte_carlo_backtest

# Run 1000 simulations with randomized order execution
mc_results = monte_carlo_backtest(
    strategy=MyStrategy(),
    ticker="AAPL",
    start_date="2024-01-01",
    end_date="2024-06-30",
    num_simulations=1000
)

print(f"Mean Return: {mc_results.mean_return:.2%}")
print(f"Std Dev: {mc_results.std_return:.2%}")
print(f"5th Percentile: {mc_results.percentile_5:.2%}")
print(f"95th Percentile: {mc_results.percentile_95:.2%}")
```

### Parameter Optimization

Find optimal strategy parameters:

```python
from tradingagents.backtesting import optimize_parameters

def strategy_factory(params):
    """Create strategy with given parameters."""
    config = {
        "stop_loss": params["stop_loss"],
        "take_profit": params["take_profit"],
        "position_size": params["position_size"]
    }
    return MyStrategy(config)

# Define parameter space
param_grid = {
    "stop_loss": [0.03, 0.05, 0.08],
    "take_profit": [0.10, 0.15, 0.20],
    "position_size": [0.05, 0.10, 0.15]
}

# Run optimization
best_params, all_results = optimize_parameters(
    strategy_factory=strategy_factory,
    param_grid=param_grid,
    ticker="AAPL",
    start_date="2024-01-01",
    end_date="2024-06-30",
    optimize_metric="sharpe_ratio"  # or "total_return", "calmar_ratio"
)

print(f"Best Parameters: {best_params}")
print(f"Best Sharpe: {all_results[0].sharpe_ratio:.2f}")
```

---

## Reports and Visualization

### Generate HTML Report

```python
# Generate interactive HTML report
engine.generate_report(results, output_path="backtest_report.html")
```

Report includes:
- **Equity Curve** - Portfolio value over time
- **Drawdown Chart** - Underwater curve
- **Monthly Returns Heatmap** - Returns by month/year
- **Trade Log** - All executed trades
- **Performance Statistics** - Key metrics summary

### Generate PDF Tearsheet

```python
# Professional PDF report (requires weasyprint)
engine.generate_tearsheet(results, output_path="tearsheet.pdf")
```

### Export Data

```python
# Export to CSV for external analysis
results.export_csv("backtest_results.csv")

# Export equity curve
results.equity_curve.to_csv("equity_curve.csv")

# Export trade log
import pandas as pd
trades_df = pd.DataFrame([t.__dict__ for t in results.trades])
trades_df.to_csv("trades.csv", index=False)
```

---

## Understanding Results

### BacktestResults Structure

```python
@dataclass
class BacktestResults:
    # Time series
    equity_curve: pd.Series          # Daily portfolio value
    daily_returns: pd.Series         # Daily returns
    positions: pd.DataFrame          # Position history

    # Trade data
    trades: List[Trade]              # All executed trades

    # Performance metrics
    total_return: float              # Total return %
    annualized_return: float         # Annualized return %
    sharpe_ratio: float              # Sharpe ratio
    sortino_ratio: float             # Sortino ratio
    max_drawdown: float              # Maximum drawdown %
    calmar_ratio: float              # Calmar ratio
    win_rate: float                  # Win rate %
    profit_factor: float             # Profit factor
    total_trades: int                # Number of trades

    # Period info
    start_date: str
    end_date: str
    trading_days: int
```

### Analyzing Results

```python
# Access equity curve
equity = results.equity_curve
print(f"Starting Value: ${equity.iloc[0]:,.2f}")
print(f"Ending Value: ${equity.iloc[-1]:,.2f}")
print(f"Peak Value: ${equity.max():,.2f}")

# Analyze returns
returns = results.daily_returns
print(f"Best Day: {returns.max():.2%}")
print(f"Worst Day: {returns.min():.2%}")
print(f"Avg Daily Return: {returns.mean():.4%}")
print(f"Daily Volatility: {returns.std():.4%}")

# Analyze trades
winning_trades = [t for t in results.trades if t.pnl > 0]
losing_trades = [t for t in results.trades if t.pnl < 0]
print(f"Winning Trades: {len(winning_trades)}")
print(f"Losing Trades: {len(losing_trades)}")
print(f"Avg Win: ${sum(t.pnl for t in winning_trades) / len(winning_trades):,.2f}")
print(f"Avg Loss: ${sum(t.pnl for t in losing_trades) / len(losing_trades):,.2f}")
```

---

## Best Practices

### 1. Avoid Overfitting

```python
# Use out-of-sample testing
train_results = engine.run(ticker, "2023-01-01", "2023-12-31")  # In-sample
test_results = engine.run(ticker, "2024-01-01", "2024-06-30")   # Out-of-sample

# Compare performance
print(f"Train Sharpe: {train_results.sharpe_ratio:.2f}")
print(f"Test Sharpe: {test_results.sharpe_ratio:.2f}")

# If test performance is much worse, strategy may be overfit
```

### 2. Account for Costs

```python
# Be realistic about trading costs
config = BacktestConfig(
    commission=0.001,   # Include commissions
    slippage=0.0005,    # Include slippage
    # Don't use unrealistic execution assumptions
)
```

### 3. Test Multiple Markets

```python
# Test across different market conditions
bull_market = engine.run(ticker, "2023-01-01", "2023-07-31")   # Bull market
bear_market = engine.run(ticker, "2022-01-01", "2022-06-30")   # Bear market
sideways = engine.run(ticker, "2023-08-01", "2023-12-31")      # Sideways

print("Performance Across Market Conditions:")
print(f"  Bull: {bull_market.total_return:.2%}")
print(f"  Bear: {bear_market.total_return:.2%}")
print(f"  Sideways: {sideways.total_return:.2%}")
```

### 4. Use Walk-Forward Testing

```python
# Don't just backtest on one period
# Use walk-forward to test robustness
wf_results = walk_forward_analysis(strategy, ticker, ...)
```

### 5. Consider Survivorship Bias

```python
# Test on stocks that may have failed
# Not just current market winners
tickers = get_historical_sp500_constituents("2020-01-01")
results = engine.run_multi_ticker(tickers, ...)
```

---

## Troubleshooting

### Common Issues

**Low Win Rate but Profitable:**
```
This is normal - many successful strategies win ~40% but have
larger wins than losses. Check your profit factor and average
win/loss ratio.
```

**Good In-Sample, Poor Out-of-Sample:**
```python
# Likely overfit - simplify strategy
# Reduce number of parameters
# Use longer training period
# Test on more diverse data
```

**Unrealistic Returns:**
```python
# Check for look-ahead bias
# Ensure you're not using future data
# Verify execution delay is realistic
config = BacktestConfig(execution_delay=1)  # 1 day delay
```

**Different Results Each Run:**
```python
# Set random seed for reproducibility
import random
import numpy as np
random.seed(42)
np.random.seed(42)
```

---

## API Reference

### BacktestEngine

```python
class BacktestEngine:
    def __init__(
        self,
        strategy: Strategy = None,
        config: BacktestConfig = None,
        initial_capital: float = 100000,
        commission: float = 0.001,
        slippage: float = 0.0005
    )

    def run(
        self,
        ticker: str,
        start_date: str,
        end_date: str
    ) -> BacktestResults

    def run_multi_ticker(
        self,
        tickers: List[str],
        start_date: str,
        end_date: str,
        rebalance_frequency: str = "daily"
    ) -> BacktestResults

    def generate_report(
        self,
        results: BacktestResults,
        output_path: str
    ) -> None

    def generate_tearsheet(
        self,
        results: BacktestResults,
        output_path: str
    ) -> None
```

### quick_backtest

```python
def quick_backtest(
    ticker: str,
    start_date: str,
    end_date: str,
    initial_capital: float = 100000,
    config: dict = None
) -> BacktestResults
```

---

## Limitations

1. **Past Performance** - Historical results don't guarantee future returns
2. **Data Quality** - Results depend on accuracy of historical data
3. **Market Impact** - Doesn't fully model large order market impact
4. **Survivorship Bias** - May not include delisted stocks
5. **Transaction Costs** - Simplified cost models may differ from reality

---

*Backtesting is for educational purposes. Past performance does not guarantee future results. Always do your own research.*

---

## Acknowledgements

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - Inspired by ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg)
- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - Original multi-agent trading framework
- **[Claude Code](https://claude.ai/code) & Opus 4.5** - AI-generated code and documentation
