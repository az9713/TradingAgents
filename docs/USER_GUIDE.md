# TradingAgents User Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework, extended with Options Analysis, Paper Trading, Backtesting, and Custom Agent Builder features.

A complete guide for using TradingAgents to analyze stocks and get AI-powered investment recommendations. This guide assumes no prior programming experience.

---

## Table of Contents

1. [What is TradingAgents?](#1-what-is-tradingagents)
2. [Installation Guide](#2-installation-guide)
3. [Getting Your API Keys](#3-getting-your-api-keys)
4. [Running Your First Analysis](#4-running-your-first-analysis)
5. [Understanding the CLI Interface](#5-understanding-the-cli-interface)
6. [Reading the Analysis Reports](#6-reading-the-analysis-reports)
7. [Customizing Your Analysis](#7-customizing-your-analysis)
8. [Saving and Reviewing Results](#8-saving-and-reviewing-results)
9. [Paper Trading (Virtual Portfolio)](#9-paper-trading-virtual-portfolio)
10. [Backtesting Your Strategies](#10-backtesting-your-strategies)
11. [Options Analysis](#11-options-analysis)
12. [Creating Custom Analysts](#12-creating-custom-analysts)
13. [Frequently Asked Questions](#13-frequently-asked-questions)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. What is TradingAgents?

### Overview

TradingAgents is an AI-powered investment analysis tool that simulates how a professional trading firm makes decisions. Instead of giving you a simple "buy" or "sell," it provides:

- **Multiple perspectives** - Bull (optimistic) vs Bear (pessimistic) viewpoints
- **Comprehensive analysis** - Technical indicators, news, financials, and sentiment
- **Risk assessment** - Conservative, aggressive, and balanced risk views
- **Detailed reasoning** - Understand WHY a recommendation is made

### How It Works

Think of TradingAgents as a team of AI analysts working together:

```
Step 1: Data Gathering
├── Market Analyst    → Analyzes price charts, MACD, RSI, moving averages
├── News Analyst      → Reviews recent news and global events
├── Social Analyst    → Checks social media sentiment
└── Fundamentals Analyst → Examines financial statements

Step 2: Investment Debate
├── Bull Researcher   → Argues why you SHOULD invest
├── Bear Researcher   → Argues why you SHOULD NOT invest
└── Research Manager  → Makes initial recommendation

Step 3: Trading Plan
└── Trader           → Creates specific action plan

Step 4: Risk Assessment
├── Aggressive Analyst → "Go for it!" perspective
├── Conservative Analyst → "Be careful!" perspective
├── Neutral Analyst   → Balanced view
└── Portfolio Manager → FINAL DECISION
```

### What You'll Get

After analysis, you receive:
- A clear **BUY**, **SELL**, or **HOLD** recommendation
- Detailed reports from each analyst
- The debate between bulls and bears
- Risk assessment from multiple perspectives
- Actionable trading suggestions

---

## 2. Installation Guide

### What You Need

| Requirement | How to Check | Where to Get |
|-------------|--------------|--------------|
| Python 3.10 or higher | Open terminal, type `python --version` | python.org |
| Internet connection | You're reading this! | Your ISP |
| OpenAI API key | N/A | platform.openai.com |
| Alpha Vantage API key (free) | N/A | alphavantage.co |

### Step-by-Step Installation

#### Step 1: Install Python

**Windows:**
1. Go to https://www.python.org/downloads/
2. Click "Download Python 3.x.x"
3. Run the installer
4. **IMPORTANT**: Check the box "Add Python to PATH" ✓
5. Click "Install Now"
6. Open Command Prompt (search "cmd" in Start menu)
7. Type: `python --version`
8. You should see: `Python 3.x.x`

**Mac:**
1. Open Terminal (search "Terminal" in Spotlight)
2. Install Homebrew if you don't have it:
   ```
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
3. Install Python:
   ```
   brew install python@3.11
   ```
4. Verify: `python3 --version`

#### Step 2: Download TradingAgents

**Option A: Download ZIP (Easiest)**
1. Go to the repository page
2. Click green "Code" button
3. Click "Download ZIP"
4. Extract to a folder you'll remember (e.g., `C:\TradingAgents` or `~/TradingAgents`)

**Option B: Using Git**
```bash
cd ~/projects  # Or wherever you want it
git clone <repository-url>
```

#### Step 3: Open Terminal in Project Folder

**Windows:**
1. Open File Explorer
2. Navigate to the TradingAgents folder
3. Click in the address bar
4. Type `cmd` and press Enter
5. A Command Prompt window opens in that folder

**Mac/Linux:**
```bash
cd ~/TradingAgents  # Or wherever you extracted it
```

#### Step 4: Create Virtual Environment

Copy and paste these commands:

**Windows Command Prompt:**
```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Windows Git Bash:**
```bash
python -m venv .venv
source .venv/Scripts/activate
```

**Mac/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` at the start of your command line. This means you're in the virtual environment.

#### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

This will take 2-5 minutes. You'll see lots of text scrolling by - that's normal!

#### Step 6: Create Configuration File

Create a file named `.env` (note the dot at the beginning) in the TradingAgents folder:

**Windows:**
1. Open Notepad
2. Type:
   ```
   OPENAI_API_KEY=your-key-here
   ALPHA_VANTAGE_API_KEY=your-key-here
   ```
3. File > Save As
4. Change "Save as type" to "All Files"
5. Name it `.env` (with the dot)
6. Save in the TradingAgents folder

**Mac/Linux:**
```bash
echo "OPENAI_API_KEY=your-key-here" > .env
echo "ALPHA_VANTAGE_API_KEY=your-key-here" >> .env
```

---

## 3. Getting Your API Keys

### OpenAI API Key

**What it is:** A key that allows TradingAgents to use OpenAI's AI models.

**Cost:** Pay-per-use. A typical analysis costs $0.05 - $0.50 depending on depth.

**How to get it:**

1. Go to https://platform.openai.com/
2. Click "Sign up" (or "Log in" if you have an account)
3. Complete registration
4. Go to https://platform.openai.com/api-keys
5. Click "+ Create new secret key"
6. Give it a name like "TradingAgents"
7. Copy the key (starts with `sk-`)
8. **SAVE IT SOMEWHERE SAFE** - you can't see it again!

**Add billing:**
1. Go to https://platform.openai.com/account/billing
2. Add a payment method
3. Set a usage limit (e.g., $10/month to start)

### Alpha Vantage API Key

**What it is:** A key for getting stock market data.

**Cost:** FREE for basic usage (25 requests/day)

**How to get it:**

1. Go to https://www.alphavantage.co/support/#api-key
2. Fill in your email
3. Select "Student/Academic" or "Personal Use"
4. Click "Get Free API Key"
5. Copy the key shown
6. Add it to your `.env` file

### Update Your .env File

Your `.env` file should look like this:

```
OPENAI_API_KEY=sk-proj-abc123...your-full-key...xyz
ALPHA_VANTAGE_API_KEY=ABC123XYZ
```

---

## 4. Running Your First Analysis

### Starting the Application

1. Open terminal in the TradingAgents folder
2. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate` or `source .venv/Scripts/activate`
   - Mac/Linux: `source .venv/bin/activate`
3. Run the application:
   ```bash
   python -m cli.main
   ```

### Your First Analysis: Step by Step

**What you'll see:**

```
╭─────────────────── Welcome to TradingAgents ───────────────────╮
│  TradingAgents: Multi-Agents LLM Financial Trading Framework  │
│                                                                │
│  Workflow Steps:                                               │
│  I. Analyst Team → II. Research Team → III. Trader →           │
│  IV. Risk Management → V. Portfolio Management                 │
╰────────────────────────────────────────────────────────────────╯
```

**Step 1: Enter Ticker Symbol**
```
Step 1: Ticker Symbol
Enter the ticker symbol to analyze
Default: SPY
[SPY]: AAPL
```

Type the stock ticker you want to analyze (e.g., `AAPL` for Apple, `MSFT` for Microsoft).

**Step 2: Enter Analysis Date**
```
Step 2: Analysis Date
Enter the analysis date (YYYY-MM-DD)
Default: 2025-01-01
[2025-01-01]: 2024-12-15
```

Enter the date in YYYY-MM-DD format (e.g., `2024-12-15`).

**Step 3: Select Analysts**
```
Step 3: Analysts Team
Select your LLM analyst agents for the analysis

[ ] Market - Technical analysis (MACD, RSI, etc.)
[ ] Social - Social media sentiment
[ ] News - News and global events
[ ] Fundamentals - Financial statements

Use arrow keys to move, space to select, enter when done
```

Use arrow keys and spacebar to select analysts. Press Enter when done.
- **Tip for first time:** Select all four for comprehensive analysis

**Step 4: Select Research Depth**
```
Step 4: Research Depth
Select your research depth level

> Shallow - Quick research, few debate rounds
  Medium - Balanced research and debate
  Deep - Thorough research, many debate rounds
```

- **Shallow**: Faster, 1 debate round (~2-3 minutes)
- **Medium**: Balanced, 2 debate rounds (~4-5 minutes)
- **Deep**: Thorough, 3+ debate rounds (~8-10 minutes)

**Step 5: Select LLM Provider**
```
Step 5: LLM Provider
Select your LLM Provider

> OpenAI - GPT models
  Anthropic - Claude models
  Google - Gemini models
```

Select based on which API key you have. OpenAI is most common.

**Step 6: Select Models**
```
Step 6: Thinking Agents
Select your thinking agents for analysis

Quick-Thinking LLM: GPT-4o-mini
Deep-Thinking LLM: GPT-4o
```

- **Quick-Thinking**: Used for data gathering (cheaper, faster)
- **Deep-Thinking**: Used for complex decisions (more capable, costlier)

**Recommended for beginners:**
- Quick-Thinking: `GPT-4o-mini`
- Deep-Thinking: `GPT-4o-mini` (cheaper) or `GPT-4o` (better quality)

### Watching the Analysis

After selecting options, you'll see a live dashboard:

```
╭──────────── Progress ────────────╮╭────────── Messages ──────────╮
│  Team        Agent      Status   ││ 10:15:32 [Tool] get_stock... │
│  ─────────────────────────────── ││ 10:15:33 [Tool] get_indic... │
│  Analyst     Market    completed ││ 10:15:34 [Analysis] MACD ... │
│  Team        Social   in_progress││                               │
│              News       pending  ││                               │
╰──────────────────────────────────╯╰───────────────────────────────╯
```

Wait for all agents to complete. This typically takes 2-10 minutes depending on depth.

### Reading the Final Decision

When complete, you'll see something like:

```
╭───────────────────── FINAL TRADE DECISION ─────────────────────╮
│                                                                 │
│  RECOMMENDATION: BUY                                            │
│                                                                 │
│  Action: Accumulate AAPL shares with a target allocation of    │
│  5-7% of portfolio. Consider dollar-cost averaging over the    │
│  next 2 weeks.                                                  │
│                                                                 │
│  Entry Point: Current price ($178.50) or on pullback to $175   │
│  Stop Loss: $165 (-7.6%)                                        │
│  Take Profit: $195 (+9.2%)                                      │
│                                                                 │
│  Confidence: HIGH                                               │
│  Risk Level: MODERATE                                           │
│                                                                 │
╰─────────────────────────────────────────────────────────────────╯
```

---

## 5. Understanding the CLI Interface

### The Dashboard

During analysis, the screen shows three main sections:

```
╭───────── Progress Panel ──────────╮╭─────── Messages Panel ───────╮
│ Shows which agent is working      ││ Shows real-time activity     │
│                                   ││ - Tool calls                 │
│ Analyst Team                      ││ - LLM responses              │
│   ├── Market Analyst ✓            ││ - Errors (if any)            │
│   ├── Social Analyst ◌            ││                              │
│   ├── News Analyst ⋯              ││                              │
│   └── Fundamentals ⋯              ││                              │
│                                   ││                              │
│ Research Team                     ││                              │
│   ├── Bull Researcher ⋯           ││                              │
│   ├── Bear Researcher ⋯           ││                              │
│   └── Research Manager ⋯          ││                              │
╰───────────────────────────────────╯╰───────────────────────────────╯
╭──────────────────────── Current Report ─────────────────────────╮
│ Shows the report being generated by the current agent           │
│                                                                 │
│ ## Market Analysis                                               │
│ The 10-day EMA shows bullish momentum...                        │
╰─────────────────────────────────────────────────────────────────╯
```

### Status Icons

| Icon | Meaning |
|------|---------|
| ✓ | Completed |
| ◌ | In Progress |
| ⋯ | Pending |
| ✗ | Failed |

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Ctrl+C | Cancel analysis (use if stuck) |
| Scroll | Scroll through report (if supported) |

---

## 6. Reading the Analysis Reports

### Report Structure

After analysis, you get multiple reports. Here's what each contains:

### 1. Market Report (Technical Analysis)

**What it shows:**
- Moving averages (10 EMA, 50 SMA, 200 SMA)
- MACD (momentum indicator)
- RSI (overbought/oversold indicator)
- Bollinger Bands (volatility)
- Recent price action

**Example:**
```markdown
## Market Analysis for AAPL

### Moving Averages
- 10-day EMA: $178.50 (price above = bullish)
- 50-day SMA: $172.30 (price above = bullish)
- 200-day SMA: $165.80 (price above = long-term bullish)

### MACD
- MACD Line: 2.34
- Signal Line: 1.89
- Histogram: 0.45 (positive = bullish momentum)

### RSI (14-day)
- Current: 58.2
- Interpretation: Neutral (not overbought or oversold)

### Conclusion
Technical indicators suggest bullish momentum with room to run
before becoming overbought.
```

**How to interpret:**
- Price above moving averages = Bullish
- MACD histogram positive = Momentum is up
- RSI 30-70 = Neutral, <30 = Oversold (buy signal), >70 = Overbought (sell signal)

### 2. News Report

**What it shows:**
- Recent company news
- Global market events
- Insider trading activity
- Sentiment analysis

**Example:**
```markdown
## News Analysis for AAPL

### Recent Headlines
1. "Apple Reports Record iPhone Sales" (Positive)
2. "New MacBook Pro Receives Rave Reviews" (Positive)
3. "Supply Chain Concerns in China" (Negative)

### Sentiment Score: 0.65 (Moderately Positive)

### Key Events
- Earnings report due in 2 weeks
- Product launch event announced

### Insider Activity
- CEO sold $10M shares (routine, part of 10b5-1 plan)
- CFO bought $500K shares (positive signal)
```

### 3. Fundamentals Report

**What it shows:**
- Revenue and earnings
- Profit margins
- Balance sheet health
- Valuation metrics

**Example:**
```markdown
## Fundamental Analysis for AAPL

### Income Statement (TTM)
- Revenue: $383.3B (+2.1% YoY)
- Net Income: $97.0B (+5.3% YoY)
- Profit Margin: 25.3%

### Balance Sheet
- Cash: $61.6B
- Debt: $111.1B
- Net Cash Position: Negative but manageable

### Valuation
- P/E Ratio: 28.5x (vs. sector average 24x)
- Forward P/E: 25.2x
- PEG Ratio: 1.8

### Assessment
Premium valuation justified by strong brand and ecosystem.
Balance sheet healthy with strong cash generation.
```

### 4. Investment Debate

**What it shows:**
- Bull case (reasons to buy)
- Bear case (reasons to sell)
- Resolution

**Example:**
```markdown
## Investment Debate

### Bull Researcher
"AAPL represents a compelling buy opportunity:
1. Strong iPhone 15 cycle driving revenue
2. Services revenue growing 15% annually
3. Dominant market position in premium smartphones
4. $100B annual share buyback program
5. Technical breakout above resistance"

### Bear Researcher
"Caution is warranted:
1. Valuation premium to peers
2. China revenue declining 8% YoY
3. Smartphone market saturation
4. Regulatory pressure in EU
5. Heavy dependence on iPhone (52% of revenue)"

### Research Manager Decision
"After weighing both perspectives, I recommend a MODERATE BUY.
The bull case is stronger due to ecosystem stickiness and
growing services. However, position sizing should be conservative
given valuation concerns."
```

### 5. Final Trade Decision

**What it shows:**
- Clear recommendation (BUY/SELL/HOLD)
- Entry/exit points
- Position sizing
- Risk assessment

**Example:**
```markdown
## Final Trade Decision

RECOMMENDATION: BUY

### Trade Details
- Entry Point: $178.50 (current) or $175 (on pullback)
- Position Size: 5% of portfolio
- Stop Loss: $165 (-7.6%)
- Take Profit Target 1: $190 (+6.4%)
- Take Profit Target 2: $200 (+12%)

### Risk Assessment
- Overall Risk: MODERATE
- Volatility Expected: Normal
- Confidence Level: HIGH (78%)

### Rationale
Strong fundamentals and bullish technicals outweigh
valuation concerns. Services growth provides recurring
revenue stability. Entry at current level offers
acceptable risk/reward.
```

---

## 7. Customizing Your Analysis

### Choosing Analysts

Not all analyses need all analysts. Here's when to use each:

| Analyst | Best For | Skip When |
|---------|----------|-----------|
| Market | Swing trading, technical traders | Long-term investors |
| Social | Meme stocks, retail-heavy names | Blue chip stocks |
| News | Event-driven trades | Stable, boring stocks |
| Fundamentals | Value investing, long-term holds | Day trading |

### Setting Research Depth

| Depth | Debate Rounds | Best For |
|-------|---------------|----------|
| Shallow (1) | Quick scan, many stocks | Initial screening |
| Medium (2) | Balanced analysis | Regular use |
| Deep (3+) | Major decisions | Large investments |

### Choosing Models

**Budget-Conscious:**
- Quick-Thinking: `gpt-4o-mini`
- Deep-Thinking: `gpt-4o-mini`
- Cost: ~$0.02 per analysis

**Balanced:**
- Quick-Thinking: `gpt-4o-mini`
- Deep-Thinking: `gpt-4o`
- Cost: ~$0.10 per analysis

**Best Quality:**
- Quick-Thinking: `gpt-4o`
- Deep-Thinking: `gpt-4o` or `o1`
- Cost: ~$0.30-1.00 per analysis

---

## 8. Saving and Reviewing Results

### Where Results Are Saved

After each analysis, results are saved to:

```
results/
└── AAPL/                     # Ticker folder
    └── 2024-12-15/           # Date folder
        ├── message_tool.log  # Full activity log
        └── reports/
            ├── market_report.md
            ├── sentiment_report.md
            ├── news_report.md
            ├── fundamentals_report.md
            ├── investment_plan.md
            ├── trader_investment_plan.md
            └── final_trade_decision.md
```

### Viewing Past Results

**Using File Explorer/Finder:**
1. Navigate to `TradingAgents/results/`
2. Open the ticker folder (e.g., `AAPL`)
3. Open the date folder
4. Double-click any `.md` file to open

**Opening .md files:**
- Windows: Notepad, VS Code, or any text editor
- Mac: TextEdit, VS Code
- Best: Use a Markdown viewer for formatted display

### Keeping a Trading Journal

Create a simple spreadsheet to track your analyses:

| Date | Ticker | Decision | Entry | Current | Result |
|------|--------|----------|-------|---------|--------|
| 2024-12-15 | AAPL | BUY | $178.50 | $185.20 | +3.7% |
| 2024-12-16 | MSFT | HOLD | - | - | - |
| 2024-12-17 | NVDA | SELL | $450.00 | $420.00 | +6.7% |

---

## 9. Paper Trading (Virtual Portfolio)

Paper trading lets you test your investment strategies with virtual money before risking real capital. This is perfect for learning and validation.

### What is Paper Trading?

Paper trading simulates real trading without real money:
- Start with virtual capital (e.g., $100,000)
- Execute buy/sell orders based on AI recommendations
- Track your portfolio performance over time
- Learn from mistakes without financial loss

### Getting Started with Paper Trading

**Step 1: Create a Virtual Portfolio**

Using Python (in a script or Jupyter notebook):

```python
from tradingagents.paper_trading import VirtualPortfolio

# Create portfolio with $100,000 starting capital
portfolio = VirtualPortfolio(initial_cash=100000.0)

print(f"Starting capital: ${portfolio.cash:,.2f}")
```

**Step 2: Make Your First Trade**

```python
# Buy 50 shares of Apple at $175
order = portfolio.place_order(
    ticker="AAPL",
    order_type="buy",
    quantity=50,
    price=175.00
)

print(f"Order placed: {order}")
print(f"Cash remaining: ${portfolio.cash:,.2f}")
```

**Step 3: Check Your Portfolio**

```python
# Get current prices (you can use real prices from yfinance)
current_prices = {"AAPL": 180.00}

# View portfolio summary
summary = portfolio.get_summary()
print(f"Total Value: ${portfolio.get_total_value(current_prices):,.2f}")
print(f"Positions: {summary['num_positions']}")
print(f"Unrealized P&L: ${summary.get('unrealized_pnl', 0):,.2f}")
```

### Automated Paper Trading with AI

Let TradingAgents make decisions and automatically execute paper trades:

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.paper_trading import (
    VirtualPortfolio,
    PaperTradingIntegration,
)

# Create TradingAgents graph
graph = TradingAgentsGraph(
    selected_analysts=["market", "fundamentals", "news"],
    debug=True
)

# Create portfolio
portfolio = VirtualPortfolio(initial_cash=100000.0)

# Create integration
integration = PaperTradingIntegration(graph=graph, portfolio=portfolio)

# Analyze and trade automatically!
result = integration.analyze_and_trade(
    ticker="AAPL",
    curr_date="2024-01-15",
    auto_execute=True  # Automatically execute AI recommendations
)

# View what happened
print(f"Decision: {result['decision']}")
print(f"Trade executed: {result['trade_executed']}")
print(f"Portfolio value: ${portfolio.get_total_value({'AAPL': 175.00}):,.2f}")
```

### Saving Your Portfolio

Don't lose your progress! Save your portfolio to disk:

```python
from tradingagents.paper_trading import PortfolioPersistence

persistence = PortfolioPersistence()

# Save portfolio
persistence.save(portfolio, "my_learning_portfolio")
print("Portfolio saved!")

# Later, load it back
loaded_portfolio = persistence.load("my_learning_portfolio")
print(f"Loaded portfolio with ${loaded_portfolio.cash:,.2f} cash")
```

### Exporting Trade History

Export your trades for analysis in Excel:

```python
# Export to CSV
persistence.export_transactions_csv(portfolio, "my_trades.csv")
print("Trade history exported to my_trades.csv")
```

### Paper Trading Tips

| Tip | Why It Matters |
|-----|----------------|
| Start small | Learn the system before big virtual positions |
| Track daily | Review your paper portfolio regularly |
| Be realistic | Treat it like real money for best learning |
| Export regularly | Keep records for analysis |
| Test different strategies | That's what paper trading is for! |

---

## 10. Backtesting Your Strategies

Backtesting runs your strategy against historical data to see how it would have performed.

### What is Backtesting?

- Test TradingAgents' recommendations on **past** market data
- See if the AI would have made you money historically
- Calculate performance metrics (Sharpe ratio, drawdown, etc.)
- Validate strategies before using real capital

### Quick Backtest (One-Liner)

The fastest way to run a backtest:

```python
from tradingagents.backtesting import quick_backtest

# Run a year-long weekly backtest on Apple
result = quick_backtest(
    ticker="AAPL",
    start_date="2023-01-01",
    end_date="2023-12-31",
    initial_capital=100000.0,
    frequency="weekly"  # Trade once per week
)

# See the results
print(f"Total Return: {result.metrics['total_return_pct']:.2f}%")
print(f"Sharpe Ratio: {result.metrics['sharpe_ratio']:.2f}")
print(f"Max Drawdown: {result.metrics['max_drawdown_pct']:.2f}%")
print(f"Win Rate: {result.metrics['win_rate_pct']:.1f}%")
```

### Full Backtest with Custom Settings

For more control:

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.backtesting import BacktestEngine

# Create TradingAgents graph
config = {
    "llm_provider": "openai",
    "quick_think_llm": "gpt-4o-mini",
    "deep_think_llm": "gpt-4o-mini",  # Use cheaper model for backtests
    "max_debate_rounds": 1,
}
graph = TradingAgentsGraph(config=config)

# Create backtest engine
engine = BacktestEngine(
    graph=graph,
    initial_capital=100000.0,
    position_size_pct=0.1,      # Risk 10% per trade
    transaction_cost_pct=0.001,  # 0.1% commission
)

# Run backtest
result = engine.run(
    ticker="NVDA",
    start_date="2023-01-01",
    end_date="2023-12-31",
    frequency="weekly"
)

# Print detailed summary
result.get_reporter().print_summary()
```

### Understanding Backtest Results

When a backtest completes, you'll see:

```
============================================================
BACKTEST RESULTS: NVDA
============================================================
Period: 2023-01-01 to 2023-12-31
Initial Capital: $100,000.00
Final Value: $143,250.00
------------------------------------------------------------
PERFORMANCE METRICS
------------------------------------------------------------
Total Return: 43.25%
CAGR: 43.25%
Volatility: 28.50%
Sharpe Ratio: 1.52
Sortino Ratio: 2.15
Max Drawdown: 15.30%
------------------------------------------------------------
TRADING STATISTICS
------------------------------------------------------------
Total Trades: 24
Win Rate: 58.3%
Profit Factor: 1.85
Winning Trades: 14
Losing Trades: 10
============================================================
```

**Metric Explanations:**

| Metric | What It Means | Good Value |
|--------|---------------|------------|
| Total Return | Profit/loss percentage | Positive is good |
| CAGR | Annualized return | > 10% is solid |
| Sharpe Ratio | Risk-adjusted return | > 1.0 is good, > 2.0 is excellent |
| Sortino Ratio | Sharpe but only counts downside risk | > 2.0 is excellent |
| Max Drawdown | Largest peak-to-trough decline | < 20% is acceptable |
| Win Rate | Percentage of profitable trades | > 50% is good |
| Profit Factor | Gross profit ÷ gross loss | > 1.5 is good |

### Generating Backtest Reports

Export your backtest results for sharing or further analysis:

```python
reporter = result.get_reporter()

# Console summary
reporter.print_summary()

# JSON export (for programmatic use)
reporter.to_json("backtest_results.json")

# HTML report (pretty, shareable)
reporter.to_html("backtest_report.html")

# CSV files (for Excel analysis)
files = reporter.to_csv("./backtest_reports/")
print(f"Generated files: {files}")
```

### Multi-Stock Backtesting

Compare performance across multiple stocks:

```python
# Backtest multiple stocks
results = engine.run_multi_ticker(
    tickers=["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"],
    start_date="2023-01-01",
    end_date="2023-12-31",
    frequency="weekly"
)

# Compare results
for ticker, result in results.items():
    metrics = result.metrics
    print(f"{ticker}: Return={metrics['total_return_pct']:.1f}%, "
          f"Sharpe={metrics['sharpe_ratio']:.2f}")
```

### Backtest Tips

1. **Use cheaper models for backtests** - Set `quick_think_llm` and `deep_think_llm` to `gpt-4o-mini` to reduce costs
2. **Start with weekly frequency** - Daily backtests take much longer
3. **Compare to benchmarks** - How does the strategy compare to just holding SPY?
4. **Watch for overfitting** - Past performance doesn't guarantee future results
5. **Test multiple stocks** - A strategy that works on one stock may not work on others

---

## 11. Options Analysis

TradingAgents can analyze options data to enhance trading decisions.

### What Are Options?

Options are contracts giving the right to buy (call) or sell (put) a stock at a specific price. Options data provides:
- **Implied Volatility (IV)** - Expected future volatility
- **Put/Call Ratio** - Market sentiment indicator
- **Greeks** - Sensitivity measures (delta, gamma, theta, vega)
- **Volume & Open Interest** - Activity levels

### Using Options Analysis

```python
from tradingagents.agents.utils.options_tools import (
    get_options_chain,
    get_implied_volatility,
    get_put_call_ratio,
    get_options_greeks,
    get_options_volume,
)

# Get put/call ratio (sentiment indicator)
ratio = get_put_call_ratio("AAPL")
print(f"Put/Call Ratio: {ratio}")
# > 1.0 = bearish sentiment, < 1.0 = bullish sentiment

# Get options chain for a specific expiry
chain = get_options_chain("AAPL", "2024-02-16")
print(f"Options Chain:\n{chain}")

# Get implied volatility
iv = get_implied_volatility("AAPL", "2024-02-16")
print(f"Implied Volatility: {iv}")

# Get Greeks for a specific option
greeks = get_options_greeks("AAPL", "2024-02-16", "call", 175.0)
print(f"Option Greeks:\n{greeks}")

# Get volume and open interest
volume = get_options_volume("AAPL", "2024-02-16")
print(f"Options Volume:\n{volume}")
```

### Understanding Options Data

| Indicator | What It Tells You |
|-----------|-------------------|
| **Put/Call Ratio** | > 1.0 = bearish (more puts), < 0.7 = bullish (more calls) |
| **Implied Volatility** | High IV = expected big move, Low IV = expected stability |
| **Delta** | How much option moves per $1 stock move |
| **Open Interest** | Number of outstanding contracts (liquidity) |
| **Volume** | Trading activity today |

### When to Use Options Data

- **Before earnings**: Check IV for expected move magnitude
- **For sentiment**: Put/call ratio shows market positioning
- **For confirmation**: High call volume can confirm bullish signals
- **For timing**: IV crush after events affects options prices

---

## 12. Creating Custom Analysts

Create your own specialized AI analysts without coding expertise using YAML configuration.

### Why Create Custom Analysts?

The default analysts cover common scenarios, but you might want:
- **Industry-specific analysis** (e.g., pharma, real estate)
- **ESG/sustainability focus**
- **Regional expertise** (e.g., China market specialist)
- **Alternative data focus** (e.g., crypto correlation analyst)

### Creating a Custom Analyst (YAML Method)

**Step 1: Create a YAML File**

Create a file called `my_analyst.yaml`:

```yaml
name: "ESG Analyst"
role: "Environmental, Social, Governance Specialist"
category: "analyst"
description: "Analyzes companies for ESG compliance and sustainability"

system_prompt: |
  You are an ESG (Environmental, Social, Governance) Analyst.

  For {ticker}, analyze:

  ENVIRONMENTAL:
  - Carbon footprint and emissions
  - Climate risk exposure
  - Environmental regulations compliance

  SOCIAL:
  - Employee relations and diversity
  - Community impact
  - Supply chain ethics

  GOVERNANCE:
  - Board independence
  - Executive compensation
  - Shareholder rights

  Provide:
  1. ESG Score (1-100) for each category
  2. Key ESG risks identified
  3. ESG-based investment recommendation

tools:
  - get_news
  - get_fundamentals

output_field: esg_report
```

**Step 2: Load and Use Your Analyst**

```python
from tradingagents.custom_agents import (
    load_agents_from_file,
    build_custom_agent,
    CustomAgentIntegration,
)
from langchain_openai import ChatOpenAI

# Load the custom analyst
load_agents_from_file("my_analyst.yaml")

# Build it with an LLM
llm = ChatOpenAI(model="gpt-4o-mini")
agent = build_custom_agent("ESG Analyst", llm=llm)

# Use it manually
result = agent({"company_of_interest": "AAPL", "trade_date": "2024-01-15"})
print(result["custom_reports"]["esg_report"])
```

### Pre-Built Custom Analyst Templates

TradingAgents includes several templates in `tradingagents/custom_agents/templates/`:

| Template | Focus Area |
|----------|------------|
| `esg_analyst.yaml` | ESG and sustainability analysis |
| `sector_analyst.yaml` | Industry sector and competition |
| `technical_analyst.yaml` | Advanced chart patterns |
| `crypto_analyst.yaml` | Cryptocurrency exposure |

Use them as starting points:

```python
from pathlib import Path

# Load all templates
from tradingagents.custom_agents import load_agents_from_directory

templates_dir = Path("tradingagents/custom_agents/templates")
load_agents_from_directory(templates_dir)

# Now all template agents are available
```

### Integrating Custom Analysts with TradingAgents

Add your custom analysts to the main analysis pipeline:

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.custom_agents import CustomAgentIntegration

# Create TradingAgents graph
graph = TradingAgentsGraph(
    selected_analysts=["market", "fundamentals", "news"],
)

# Create integration and load custom agents
integration = CustomAgentIntegration()
integration.load_from_file("my_analyst.yaml")
integration.inject_into_graph(graph)

# Run analysis - now includes your custom analyst!
state, decision = graph.propagate("AAPL", "2024-01-15")

# Access custom agent reports
custom_reports = integration.get_custom_reports(state)
print(custom_reports.get("ESG Analyst"))
```

### Quick Custom Agent (One-Liner)

For simple cases, create an agent without YAML:

```python
from tradingagents.custom_agents import create_custom_analyst
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

agent = create_custom_analyst(
    name="China Market Analyst",
    role="China Market Specialist",
    system_prompt="""You analyze the China market exposure for {ticker}.
    Evaluate revenue from China, regulatory risks, and geopolitical factors.
    Provide a China risk score and recommendations.""",
    tools=["get_news", "get_fundamentals"],
    llm=llm,
)
```

### Custom Analyst Best Practices

| Practice | Why |
|----------|-----|
| Keep prompts focused | One specific area per analyst |
| Use clear output format | Makes parsing easier |
| Test with known stocks | Validate before relying on it |
| Include relevant tools | Don't give tools it won't use |
| Version your YAML files | Track changes over time |

---

## 13. Frequently Asked Questions

### General Questions

**Q: Is this financial advice?**
A: No. TradingAgents is an analytical tool. All investment decisions are your own. Always do your own research and consider consulting a financial advisor.

**Q: How accurate are the recommendations?**
A: The system provides analysis based on available data. Like any analysis, it can be wrong. Use it as one input among many.

**Q: Can I use this for day trading?**
A: The system is designed for swing trading to long-term analysis. Day trading requires real-time data which this doesn't provide.

**Q: What stocks can I analyze?**
A: Any US stock with a ticker symbol. International stocks may have limited data.

### Technical Questions

**Q: How much does it cost per analysis?**
A: Depends on settings:
- Minimum (shallow, mini models): ~$0.02
- Average (medium, mixed models): ~$0.10
- Maximum (deep, premium models): ~$0.50-1.00

**Q: Can I use it offline?**
A: No. It requires internet for API calls to OpenAI and data providers.

**Q: How long does an analysis take?**
A: Shallow: 2-3 minutes, Medium: 4-5 minutes, Deep: 8-10 minutes

**Q: Can I analyze multiple stocks at once?**
A: Currently, one at a time through the CLI. Developers can write scripts for batch analysis.

### Troubleshooting Questions

**Q: Why is my analysis taking so long?**
A: Could be:
- Slow internet connection
- OpenAI API is busy
- Too many analysts selected with deep research

**Q: Why am I getting rate limit errors?**
A: Alpha Vantage free tier allows 25 calls/day. Either:
- Wait until tomorrow
- Get a premium key
- Switch to yfinance for that data type

**Q: The analysis stopped with an error. What do I do?**
A: Check the error message. Common fixes:
- "API key invalid": Check your `.env` file
- "Rate limit": Wait and try again
- "Unicode error": Contact support (known Windows issue)

---

## 14. Troubleshooting

### Problem: "python: command not found"

**Solution:**
1. Reinstall Python, making sure to check "Add to PATH"
2. Or use `python3` instead of `python`

### Problem: "ModuleNotFoundError: No module named 'xyz'"

**Solution:**
```bash
# Make sure virtual environment is activated
source .venv/Scripts/activate  # Windows Git Bash
# or
.venv\Scripts\activate  # Windows CMD

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: "OPENAI_API_KEY not found"

**Solution:**
1. Check `.env` file exists in project root
2. Make sure there are no spaces around the `=`
3. Restart the terminal after editing `.env`

### Problem: Analysis stuck on an agent

**Solution:**
1. Wait a minute - API calls can be slow
2. If still stuck after 2 minutes, press Ctrl+C
3. Try again with "Shallow" research depth
4. Try a different model (gpt-4o-mini)

### Problem: "UnicodeEncodeError" (Windows)

**This is a known issue.** Solution:
1. The code has been patched
2. If you still see this, update to the latest version
3. Or contact support

### Problem: Empty reports

**Solution:**
1. Check your API keys are valid
2. Make sure you have billing set up on OpenAI
3. Try a well-known stock (AAPL, MSFT) to rule out data issues

### Problem: "Rate limit exceeded" for Alpha Vantage

**Solution:**
- Free tier: 25 calls/day, 5 calls/minute
- Wait a minute between analyses
- Or upgrade to premium ($50/month for 150 calls/minute)

### Getting Help

If you're still stuck:

1. **Check the logs:**
   - Look in `results/{TICKER}/{DATE}/message_tool.log`
   - Error messages are often at the end

2. **Search issues:**
   - Check the GitHub Issues page for similar problems

3. **Report a bug:**
   - Include: Error message, what you were trying to do, your OS
   - Don't include: API keys, personal information

---

## Appendix: Stock Ticker Examples

| Company | Ticker |
|---------|--------|
| Apple | AAPL |
| Microsoft | MSFT |
| Amazon | AMZN |
| Google | GOOGL |
| Meta (Facebook) | META |
| Tesla | TSLA |
| NVIDIA | NVDA |
| Netflix | NFLX |
| S&P 500 ETF | SPY |
| NASDAQ ETF | QQQ |

---

## Appendix: Glossary for Non-Traders

| Term | Definition |
|------|------------|
| **Ticker** | Stock symbol (e.g., AAPL for Apple) |
| **EMA** | Exponential Moving Average - weighted average of recent prices |
| **SMA** | Simple Moving Average - average price over a period |
| **MACD** | Momentum indicator showing trend changes |
| **RSI** | Relative Strength Index - shows if stock is overbought/oversold |
| **Bullish** | Expecting price to go up |
| **Bearish** | Expecting price to go down |
| **Stop Loss** | Price at which you'll sell to limit losses |
| **Take Profit** | Price at which you'll sell to lock in gains |
| **P/E Ratio** | Price to Earnings - valuation metric |
| **TTM** | Trailing Twelve Months - last 12 months of data |
| **YoY** | Year over Year - comparison to same period last year |

---

**Document Version:** 2.0
**Last Updated:** January 2025
**Need Help?** See [Troubleshooting](#14-troubleshooting) or file a GitHub issue.

---

## Acknowledgements

This project was made possible by the generous contributions of:

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - This project was inspired by the excellent YouTube video ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg), which demonstrated the exciting potential of multi-agent AI systems for financial analysis.

- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - The foundational multi-agent LLM trading framework created by Yijia Xiao, Edward Sun, Di Luo, and Wei Wang at [Tauric Research](https://tauric.ai/).

- **[Claude Code](https://claude.ai/code) & Claude Opus 4.5** by [Anthropic](https://www.anthropic.com/) - All code enhancements and documentation in this extended version were generated with the assistance of Claude Code powered by the Opus 4.5 model.
