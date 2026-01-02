# Options Analysis Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework. Options Analysis is one of the extended features added to this fork.

A comprehensive guide to the TradingAgents Options Chain Analysis module for advanced market insights.

---

## Overview

The Options Analysis module provides tools to analyze derivatives market data, helping you understand market sentiment and potential price movements. Options data can reveal insights not visible in stock prices alone.

**Key Benefits:**
- **Market Sentiment** - Put/call ratios reveal trader expectations
- **Price Targets** - Max pain identifies likely expiration prices
- **Smart Money** - Unusual activity may signal informed trading
- **Volatility Insights** - Implied volatility shows expected moves

---

## Quick Start

### Check Market Sentiment

```python
from tradingagents.agents.utils.options_tools import get_put_call_ratio

result = get_put_call_ratio("AAPL")
print(result)
```

Output:
```
Put/Call Ratio: 0.82
Interpretation: Slightly Bullish
Put Volume: 145,000
Call Volume: 177,000
Analysis: More call buying suggests bullish sentiment
```

---

## Core Tools

### 1. Options Chain Data

Get full options chain with Greeks:

```python
from tradingagents.agents.utils.options_tools import get_options_chain

chain = get_options_chain("AAPL", expiration_date="2024-02-16")
print(chain)
```

Output includes:
- Strike prices
- Call/Put premiums
- Bid/Ask spreads
- Volume and Open Interest
- Implied Volatility
- Greeks (Delta, Gamma, Theta, Vega)

**Chain Data Structure:**

```python
{
    "symbol": "AAPL",
    "expiration": "2024-02-16",
    "spot_price": 185.50,
    "calls": [
        {
            "strike": 180.0,
            "lastPrice": 7.25,
            "bid": 7.20,
            "ask": 7.30,
            "volume": 5420,
            "openInterest": 15230,
            "impliedVolatility": 0.28,
            "inTheMoney": True,
            "delta": 0.72,
            "gamma": 0.045,
            "theta": -0.08,
            "vega": 0.15
        },
        # ... more strikes
    ],
    "puts": [
        # ... put options
    ]
}
```

### 2. Put/Call Ratio

Analyze market sentiment:

```python
from tradingagents.agents.utils.options_tools import get_put_call_ratio

ratio = get_put_call_ratio("TSLA")
```

**Interpreting Put/Call Ratio:**

| Ratio | Sentiment | Meaning |
|-------|-----------|---------|
| < 0.5 | Very Bullish | Heavy call buying, strong optimism |
| 0.5 - 0.7 | Bullish | More calls than puts |
| 0.7 - 1.0 | Neutral | Balanced positioning |
| 1.0 - 1.5 | Bearish | More puts being bought |
| > 1.5 | Very Bearish | Heavy put buying, strong pessimism |

**Note:** Extreme readings can be contrarian indicators - very high put/call ratios sometimes precede rallies.

### 3. Max Pain Price

Find the price where most options expire worthless:

```python
from tradingagents.agents.utils.options_tools import get_max_pain

max_pain = get_max_pain("AAPL", expiration_date="2024-02-16")
print(f"Max Pain: ${max_pain['price']:.2f}")
print(f"Current: ${max_pain['current_price']:.2f}")
print(f"Distance: {max_pain['distance_percent']:.1%}")
```

**Why Max Pain Matters:**
- Stocks often gravitate toward max pain near expiration
- Market makers hedge options, creating price pressure
- Useful for short-term price targets

### 4. Implied Volatility Surface

View IV across strikes and expirations:

```python
from tradingagents.agents.utils.options_tools import get_implied_volatility_surface

iv_surface = get_implied_volatility_surface("NVDA")
```

**IV Surface Data:**

```python
{
    "symbol": "NVDA",
    "current_iv": 0.45,  # At-the-money IV
    "iv_percentile": 72,  # Current IV vs historical
    "surface": [
        {"expiration": "2024-02-16", "strike": 700, "iv": 0.52},
        {"expiration": "2024-02-16", "strike": 750, "iv": 0.48},
        {"expiration": "2024-03-15", "strike": 700, "iv": 0.50},
        # ...
    ],
    "term_structure": {
        "2024-02-16": 0.48,
        "2024-03-15": 0.46,
        "2024-06-21": 0.44
    },
    "skew": {
        "25_delta_put": 0.52,
        "atm": 0.45,
        "25_delta_call": 0.42
    }
}
```

### 5. Unusual Options Activity

Detect large or unusual trades:

```python
from tradingagents.agents.utils.options_tools import analyze_unusual_activity

unusual = analyze_unusual_activity("META", threshold=2.0)

for alert in unusual:
    print(f"Strike: ${alert['strike']}")
    print(f"Type: {alert['type']}")
    print(f"Volume: {alert['volume']:,} (Avg: {alert['avg_volume']:,})")
    print(f"Multiple: {alert['volume_multiple']:.1f}x")
    print(f"Interpretation: {alert['interpretation']}")
    print("---")
```

**Volume Multiple Interpretation:**

| Multiple | Significance |
|----------|-------------|
| 2-3x | Moderately unusual |
| 3-5x | Very unusual |
| 5-10x | Highly unusual |
| > 10x | Extremely unusual |

---

## Understanding Greeks

### Delta

**What it measures:** Rate of change in option price per $1 move in stock

```python
# Delta interpretation
# Call delta: 0.0 to 1.0
# Put delta: -1.0 to 0.0

delta = 0.65  # This call option moves ~$0.65 for every $1 stock move
```

**Trading Applications:**
- Delta 0.50 = At-the-money
- Higher delta = more responsive to stock price
- Use for position hedging calculations

### Gamma

**What it measures:** Rate of change in delta per $1 move in stock

```python
gamma = 0.03  # Delta changes by 0.03 for every $1 stock move
```

**Trading Applications:**
- Highest for at-the-money options
- Higher gamma = more sensitive position
- Important for risk management

### Theta

**What it measures:** Daily time decay in option value

```python
theta = -0.08  # Option loses $0.08 per day (all else equal)
```

**Trading Applications:**
- Always negative for long options
- Accelerates near expiration
- Sellers benefit from theta decay

### Vega

**What it measures:** Sensitivity to implied volatility changes

```python
vega = 0.15  # Option changes $0.15 per 1% IV change
```

**Trading Applications:**
- Buy options when IV is low
- Sell options when IV is high
- Critical for earnings plays

---

## Analysis Strategies

### 1. Earnings Trade Analysis

```python
from tradingagents.agents.utils.options_tools import (
    get_options_chain,
    get_implied_volatility_surface
)

def analyze_earnings_setup(ticker):
    """Analyze options for earnings trade."""
    iv_data = get_implied_volatility_surface(ticker)

    # Check IV percentile
    if iv_data['iv_percentile'] > 80:
        print(f"Warning: IV very high ({iv_data['iv_percentile']}%)")
        print("Options are expensive - consider selling premium")
    else:
        print(f"IV moderate ({iv_data['iv_percentile']}%)")
        print("Options reasonably priced for directional bet")

    # Expected move calculation
    atm_iv = iv_data['current_iv']
    days_to_earnings = 5
    expected_move = atm_iv * (days_to_earnings / 252) ** 0.5
    print(f"Expected move: +/- {expected_move:.1%}")

analyze_earnings_setup("NVDA")
```

### 2. Support/Resistance from Options

```python
def find_key_levels(ticker, expiration):
    """Find support/resistance from options data."""
    chain = get_options_chain(ticker, expiration)
    max_pain_data = get_max_pain(ticker, expiration)

    # Find high open interest strikes
    call_oi = sorted(chain['calls'], key=lambda x: x['openInterest'], reverse=True)
    put_oi = sorted(chain['puts'], key=lambda x: x['openInterest'], reverse=True)

    print(f"Max Pain: ${max_pain_data['price']}")
    print(f"\nKey Call Levels (Resistance):")
    for c in call_oi[:3]:
        print(f"  ${c['strike']}: {c['openInterest']:,} OI")

    print(f"\nKey Put Levels (Support):")
    for p in put_oi[:3]:
        print(f"  ${p['strike']}: {p['openInterest']:,} OI")

find_key_levels("AAPL", "2024-02-16")
```

### 3. Sentiment Divergence

```python
def check_sentiment_divergence(ticker):
    """Check if options sentiment diverges from price action."""
    import yfinance as yf

    # Get price trend
    stock = yf.Ticker(ticker)
    hist = stock.history(period="20d")
    price_change = (hist['Close'].iloc[-1] / hist['Close'].iloc[0]) - 1

    # Get options sentiment
    ratio = get_put_call_ratio(ticker)

    # Check for divergence
    if price_change > 0.05 and ratio['ratio'] > 1.0:
        print("DIVERGENCE: Price rising but put/call ratio bearish")
        print("Smart money may be hedging gains")
    elif price_change < -0.05 and ratio['ratio'] < 0.7:
        print("DIVERGENCE: Price falling but put/call ratio bullish")
        print("Possible accumulation - calls being bought into weakness")
    else:
        print("No significant divergence detected")

check_sentiment_divergence("TSLA")
```

### 4. Unusual Activity Scanner

```python
def scan_for_unusual_activity(tickers, threshold=3.0):
    """Scan multiple tickers for unusual options activity."""
    alerts = []

    for ticker in tickers:
        unusual = analyze_unusual_activity(ticker, threshold)
        if unusual:
            for alert in unusual:
                alert['ticker'] = ticker
                alerts.append(alert)

    # Sort by volume multiple
    alerts.sort(key=lambda x: x['volume_multiple'], reverse=True)

    print("UNUSUAL OPTIONS ACTIVITY SCANNER")
    print("=" * 50)
    for alert in alerts[:10]:  # Top 10
        print(f"{alert['ticker']}: {alert['type']} ${alert['strike']}")
        print(f"  Volume: {alert['volume']:,} ({alert['volume_multiple']:.1f}x avg)")
        print(f"  Signal: {alert['interpretation']}")
        print()

# Scan tech stocks
tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA"]
scan_for_unusual_activity(tickers)
```

---

## Integration with TradingAgents

### Enhanced Analysis with Options Data

Options tools are automatically available to analyst agents:

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

# Market analyst has access to options tools
ta = TradingAgentsGraph(config=config)
state, decision = ta.propagate("AAPL", "2024-05-10")

# The market analyst's report will include options analysis
print(state["market_report"])
# Includes: put/call ratio, unusual activity, IV analysis
```

### Custom Options-Focused Agent

```python
from tradingagents.custom_agents import register_agent, build_custom_agent

register_agent(
    name="Options Flow Analyst",
    role="Options Market Specialist",
    system_prompt="""You are an Options Flow Analyst specializing in
    derivatives market analysis for {ticker}.

    Analyze:
    1. Put/call ratio and sentiment interpretation
    2. Unusual options activity and potential signals
    3. Max pain levels and expiration dynamics
    4. Implied volatility and expected moves
    5. Key support/resistance from options OI

    Provide options-based trading signals and risk assessment.""",
    tools=[
        "get_options_chain",
        "get_put_call_ratio",
        "get_max_pain",
        "analyze_unusual_activity"
    ],
    category="analyst"
)

# Use the custom agent
agent = build_custom_agent("Options Flow Analyst", llm)
result = agent(state)
print(result["options_flow_analyst_report"])
```

---

## Data Reference

### Available Expirations

```python
from tradingagents.dataflows.options_data import OptionsDataProvider

provider = OptionsDataProvider()
expirations = provider.get_available_expirations("AAPL")
print(expirations)
# ['2024-02-16', '2024-02-23', '2024-03-01', '2024-03-15', ...]
```

### Options Data Fields

| Field | Type | Description |
|-------|------|-------------|
| `strike` | float | Strike price |
| `lastPrice` | float | Last traded price |
| `bid` | float | Current bid |
| `ask` | float | Current ask |
| `volume` | int | Today's volume |
| `openInterest` | int | Total open contracts |
| `impliedVolatility` | float | IV (annualized) |
| `inTheMoney` | bool | ITM status |
| `delta` | float | Delta Greek |
| `gamma` | float | Gamma Greek |
| `theta` | float | Theta Greek |
| `vega` | float | Vega Greek |

---

## Best Practices

### 1. Don't Trade on Single Signals

```python
# Combine multiple indicators
ratio = get_put_call_ratio(ticker)
unusual = analyze_unusual_activity(ticker)
iv_data = get_implied_volatility_surface(ticker)

# Look for confirmation across multiple signals
bullish_signals = 0
if ratio['ratio'] < 0.7:
    bullish_signals += 1
if any(u['type'] == 'call' and u['volume_multiple'] > 3 for u in unusual):
    bullish_signals += 1
if iv_data['iv_percentile'] < 30:  # Low IV = cheap options
    bullish_signals += 1

print(f"Bullish signals: {bullish_signals}/3")
```

### 2. Consider Liquidity

```python
def check_liquidity(chain, strike):
    """Verify option has sufficient liquidity."""
    option = next(o for o in chain['calls'] if o['strike'] == strike)

    spread = option['ask'] - option['bid']
    spread_pct = spread / option['ask']

    if spread_pct > 0.05:  # > 5% spread
        print(f"Warning: Wide spread ({spread_pct:.1%})")
        print("Consider more liquid strikes")
    if option['openInterest'] < 100:
        print("Warning: Low open interest")
        print("May have difficulty exiting position")
```

### 3. Account for Time Decay

```python
def time_decay_warning(theta, days_to_expiration):
    """Warn about theta decay for long options."""
    if days_to_expiration < 7:
        daily_decay_pct = abs(theta) / option_price
        print(f"Warning: {daily_decay_pct:.1%} daily time decay")
        print("Short-dated options decay rapidly")
```

---

## Troubleshooting

### No Options Data Available

```python
# Some stocks don't have options
# Check if options are available
try:
    chain = get_options_chain(ticker, expiration)
except ValueError as e:
    print(f"No options available for {ticker}")
```

### Stale Greeks

```python
# Greeks are calculated based on current IV and prices
# They update in real-time during market hours
# After hours, use with caution
```

### Missing Expirations

```python
# Not all expirations are available for all stocks
expirations = provider.get_available_expirations(ticker)
if desired_expiration not in expirations:
    closest = min(expirations, key=lambda x: abs(parse_date(x) - parse_date(desired)))
    print(f"Using closest available: {closest}")
```

---

## API Reference

### get_options_chain

```python
def get_options_chain(
    symbol: str,
    expiration_date: str
) -> dict
```

### get_put_call_ratio

```python
def get_put_call_ratio(symbol: str) -> dict
# Returns: {"ratio": float, "interpretation": str, "put_volume": int, "call_volume": int}
```

### get_max_pain

```python
def get_max_pain(
    symbol: str,
    expiration_date: str
) -> dict
# Returns: {"price": float, "current_price": float, "distance_percent": float}
```

### get_implied_volatility_surface

```python
def get_implied_volatility_surface(symbol: str) -> dict
# Returns: {"current_iv": float, "iv_percentile": int, "surface": list, ...}
```

### analyze_unusual_activity

```python
def analyze_unusual_activity(
    symbol: str,
    threshold: float = 2.0  # Volume multiple threshold
) -> list
# Returns: List of unusual activity alerts
```

---

*Options trading involves significant risk. This information is for educational purposes only. Always do your own research and consult with a qualified financial advisor.*

---

## Acknowledgements

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - Inspired by ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg)
- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - Original multi-agent trading framework
- **[Claude Code](https://claude.ai/code) & Opus 4.5** - AI-generated code and documentation
