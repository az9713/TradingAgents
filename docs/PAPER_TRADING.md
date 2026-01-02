# Paper Trading Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework. Paper Trading is one of the extended features added to this fork.

A comprehensive guide to the TradingAgents Paper Trading System for risk-free strategy testing.

---

## Overview

The Paper Trading System provides a complete virtual trading environment that simulates real market conditions without risking actual capital. Use it to:

- **Test Strategies** - Validate trading ideas before going live
- **Learn Trading** - Practice without financial risk
- **Track Performance** - Monitor detailed metrics and P&L
- **Integrate with AI** - Execute TradingAgents recommendations automatically

---

## Quick Start

### Installation

Paper trading is included with TradingAgents. No additional installation required.

### Your First Trade

```python
from tradingagents.paper_trading import PaperTradingEngine

# Initialize with $100,000 virtual capital
engine = PaperTradingEngine(initial_cash=100000)

# Buy shares
engine.buy("AAPL", shares=100, price=185.00)

# Check portfolio
print(engine.get_portfolio_summary())
```

Output:
```
Portfolio Summary
═══════════════════════════════════
Cash:        $81,500.00
Positions:
  AAPL:      100 shares @ $185.00 = $18,500.00
───────────────────────────────────
Total Value: $100,000.00
═══════════════════════════════════
```

---

## Core Features

### 1. Portfolio Management

```python
from tradingagents.paper_trading import PaperTradingEngine

engine = PaperTradingEngine(initial_cash=100000)

# Buy operations
engine.buy("AAPL", shares=50, price=185.00)
engine.buy("MSFT", shares=30, price=420.00)

# Sell operations
engine.sell("AAPL", shares=25, price=190.00)

# Get positions
positions = engine.get_positions()
for symbol, pos in positions.items():
    print(f"{symbol}: {pos.shares} shares, Avg Cost: ${pos.avg_cost:.2f}")
```

### 2. Order Types

```python
# Market Order (immediate execution)
engine.buy("AAPL", shares=100, price=185.00)

# Limit Order (executes when price reaches limit)
order_id = engine.submit_limit_order(
    symbol="GOOGL",
    side="buy",
    quantity=50,
    limit_price=140.00,
    time_in_force="gtc"  # Good 'til canceled
)

# Stop Order (triggers when price hits stop)
order_id = engine.submit_stop_order(
    symbol="AAPL",
    side="sell",
    quantity=50,
    stop_price=175.00  # Sell if drops to $175
)

# Stop-Limit Order (combination)
order_id = engine.submit_stop_limit_order(
    symbol="TSLA",
    side="sell",
    quantity=25,
    stop_price=240.00,
    limit_price=235.00
)
```

### 3. Order Time-in-Force Options

| Option | Description |
|--------|-------------|
| `day` | Expires at end of trading day |
| `gtc` | Good 'til canceled - stays active until filled or canceled |
| `ioc` | Immediate-or-cancel - fills immediately or cancels |

### 4. Performance Tracking

```python
# Get realized P&L
realized = engine.get_realized_pnl()
print(f"Realized P&L: ${realized:.2f}")

# Get unrealized P&L (requires current prices)
current_prices = {"AAPL": 192.00, "MSFT": 425.00}
unrealized = engine.get_unrealized_pnl(current_prices)
print(f"Unrealized P&L: ${unrealized:.2f}")

# Full performance report
report = engine.get_performance_report()
print(f"Total Return: {report['total_return']:.2%}")
print(f"Win Rate: {report['win_rate']:.1%}")
print(f"Profit Factor: {report['profit_factor']:.2f}")
print(f"Total Trades: {report['total_trades']}")
```

---

## Market Simulation

### Slippage Modeling

The system simulates realistic market impact based on order size:

```python
# Configure slippage
engine = PaperTradingEngine(
    initial_cash=100000,
    slippage_model="volume_weighted"  # Options: "fixed", "volume_weighted", "none"
)

# Slippage formula for volume_weighted:
# price_impact = base_slippage * sqrt(order_size / avg_volume)
```

**Slippage Models:**

| Model | Description | Best For |
|-------|-------------|----------|
| `none` | No price impact | Quick testing |
| `fixed` | Constant slippage (e.g., 0.1%) | Simple simulations |
| `volume_weighted` | Size-dependent impact | Realistic testing |

### Commission Configuration

```python
engine = PaperTradingEngine(
    initial_cash=100000,
    commission_per_share=0.005,  # $0.005 per share
    min_commission=1.00          # Minimum $1 per trade
)

# Or flat commission
engine = PaperTradingEngine(
    initial_cash=100000,
    commission_flat=4.95         # $4.95 per trade
)
```

---

## State Persistence

### Save Portfolio

```python
# Save current state
engine.save_state("portfolio_2024_05_10.json")
```

Output file structure:
```json
{
  "cash": 78500.00,
  "positions": {
    "AAPL": {
      "shares": 75,
      "avg_cost": 185.00,
      "realized_pnl": 125.00
    },
    "MSFT": {
      "shares": 30,
      "avg_cost": 420.00,
      "realized_pnl": 0.00
    }
  },
  "transactions": [
    {
      "timestamp": "2024-05-10T10:30:00",
      "type": "buy",
      "symbol": "AAPL",
      "shares": 100,
      "price": 185.00,
      "commission": 0.50
    }
  ],
  "pending_orders": []
}
```

### Load Portfolio

```python
# Load previous state
engine = PaperTradingEngine.load_state("portfolio_2024_05_10.json")

# Continue trading
engine.buy("NVDA", shares=20, price=875.00)
```

---

## Integration with TradingAgents

### Basic Integration

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.paper_trading import PaperTradingEngine

# Initialize
ta = TradingAgentsGraph(config=config)
engine = PaperTradingEngine(initial_cash=100000)

# Run analysis
state, decision = ta.propagate("AAPL", "2024-05-10")

# Execute based on decision
if "BUY" in decision:
    current_price = 185.00  # Get real price via yfinance
    shares = int(10000 / current_price)  # $10k position
    engine.buy("AAPL", shares=shares, price=current_price)
    print(f"Executed: BUY {shares} shares @ ${current_price}")
elif "SELL" in decision:
    position = engine.get_position("AAPL")
    if position and position.shares > 0:
        engine.sell("AAPL", shares=position.shares, price=185.00)
        print(f"Executed: SELL {position.shares} shares")
```

### Automated Trading Loop

```python
import yfinance as yf
from datetime import datetime, timedelta

def run_trading_session(tickers, days=5):
    """Run automated paper trading for multiple days."""
    ta = TradingAgentsGraph(config=config)
    engine = PaperTradingEngine(initial_cash=100000)

    for day in range(days):
        date = datetime.now() - timedelta(days=days-day)
        date_str = date.strftime("%Y-%m-%d")

        for ticker in tickers:
            # Get analysis
            state, decision = ta.propagate(ticker, date_str)

            # Get current price
            stock = yf.Ticker(ticker)
            price = stock.history(period="1d")["Close"].iloc[-1]

            # Execute
            if "BUY" in decision:
                shares = int(5000 / price)
                if shares > 0:
                    engine.buy(ticker, shares=shares, price=price)
            elif "SELL" in decision:
                position = engine.get_position(ticker)
                if position:
                    engine.sell(ticker, shares=position.shares, price=price)

    # Final report
    print(engine.get_performance_report())

# Run
run_trading_session(["AAPL", "MSFT", "GOOGL"])
```

---

## Position Sizing Strategies

### Fixed Dollar Amount

```python
def size_position_fixed_dollar(engine, ticker, price, amount=10000):
    """Allocate fixed dollar amount per position."""
    shares = int(amount / price)
    if shares > 0:
        engine.buy(ticker, shares=shares, price=price)
    return shares
```

### Percentage of Portfolio

```python
def size_position_percent(engine, ticker, price, percent=0.05):
    """Allocate percentage of total portfolio value."""
    total_value = engine.get_total_value(get_current_prices())
    amount = total_value * percent
    shares = int(amount / price)
    if shares > 0:
        engine.buy(ticker, shares=shares, price=price)
    return shares
```

### Risk-Based (ATR)

```python
import yfinance as yf

def size_position_risk_based(engine, ticker, price, risk_per_trade=0.01):
    """Size based on volatility (ATR) and risk tolerance."""
    # Get ATR
    stock = yf.Ticker(ticker)
    hist = stock.history(period="30d")
    atr = calculate_atr(hist, period=14)

    # Calculate shares based on risk
    total_value = engine.get_total_value(get_current_prices())
    risk_amount = total_value * risk_per_trade
    shares = int(risk_amount / (2 * atr))  # 2x ATR stop

    if shares > 0:
        engine.buy(ticker, shares=shares, price=price)
    return shares
```

---

## Risk Management

### Stop-Loss Orders

```python
def buy_with_stop_loss(engine, ticker, shares, price, stop_percent=0.08):
    """Buy with automatic stop-loss."""
    # Execute buy
    engine.buy(ticker, shares=shares, price=price)

    # Set stop-loss
    stop_price = price * (1 - stop_percent)
    engine.submit_stop_order(
        symbol=ticker,
        side="sell",
        quantity=shares,
        stop_price=stop_price
    )
    print(f"Bought {shares} {ticker} @ ${price:.2f}")
    print(f"Stop-loss set @ ${stop_price:.2f} ({stop_percent:.0%} below)")
```

### Take-Profit Orders

```python
def buy_with_profit_target(engine, ticker, shares, price, target_percent=0.15):
    """Buy with automatic take-profit."""
    engine.buy(ticker, shares=shares, price=price)

    target_price = price * (1 + target_percent)
    engine.submit_limit_order(
        symbol=ticker,
        side="sell",
        quantity=shares,
        limit_price=target_price,
        time_in_force="gtc"
    )
    print(f"Take-profit set @ ${target_price:.2f} ({target_percent:.0%} above)")
```

### Bracket Orders

```python
def bracket_order(engine, ticker, shares, price, stop_percent=0.05, target_percent=0.10):
    """Entry with both stop-loss and take-profit."""
    # Entry
    engine.buy(ticker, shares=shares, price=price)

    # Stop-loss (half position)
    stop_price = price * (1 - stop_percent)
    engine.submit_stop_order(
        symbol=ticker,
        side="sell",
        quantity=shares // 2,
        stop_price=stop_price
    )

    # Take-profit (half position)
    target_price = price * (1 + target_percent)
    engine.submit_limit_order(
        symbol=ticker,
        side="sell",
        quantity=shares // 2,
        limit_price=target_price,
        time_in_force="gtc"
    )
```

---

## Performance Metrics

### Available Metrics

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Total Return | Overall portfolio growth | (End Value - Start Value) / Start Value |
| Win Rate | Percentage of profitable trades | Winning Trades / Total Trades |
| Profit Factor | Gross profit vs gross loss | Total Profits / Total Losses |
| Average Win | Average profit per winning trade | Sum of Wins / Winning Trades |
| Average Loss | Average loss per losing trade | Sum of Losses / Losing Trades |
| Max Drawdown | Largest peak-to-trough decline | Max((Peak - Trough) / Peak) |
| Sharpe Ratio | Risk-adjusted returns | (Return - Risk-Free) / Std Dev |

### Generating Reports

```python
# Summary report
report = engine.get_performance_report()
for key, value in report.items():
    print(f"{key}: {value}")

# Trade history
trades = engine.get_trade_history()
for trade in trades[-10:]:  # Last 10 trades
    print(f"{trade.timestamp}: {trade.side} {trade.shares} {trade.symbol} @ ${trade.price:.2f}")

# Export to CSV
engine.export_trades_csv("trade_history.csv")
```

---

## Troubleshooting

### Common Issues

**"Insufficient funds" error:**
```python
# Check available cash before buying
available = engine.get_available_cash()
cost = shares * price
if cost > available:
    shares = int(available / price)  # Adjust shares
```

**Position not found:**
```python
# Verify position exists before selling
position = engine.get_position("AAPL")
if position is None or position.shares == 0:
    print("No position to sell")
else:
    engine.sell("AAPL", shares=position.shares, price=current_price)
```

**Pending orders not executing:**
```python
# Manually check and execute pending orders
current_prices = {"AAPL": 190.00, "MSFT": 425.00}
fills = engine.check_pending_orders(current_prices)
for fill in fills:
    print(f"Filled: {fill}")
```

---

## Best Practices

1. **Start Small** - Begin with smaller position sizes while learning
2. **Track Everything** - Use the performance metrics to understand your trading
3. **Save State** - Always save your portfolio state before ending a session
4. **Use Stop-Losses** - Practice proper risk management even in paper trading
5. **Be Realistic** - Use slippage and commission models for accurate simulation
6. **Review Regularly** - Analyze your trade history to improve strategy

---

## API Reference

### PaperTradingEngine

```python
class PaperTradingEngine:
    def __init__(
        self,
        initial_cash: float = 100000,
        slippage_model: str = "volume_weighted",
        commission_per_share: float = 0.0,
        commission_flat: float = 0.0,
        min_commission: float = 0.0
    )

    # Trading operations
    def buy(symbol: str, shares: int, price: float) -> Transaction
    def sell(symbol: str, shares: int, price: float) -> Transaction

    # Order management
    def submit_limit_order(...) -> str  # Returns order_id
    def submit_stop_order(...) -> str
    def submit_stop_limit_order(...) -> str
    def cancel_order(order_id: str) -> bool
    def check_pending_orders(prices: Dict[str, float]) -> List[Fill]

    # Portfolio queries
    def get_positions() -> Dict[str, Position]
    def get_position(symbol: str) -> Optional[Position]
    def get_available_cash() -> float
    def get_total_value(prices: Dict[str, float]) -> float

    # Performance
    def get_realized_pnl() -> float
    def get_unrealized_pnl(prices: Dict[str, float]) -> float
    def get_performance_report() -> Dict[str, Any]
    def get_trade_history() -> List[Transaction]

    # Persistence
    def save_state(path: str) -> None
    @classmethod
    def load_state(path: str) -> PaperTradingEngine
```

---

*Paper Trading is for educational purposes. Always do your own research before making real investment decisions.*

---

## Acknowledgements

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - Inspired by ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg)
- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - Original multi-agent trading framework
- **[Claude Code](https://claude.ai/code) & Opus 4.5** - AI-generated code and documentation
