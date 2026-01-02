# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> **Note:** This is an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework, extended with Options Analysis, Paper Trading, Backtesting, and Custom Agent Builder features.

## Project Overview

TradingAgents is a multi-agent LLM financial trading framework built with LangGraph. It simulates a trading firm structure with specialized agents (12 total) that collaboratively analyze market conditions and make trading decisions through structured debates.

## Quick Reference Commands

```bash
# Setup (first time only)
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
# OR: .venv\Scripts\activate   # Windows CMD
# OR: source .venv/bin/activate # Linux/Mac

pip install -r requirements.txt

# Run CLI interactive mode (recommended)
python -m cli.main

# Run programmatic analysis
python main.py

# Test data sources
python test.py
```

## Required Environment Variables

Create `.env` file in project root:
```bash
OPENAI_API_KEY=sk-your-openai-key-here
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key  # Free at alphavantage.co
```

## Architecture Overview

### Complete Agent Pipeline

```
START
  |
  v
[ANALYST TEAM] - Sequential data gathering
  |-- Market Analyst    -> market_report (technical indicators)
  |-- Social Analyst    -> sentiment_report (social media sentiment)
  |-- News Analyst      -> news_report (global/insider news)
  |-- Fundamentals      -> fundamentals_report (financial statements)
  |
  v
[RESEARCH TEAM] - Investment debate
  |-- Bull Researcher   -> argues FOR investment
  |-- Bear Researcher   -> argues AGAINST investment
  |-- (debate loop: max_debate_rounds iterations)
  |-- Research Manager  -> investment_plan (BUY/SELL/HOLD)
  |
  v
[TRADER] - Synthesizes all insights
  |-- trader_investment_plan (detailed action plan)
  |
  v
[RISK TEAM] - Risk assessment debate
  |-- Risky Analyst     -> aggressive perspective
  |-- Safe Analyst      -> conservative perspective
  |-- Neutral Analyst   -> balanced perspective
  |-- (debate loop: max_risk_discuss_rounds iterations)
  |-- Risk Judge        -> final_trade_decision
  |
  v
END -> Returns (final_state, decision)
```

### Core Files and Their Purposes

| File | Purpose |
|------|---------|
| `tradingagents/graph/trading_graph.py` | Main orchestrator - `TradingAgentsGraph` class |
| `tradingagents/graph/setup.py` | Builds LangGraph StateGraph with nodes/edges |
| `tradingagents/graph/conditional_logic.py` | Routing logic for debate loops |
| `tradingagents/agents/utils/agent_states.py` | State definitions (AgentState, InvestDebateState, RiskDebateState) |
| `tradingagents/dataflows/interface.py` | Vendor routing with automatic fallback |
| `tradingagents/default_config.py` | All configuration options |
| `cli/main.py` | Interactive CLI with Rich UI |

### Data Vendor System

**Vendor Priority (with automatic fallback):**

| Category | Default | Fallback Options |
|----------|---------|------------------|
| core_stock_apis | yfinance | alpha_vantage, local |
| technical_indicators | yfinance | alpha_vantage, local |
| fundamental_data | alpha_vantage | openai, local |
| news_data | alpha_vantage | openai, google, local |

**Available Tools:**
- `get_stock_data(symbol, start_date, end_date)` - OHLCV price data
- `get_indicators(symbol, indicator, curr_date)` - Technical indicators (16+)
- `get_fundamentals(ticker, curr_date)` - Company analysis
- `get_balance_sheet/cashflow/income_statement(ticker, freq, curr_date)`
- `get_news(ticker, start_date, end_date)` - Company news
- `get_global_news(curr_date, look_back_days)` - Macroeconomic news
- `get_insider_sentiment/transactions(ticker, curr_date)`

### Configuration Options

```python
DEFAULT_CONFIG = {
    "llm_provider": "openai",           # "openai", "anthropic", "google"
    "deep_think_llm": "o4-mini",        # Complex reasoning model
    "quick_think_llm": "gpt-4o-mini",   # Fast analysis model
    "backend_url": "https://api.openai.com/v1",
    "max_debate_rounds": 1,             # Bull/Bear iterations
    "max_risk_discuss_rounds": 1,       # Risk team iterations
    "data_vendors": {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage",
    },
    "tool_vendors": {}  # Override specific tools
}
```

## Common Development Tasks

### Adding a New Agent

1. Create agent file in appropriate `tradingagents/agents/` subdirectory
2. Implement agent function that takes LLM and optional memory
3. Return a function that accepts `AgentState` and returns updated state dict
4. Register in `tradingagents/agents/__init__.py`
5. Add node to graph in `tradingagents/graph/setup.py`

### Adding a New Data Vendor

1. Create `tradingagents/dataflows/my_vendor.py`
2. Implement functions matching signatures in `interface.py` VENDOR_METHODS
3. Register in VENDOR_METHODS dict in `interface.py`
4. Add to DEFAULT_CONFIG data_vendors options

### Adding a New Tool

1. Define tool function in appropriate `tradingagents/agents/utils/*_tools.py`
2. Use `@tool` decorator from langchain_core.tools
3. Add to relevant ToolNode in `trading_graph.py` create_tool_nodes()
4. Register vendor implementation in `dataflows/interface.py`

## Troubleshooting

### Common Issues

**UnicodeEncodeError on Windows:**
- Cause: News data contains special characters
- Fix: Ensure all `open()` calls use `encoding="utf-8"`

**Alpha Vantage Rate Limit:**
- Cause: Free tier limited to 25 calls/day
- Fix: Use yfinance as primary vendor, or get premium API key

**ChromaDB Errors:**
- Cause: Corrupted memory database
- Fix: Delete `tradingagents/memory/chroma_db/` directory

**LLM Connection Errors:**
- Check API key in `.env` file
- Verify `backend_url` matches your provider
- Check internet connection

### Debug Mode

Enable verbose output:
```python
ta = TradingAgentsGraph(config=config, debug=True)
```

Or check logs in `results/{TICKER}/{DATE}/message_tool.log`

## File Organization

```
TradingAgents-main/
├── cli/
│   └── main.py              # Interactive CLI (Rich/Typer)
├── tradingagents/
│   ├── agents/
│   │   ├── analysts/        # Market, news, social, fundamentals
│   │   ├── researchers/     # Bull/bear researchers
│   │   ├── managers/        # Research and risk managers
│   │   ├── risk_mgmt/       # Risky/safe/neutral debaters
│   │   ├── trader/          # Trading agent
│   │   └── utils/           # States, tools, memory
│   ├── dataflows/           # Data vendor implementations
│   │   ├── interface.py     # Vendor routing
│   │   ├── y_finance.py     # yfinance implementation
│   │   ├── alpha_vantage.py # Alpha Vantage implementation
│   │   ├── google.py        # Google News
│   │   ├── openai.py        # OpenAI-based data
│   │   └── local.py         # Local data sources
│   └── graph/               # LangGraph workflow
│       ├── trading_graph.py # Main orchestrator
│       ├── setup.py         # Graph construction
│       └── conditional_logic.py
├── docs/                    # Documentation
├── results/                 # Analysis output (auto-created)
├── main.py                  # Programmatic entry point
├── test.py                  # Data vendor testing
└── requirements.txt
```

## Key Patterns

### State Management

Each agent reads from and writes to `AgentState`:
```python
# Analysts write to *_report fields
state["market_report"] = "..."

# Researchers update debate state
state["investment_debate_state"]["history"] += "..."

# Final decision in
state["final_trade_decision"] = "BUY 100 shares..."
```

### Memory System

ChromaDB-backed situational memory:
```python
# Store learnings
memory.add_situations([("Market was volatile...", "Recommended HOLD")])

# Retrieve similar situations
past_situations = memory.get_memories("Current market shows...", n_matches=3)
```

### Vendor Routing

Automatic fallback pattern:
```python
# Primary vendor fails -> try next in fallback order
result = route_to_vendor("get_stock_data", symbol, start, end)
# Tries: yfinance -> alpha_vantage -> local
```

---

## Advanced Features

### Options Chain Data

Options analysis tools for derivatives-based insights.

**Location:** `tradingagents/dataflows/options_data.py`, `tradingagents/agents/utils/options_tools.py`

**Available Tools:**
- `get_options_chain(symbol, expiry_date)` - Full options chain (calls/puts)
- `get_implied_volatility(symbol, expiry_date)` - IV for options
- `get_options_greeks(symbol, expiry_date, option_type, strike)` - Delta, gamma, theta, vega
- `get_put_call_ratio(symbol)` - Market sentiment indicator
- `get_options_volume(symbol, expiry_date)` - Volume and open interest

**Quick Usage:**
```python
from tradingagents.agents.utils.options_tools import get_options_chain, get_put_call_ratio

# Get options chain
chain = get_options_chain("AAPL", "2024-02-16")

# Get put/call ratio for sentiment
ratio = get_put_call_ratio("AAPL")
```

**Configuration:**
```python
config["data_vendors"]["options_data"] = "yfinance"  # Default
```

---

### Paper Trading Simulation

Virtual portfolio system for testing strategies without real money.

**Location:** `tradingagents/paper_trading/`

**Components:**
| File | Purpose |
|------|---------|
| `portfolio.py` | VirtualPortfolio, Position, Order classes |
| `execution.py` | TradeExecutor with slippage simulation |
| `persistence.py` | JSON save/load, CSV export |
| `integration.py` | TradingAgentsGraph integration |

**Quick Usage:**
```python
from tradingagents.paper_trading import (
    VirtualPortfolio,
    TradeExecutor,
    PaperTradingIntegration,
)

# Create portfolio with $100k
portfolio = VirtualPortfolio(initial_cash=100000.0)

# Manual trading
portfolio.place_order("AAPL", "buy", 100, 150.00)
portfolio.place_order("AAPL", "sell", 50, 160.00)

# View status
print(portfolio.get_total_value({"AAPL": 155.00}))
print(portfolio.get_summary())

# Integration with TradingAgents
integration = PaperTradingIntegration(graph=ta_graph, portfolio=portfolio)
result = integration.analyze_and_trade("AAPL", "2024-01-15", auto_execute=True)

# Save/load portfolio
from tradingagents.paper_trading import PortfolioPersistence
persistence = PortfolioPersistence()
persistence.save(portfolio, "my_portfolio")
loaded = persistence.load("my_portfolio")
```

**Features:**
- Slippage simulation (configurable percentage)
- Transaction cost modeling
- Position tracking with P&L
- Trade history with reasoning
- JSON persistence and CSV export

---

### Backtesting Engine

Run historical simulations to validate trading strategies.

**Location:** `tradingagents/backtesting/`

**Components:**
| File | Purpose |
|------|---------|
| `engine.py` | BacktestEngine, BacktestResult, quick_backtest() |
| `portfolio.py` | BacktestPortfolio, Trade, PortfolioSnapshot |
| `metrics.py` | Performance calculations (Sharpe, Sortino, etc.) |
| `report.py` | BacktestReporter (JSON, CSV, HTML) |

**Quick Usage:**
```python
from tradingagents.backtesting import BacktestEngine, quick_backtest

# Quick backtest (convenience function)
result = quick_backtest(
    ticker="AAPL",
    start_date="2023-01-01",
    end_date="2023-12-31",
    initial_capital=100000.0,
    frequency="weekly",  # "daily", "weekly", "monthly"
)

# Full control
from tradingagents.graph.trading_graph import TradingAgentsGraph

graph = TradingAgentsGraph(config=config)
engine = BacktestEngine(
    graph=graph,
    initial_capital=100000.0,
    position_size_pct=0.1,  # 10% per trade
    transaction_cost_pct=0.001,  # 0.1% per trade
)

result = engine.run("NVDA", "2023-01-01", "2023-12-31", frequency="weekly")

# Multi-ticker backtest
results = engine.run_multi_ticker(
    tickers=["AAPL", "MSFT", "GOOGL"],
    start_date="2023-01-01",
    end_date="2023-12-31",
)

# Generate reports
reporter = result.get_reporter()
reporter.print_summary()           # Console output
reporter.to_json("backtest.json")  # JSON export
reporter.to_html("backtest.html")  # HTML report
reporter.to_csv("./reports/")      # CSV files
```

**Metrics Calculated:**
- `total_return_pct` - Total percentage return
- `cagr` - Compound Annual Growth Rate
- `sharpe_ratio` - Risk-adjusted returns
- `sortino_ratio` - Downside-only risk adjustment
- `calmar_ratio` - Return vs max drawdown
- `max_drawdown_pct` - Largest peak-to-trough decline
- `win_rate_pct` - Percentage of winning trades
- `profit_factor` - Gross profit / gross loss
- `num_trades`, `num_winning_trades`, `num_losing_trades`

---

### Custom Agent Builder

Create custom AI analysts without modifying core code.

**Location:** `tradingagents/custom_agents/`

**Components:**
| File | Purpose |
|------|---------|
| `registry.py` | AgentRegistry, AgentDefinition |
| `loader.py` | AgentLoader for YAML configs |
| `builder.py` | AgentBuilder factory |
| `integration.py` | CustomAgentIntegration |
| `templates/` | Example YAML configurations |

**Quick Usage - Programmatic:**
```python
from tradingagents.custom_agents import (
    register_agent,
    build_custom_agent,
    create_custom_analyst,
)

# Register an agent
register_agent(
    name="ESG Analyst",
    role="Environmental, Social, Governance Analyst",
    system_prompt="""You analyze companies for ESG compliance.
    Evaluate environmental impact, social responsibility, and governance.
    Provide an ESG score and risk assessment for {ticker}.""",
    tools=["get_news", "get_fundamentals"],
    category="analyst",
)

# Build the agent
agent = build_custom_agent("ESG Analyst", llm=my_llm)

# One-liner creation
agent = create_custom_analyst(
    name="Sector Analyst",
    role="Industry Specialist",
    system_prompt="Analyze sector trends for {ticker}...",
    tools=["get_stock_data", "get_news"],
    llm=my_llm,
)
```

**Quick Usage - YAML Configuration:**
```yaml
# my_analyst.yaml
name: "Technical Chart Analyst"
role: "Chart Pattern Specialist"
category: "analyst"
description: "Identifies chart patterns and key levels"

system_prompt: |
  You are a Technical Chart Analyst for {ticker}.
  Identify support/resistance levels, chart patterns,
  and provide entry/exit recommendations.

tools:
  - get_stock_data
  - get_indicators

output_field: technical_chart_report

config:
  temperature: 0.2
```

```python
from tradingagents.custom_agents import load_agents_from_file, build_custom_agent

# Load from YAML
load_agents_from_file("my_analyst.yaml")
agent = build_custom_agent("Technical Chart Analyst", llm=my_llm)
```

**Integration with Graph:**
```python
from tradingagents.custom_agents import CustomAgentIntegration

integration = CustomAgentIntegration()
integration.load_from_directory("./my_custom_agents/")
integration.inject_into_graph(ta_graph)

# Custom agents now run with the analysis
result, decision = ta_graph.propagate("AAPL", "2024-01-15")
```

**Included Templates:**
- `esg_analyst.yaml` - ESG analysis
- `sector_analyst.yaml` - Industry sector analysis
- `technical_analyst.yaml` - Advanced technical patterns
- `crypto_analyst.yaml` - Cryptocurrency exposure analysis

---

## Updated File Organization

```
TradingAgents-main/
├── cli/
│   └── main.py              # Interactive CLI (Rich/Typer)
├── tradingagents/
│   ├── agents/
│   │   ├── analysts/        # Market, news, social, fundamentals
│   │   ├── researchers/     # Bull/bear researchers
│   │   ├── managers/        # Research and risk managers
│   │   ├── risk_mgmt/       # Risky/safe/neutral debaters
│   │   ├── trader/          # Trading agent
│   │   └── utils/           # States, tools, memory
│   │       └── options_tools.py  # NEW: Options analysis tools
│   ├── dataflows/           # Data vendor implementations
│   │   ├── interface.py     # Vendor routing
│   │   ├── options_data.py  # NEW: Options chain data
│   │   └── ...              # Other vendors
│   ├── graph/               # LangGraph workflow
│   ├── backtesting/         # NEW: Backtesting engine
│   │   ├── engine.py        # BacktestEngine, BacktestResult
│   │   ├── portfolio.py     # BacktestPortfolio, Trade
│   │   ├── metrics.py       # Performance calculations
│   │   └── report.py        # Report generation
│   ├── paper_trading/       # NEW: Paper trading simulation
│   │   ├── portfolio.py     # VirtualPortfolio, Position, Order
│   │   ├── execution.py     # TradeExecutor
│   │   ├── persistence.py   # Save/load functionality
│   │   └── integration.py   # Graph integration
│   └── custom_agents/       # NEW: Custom agent builder
│       ├── registry.py      # Agent registration
│       ├── loader.py        # YAML loading
│       ├── builder.py       # Agent factory
│       ├── integration.py   # Graph integration
│       └── templates/       # Example YAML configs
├── docs/                    # Documentation
├── results/                 # Analysis output (auto-created)
├── main.py                  # Programmatic entry point
├── test.py                  # Data vendor testing
└── requirements.txt
```

---

## Acknowledgements

This project stands on the shoulders of giants:

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - Inspired by the YouTube video ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg) which brilliantly showcased multi-agent AI for financial analysis.

- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - The original multi-agent LLM trading framework by Yijia Xiao, Edward Sun, Di Luo, and Wei Wang.

- **[Claude Code](https://claude.ai/code) & Claude Opus 4.5** by [Anthropic](https://www.anthropic.com/) - All code enhancements (Paper Trading, Backtesting, Options Analysis, Custom Agent Builder) and documentation were AI-generated.
