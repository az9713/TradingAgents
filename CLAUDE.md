# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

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
