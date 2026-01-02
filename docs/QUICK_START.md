# Quick Start Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework, extended with Options Analysis, Paper Trading, Backtesting, and Custom Agent Builder features.

Get started with TradingAgents in minutes! This guide provides 14 hands-on use cases that progressively introduce you to the system's capabilities, including Paper Trading, Backtesting, Options Analysis, and Custom Agents.

---

## Before You Begin

### Prerequisites Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] API keys configured (see below)

### Quick API Key Setup

1. **OpenAI API Key** (Required)
   - Go to: https://platform.openai.com/api-keys
   - Create account if needed
   - Generate new key
   - Save it securely

2. **Alpha Vantage API Key** (Required for market data)
   - Go to: https://www.alphavantage.co/support/#api-key
   - Enter email, get free key instantly
   - Save it securely

3. **Set Environment Variables**

   **Windows (Command Prompt):**
   ```cmd
   set OPENAI_API_KEY=your_openai_key_here
   set ALPHA_VANTAGE_API_KEY=your_alphavantage_key_here
   ```

   **Windows (PowerShell):**
   ```powershell
   $env:OPENAI_API_KEY = "your_openai_key_here"
   $env:ALPHA_VANTAGE_API_KEY = "your_alphavantage_key_here"
   ```

   **Mac/Linux:**
   ```bash
   export OPENAI_API_KEY=your_openai_key_here
   export ALPHA_VANTAGE_API_KEY=your_alphavantage_key_here
   ```

   **Or create a `.env` file** in the project root:
   ```
   OPENAI_API_KEY=your_openai_key_here
   ALPHA_VANTAGE_API_KEY=your_alphavantage_key_here
   ```

### Starting the CLI

```bash
# Activate virtual environment first
# Windows:
.venv\Scripts\activate

# Mac/Linux:
source .venv/bin/activate

# Start TradingAgents
python -m cli.main
```

You'll see:
```
╭─────────────────────────────────────────╮
│     TradingAgents - CLI Interface       │
╰─────────────────────────────────────────╯

Welcome to TradingAgents!
Type 'help' for available commands.

>
```

---

## Use Case 1: Your First Stock Analysis

**Goal:** Run a complete AI analysis on a well-known stock.

**What You'll Learn:** How to initiate an analysis and understand the output.

### Steps

1. Start the CLI:
   ```bash
   python -m cli.main
   ```

2. At the prompt, type:
   ```
   > analyze AAPL
   ```

3. Watch the agents work:
   ```
   Starting analysis for AAPL...

   [Market Analyst] Analyzing technical indicators...
   [News Analyst] Gathering recent news...
   [Social Analyst] Analyzing sentiment...
   [Fundamentals Analyst] Reviewing financials...

   [Bull Researcher] Building bullish case...
   [Bear Researcher] Building bearish case...
   [Research Manager] Evaluating debate...

   [Trader] Formulating investment plan...

   [Risk Analysts] Assessing risks...
   [Risk Judge] Making final decision...
   ```

4. Review the final decision:
   ```
   ══════════════════════════════════════════
   FINAL TRADING DECISION
   ══════════════════════════════════════════

   Action: BUY
   Confidence: 75%
   Position Size: 2% of portfolio

   Reasoning: Strong technical momentum with RSI
   indicating oversold conditions. Recent earnings
   beat expectations. News sentiment positive.

   Risk Factors:
   - Market volatility elevated
   - Sector rotation concerns
   ══════════════════════════════════════════
   ```

**Success!** You've completed your first AI-powered stock analysis.

---

## Use Case 2: Analyze a Different Stock

**Goal:** Analyze a stock you're interested in.

**What You'll Learn:** The system works with any US stock ticker.

### Steps

1. Choose any US stock ticker:
   - `MSFT` - Microsoft
   - `GOOGL` - Google
   - `AMZN` - Amazon
   - `TSLA` - Tesla
   - `NVDA` - NVIDIA

2. Run the analysis:
   ```
   > analyze MSFT
   ```

3. Compare results to your first analysis.

**Tip:** Try analyzing stocks from different sectors to see how the analysis varies.

---

## Use Case 3: Historical Date Analysis

**Goal:** Analyze a stock as of a specific past date.

**What You'll Learn:** How to test decisions against historical data.

### Steps

1. Choose a historical date (format: YYYY-MM-DD):
   ```
   > analyze AAPL 2024-01-15
   ```

2. The system will:
   - Use market data from that date
   - Gather news from around that time
   - Make a decision based on historical context

3. Compare to what actually happened:
   - Look up the stock's actual performance after that date
   - See if the AI's recommendation was correct

**Why This Matters:** Historical analysis helps validate the system's effectiveness.

---

## Use Case 4: Quick Technical Check

**Goal:** Get just the technical indicators without full analysis.

**What You'll Learn:** How to access specific data quickly.

### Steps

1. Run the test script for quick indicator check:
   ```bash
   python test.py
   ```

2. View output:
   ```
   MACD Indicators for AAPL:

   Date        MACD      Signal    Histogram
   2024-05-10  2.34      2.15      0.19
   2024-05-09  2.28      2.10      0.18
   2024-05-08  2.15      2.05      0.10
   ...
   ```

**Use Case:** Quick daily check without running full analysis.

---

## Use Case 5: Understanding Analyst Reports

**Goal:** Learn to read individual analyst reports.

**What You'll Learn:** What each analyst contributes to the decision.

### Understanding Each Analyst

When you run `analyze AAPL`, each analyst provides specific insights:

#### Market Analyst Report
```
Technical Analysis for AAPL:

TREND INDICATORS:
- SMA 20: $185.23 (price above = bullish)
- SMA 50: $182.45 (price above = bullish)
- MACD: Bullish crossover detected

MOMENTUM INDICATORS:
- RSI: 58 (neutral, not overbought/oversold)
- Stochastic: 72 (approaching overbought)

CONCLUSION: Moderately bullish technical setup
```

#### Fundamentals Analyst Report
```
Fundamental Analysis for AAPL:

VALUATION:
- P/E Ratio: 28.5 (vs sector avg 25.2)
- P/B Ratio: 45.2
- PEG Ratio: 2.1

PROFITABILITY:
- Gross Margin: 45.2%
- Net Margin: 25.3%
- ROE: 147%

GROWTH:
- Revenue Growth: 8.2% YoY
- EPS Growth: 12.5% YoY

CONCLUSION: Premium valuation but strong profitability
```

#### News Analyst Report
```
News Analysis for AAPL:

RECENT HEADLINES:
- "Apple announces new AI features" (Positive)
- "iPhone sales exceed expectations" (Positive)
- "Competition intensifies in China" (Negative)

INSIDER ACTIVITY:
- CEO sold $10M in shares (Neutral - planned sale)
- CFO bought $500K in shares (Positive signal)

SENTIMENT SCORE: 0.65 (Moderately Positive)
```

#### Social Analyst Report
```
Sentiment Analysis for AAPL:

SOCIAL MEDIA SENTIMENT:
- Twitter/X: 68% positive mentions
- Reddit: Active discussion, mixed sentiment
- StockTwits: Bullish bias

NEWS SENTIMENT:
- Overall: Positive (0.72/1.0)
- Volume: High (significant coverage)

CONCLUSION: Positive retail sentiment
```

---

## Use Case 6: The Research Debate

**Goal:** Understand how bull and bear researchers debate.

**What You'll Learn:** How conflicting viewpoints lead to balanced decisions.

### The Debate Process

After analysts report, researchers debate:

```
═══════════════════════════════════════
INVESTMENT DEBATE - Round 1
═══════════════════════════════════════

[BULL RESEARCHER]:
"Based on the analyst reports, I recommend BUYING AAPL:

1. Technical momentum is positive with MACD bullish crossover
2. Fundamentals show strong profitability (25% net margin)
3. News sentiment is favorable with new product announcements
4. Social sentiment indicates retail enthusiasm

Target: $200 within 3 months"

[BEAR RESEARCHER]:
"I advise CAUTION on AAPL:

1. RSI approaching overbought at 72
2. P/E of 28.5 is above sector average - overvalued
3. China competition poses significant risk
4. High expectations may lead to disappointment

Risk: Potential 15% downside if momentum reverses"
═══════════════════════════════════════
```

The Research Manager then judges:

```
[RESEARCH MANAGER DECISION]:

After evaluating both perspectives:

RECOMMENDATION: MODERATE BUY
- Bull case is stronger with concrete catalysts
- Bear concerns are valid but manageable
- Suggested position: 50% of normal allocation
- Set stop-loss at 8% below entry
```

---

## Use Case 7: Risk Assessment Understanding

**Goal:** Learn how risk management works.

**What You'll Learn:** How the system protects against bad decisions.

### Risk Team Debate

Three risk analysts with different perspectives debate:

```
═══════════════════════════════════════
RISK ASSESSMENT DEBATE
═══════════════════════════════════════

[AGGRESSIVE RISK ANALYST]:
"Market conditions favor taking risk:
- VIX is low at 14
- Trend is clearly bullish
- Earnings season has been positive
RECOMMENDATION: Full position size acceptable"

[CONSERVATIVE RISK ANALYST]:
"Caution is warranted:
- Valuation stretched vs historical averages
- Geopolitical risks remain elevated
- Interest rate environment uncertain
RECOMMENDATION: Reduce position to 50%"

[NEUTRAL RISK ANALYST]:
"Balanced assessment:
- Current setup is favorable but not extreme
- Risk/reward appears reasonable
- Standard position sizing appropriate
RECOMMENDATION: Proceed with standard allocation"
═══════════════════════════════════════
```

The Risk Judge makes final call:

```
[RISK JUDGE FINAL DECISION]:

APPROVED with modifications:
- Position size: 75% of standard (compromise)
- Entry: Current levels acceptable
- Stop-loss: Required at -7%
- Take-profit: Consider at +15%
- Review period: 2 weeks
```

---

## Use Case 8: Comparing Multiple Stocks

**Goal:** Analyze several stocks to find the best opportunity.

**What You'll Learn:** How to use TradingAgents for stock screening.

### Steps

1. Create a watchlist to analyze:
   ```
   > analyze AAPL
   > analyze MSFT
   > analyze GOOGL
   > analyze AMZN
   ```

2. Compare the results:

   | Stock | Recommendation | Confidence | Risk Level |
   |-------|---------------|------------|------------|
   | AAPL  | BUY           | 75%        | Moderate   |
   | MSFT  | HOLD          | 60%        | Low        |
   | GOOGL | STRONG BUY    | 82%        | Moderate   |
   | AMZN  | HOLD          | 55%        | High       |

3. Based on this comparison, GOOGL might be the best opportunity.

**Pro Tip:** Run analyses on the same day for fair comparison.

---

## Use Case 9: Sector Analysis

**Goal:** Analyze stocks within a specific sector.

**What You'll Learn:** How to evaluate sector trends.

### Example: Technology Sector

Analyze tech giants:
```
> analyze AAPL
> analyze MSFT
> analyze GOOGL
> analyze META
> analyze NVDA
```

### Example: Financial Sector

Analyze major banks:
```
> analyze JPM
> analyze BAC
> analyze GS
> analyze MS
> analyze WFC
```

### Example: Healthcare Sector

Analyze pharma companies:
```
> analyze JNJ
> analyze PFE
> analyze UNH
> analyze ABBV
> analyze MRK
```

**Insight:** If most stocks in a sector get bearish signals, it might indicate sector-wide weakness.

---

## Use Case 10: Learning from Past Decisions

**Goal:** Understand how the system learns and improves.

**What You'll Learn:** How agent memory affects future decisions.

### The Memory System

TradingAgents has a memory system that:
- Stores past analyses and decisions
- Tracks outcomes of previous recommendations
- Adjusts future recommendations based on learnings

### How It Works

1. After each analysis, outcomes are tracked
2. When similar situations arise, past experiences inform new decisions
3. Analysts can recall relevant historical context

### Viewing Memory (Advanced)

The memory is stored in ChromaDB. For advanced users:

```python
from tradingagents.agents.utils.agent_memory import FinancialSituationMemory

# Access analyst memory
memory = FinancialSituationMemory("market_analyst")

# Query similar situations
similar = memory.retrieve_similar_situations(current_context)
```

---

## Use Case 11: Paper Trading - Test Without Risk

**Goal:** Practice trading with virtual money before risking real capital.

**What You'll Learn:** How to simulate trades and track your portfolio.

### Quick Win: Your First Virtual Trade

```python
from tradingagents.paper_trading import PaperTradingEngine

# Start with $100,000 virtual capital
engine = PaperTradingEngine(initial_cash=100000)

# Buy 50 shares of Apple at current price
engine.buy("AAPL", shares=50, price=185.00)

# Check your portfolio
print(engine.get_portfolio_summary())
# Output:
# Cash: $90,750.00
# Positions:
#   AAPL: 50 shares @ $185.00 = $9,250.00
# Total Value: $100,000.00
```

### Quick Win: Track Your Performance

```python
# Later, sell with profit
engine.sell("AAPL", shares=25, price=195.00)

# Check realized profit
print(f"Realized P&L: ${engine.get_realized_pnl():.2f}")
# Output: Realized P&L: $250.00

# Get full performance report
report = engine.get_performance_report()
print(f"Win Rate: {report['win_rate']:.1%}")
print(f"Total Return: {report['total_return']:.2%}")
```

### Quick Win: Integrate with Analysis

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.paper_trading import PaperTradingEngine

# Run AI analysis
ta = TradingAgentsGraph()
state, decision = ta.propagate("NVDA", "2024-05-10")

# Execute based on recommendation
engine = PaperTradingEngine(initial_cash=50000)
if "BUY" in decision:
    engine.buy("NVDA", shares=20, price=875.00)
    print("Executed BUY based on AI recommendation!")
```

**Why Paper Trade?** Test strategies without losing real money. Build confidence before live trading.

---

## Use Case 12: Backtesting - Validate Your Strategies

**Goal:** Test how the AI would have performed historically.

**What You'll Learn:** How to backtest and understand performance metrics.

### Quick Win: One-Line Backtest

```python
from tradingagents.backtesting import quick_backtest

# Test AAPL strategy for 6 months
results = quick_backtest(
    ticker="AAPL",
    start_date="2024-01-01",
    end_date="2024-06-30",
    initial_capital=100000
)

# View key metrics
print(f"Total Return: {results.total_return:.2%}")
print(f"Sharpe Ratio: {results.sharpe_ratio:.2f}")
print(f"Max Drawdown: {results.max_drawdown:.2%}")
print(f"Win Rate: {results.win_rate:.1%}")
```

### Quick Win: Multi-Stock Backtest

```python
from tradingagents.backtesting import BacktestEngine

# Test across tech stocks
engine = BacktestEngine(initial_capital=100000)
results = engine.run(
    tickers=["AAPL", "MSFT", "GOOGL"],
    start_date="2024-01-01",
    end_date="2024-06-30"
)

# Compare per-stock performance
for ticker, perf in results.per_ticker.items():
    print(f"{ticker}: {perf.total_return:.2%}")
```

### Understanding Backtest Metrics

| Metric | Good Value | What It Means |
|--------|------------|---------------|
| Sharpe Ratio | > 1.0 | Good risk-adjusted returns |
| Max Drawdown | < 20% | Controlled losses |
| Win Rate | > 50% | More winners than losers |
| Profit Factor | > 1.5 | Profits exceed losses |

**Why Backtest?** Past performance doesn't guarantee future results, but it helps validate strategies aren't fundamentally flawed.

---

## Use Case 13: Options Analysis - Advanced Market Insights

**Goal:** Use options data to enhance trading decisions.

**What You'll Learn:** How to interpret options market sentiment.

### Quick Win: Check Put/Call Ratio

```python
from tradingagents.agents.utils.options_tools import get_put_call_ratio

# Get market sentiment from options
result = get_put_call_ratio("AAPL")
print(result)
# Output:
# Put/Call Ratio: 0.85
# Interpretation: Neutral (traders are balanced)
# Put Volume: 125,000
# Call Volume: 147,000
```

**Interpreting Put/Call Ratio:**
- **< 0.7:** Bullish sentiment (more calls being bought)
- **0.7-1.0:** Neutral sentiment
- **> 1.0:** Bearish sentiment (more puts being bought)

### Quick Win: Find Max Pain Price

```python
from tradingagents.agents.utils.options_tools import get_max_pain

# Where do most options expire worthless?
max_pain = get_max_pain("AAPL", "2024-02-16")
print(f"Max Pain Price: ${max_pain}")
# Output: Max Pain Price: $182.50
```

**Why Max Pain Matters:** Stocks tend to gravitate toward max pain as expiration approaches.

### Quick Win: Spot Unusual Activity

```python
from tradingagents.agents.utils.options_tools import analyze_unusual_activity

# Find unusual options volume
unusual = analyze_unusual_activity("TSLA", threshold=2.0)
for alert in unusual:
    print(f"Strike: ${alert['strike']}, Type: {alert['type']}")
    print(f"Volume: {alert['volume']} (vs avg: {alert['avg_volume']})")
    print(f"Signal: {alert['interpretation']}")
```

**Why Track Unusual Activity?** Large options bets often precede big moves - someone might know something!

---

## Use Case 14: Custom Agents - Build Your Own Analyst

**Goal:** Create specialized analysts for your specific needs.

**What You'll Learn:** How to extend TradingAgents with custom analysis.

### Quick Win: Create ESG Analyst (YAML Method)

Create file `my_esg_analyst.yaml`:
```yaml
name: "ESG Analyst"
role: "Environmental, Social, Governance Specialist"
category: "analyst"
description: "Evaluates companies on sustainability factors"

system_prompt: |
  You are an ESG (Environmental, Social, Governance) Analyst.

  For {ticker}, evaluate:
  1. Environmental impact and carbon footprint
  2. Social responsibility and labor practices
  3. Corporate governance quality
  4. ESG ratings from major providers

  Provide an ESG score (1-10) and investment implications.

tools:
  - get_news
  - get_fundamentals

output_field: esg_report
```

Use it:
```python
from tradingagents.custom_agents import load_agents_from_file, build_custom_agent
from langchain_openai import ChatOpenAI

# Load and build
load_agents_from_file("my_esg_analyst.yaml")
llm = ChatOpenAI(model="gpt-4o-mini")
agent = build_custom_agent("ESG Analyst", llm)

# Run analysis
result = agent({"company_of_interest": "AAPL", "trade_date": "2024-05-10"})
print(result["esg_report"])
```

### Quick Win: One-Line Custom Analyst

```python
from tradingagents.custom_agents import create_custom_analyst
from langchain_openai import ChatOpenAI

# Create crypto exposure analyst in one line
agent = create_custom_analyst(
    name="Crypto Analyst",
    role="Cryptocurrency Exposure Specialist",
    system_prompt="Analyze {ticker}'s exposure to cryptocurrency and blockchain technology...",
    llm=ChatOpenAI(model="gpt-4o-mini"),
    tools=["get_news", "get_fundamentals"]
)

# Use immediately
result = agent({"company_of_interest": "MSTR", "trade_date": "2024-05-10"})
```

### Quick Win: Programmatic Registration

```python
from tradingagents.custom_agents import register_agent, build_custom_agent

# Register without YAML
register_agent(
    name="Dividend Analyst",
    role="Income Investment Specialist",
    system_prompt="""Analyze {ticker} for dividend investing:
    - Dividend yield and history
    - Payout ratio sustainability
    - Dividend growth rate
    - Coverage by free cash flow""",
    tools=["get_fundamentals", "get_news"],
    category="analyst"
)

# Now use it anywhere
agent = build_custom_agent("Dividend Analyst", llm)
```

### Custom Agent Ideas

| Agent Type | Focus Area | Use Case |
|------------|------------|----------|
| ESG Analyst | Sustainability | Ethical investing |
| Crypto Analyst | Blockchain exposure | Tech stock analysis |
| Dividend Analyst | Income investing | Retirement portfolios |
| Sector Rotation | Economic cycles | Tactical allocation |
| Macro Analyst | Economic indicators | Market timing |

**Why Custom Agents?** Tailor the analysis to YOUR investment style and criteria!

---

## Quick Reference Card

### Essential Commands

| Command | Description | Example |
|---------|-------------|---------|
| `analyze [TICKER]` | Full analysis | `analyze AAPL` |
| `analyze [TICKER] [DATE]` | Historical analysis | `analyze AAPL 2024-01-15` |
| `help` | Show all commands | `help` |
| `quit` / `exit` | Exit the CLI | `quit` |

### Popular Stock Tickers

| Ticker | Company | Sector |
|--------|---------|--------|
| AAPL | Apple | Technology |
| MSFT | Microsoft | Technology |
| GOOGL | Google/Alphabet | Technology |
| AMZN | Amazon | Consumer |
| TSLA | Tesla | Automotive |
| NVDA | NVIDIA | Semiconductors |
| JPM | JPMorgan Chase | Financial |
| JNJ | Johnson & Johnson | Healthcare |
| V | Visa | Financial |
| WMT | Walmart | Retail |

### Understanding Recommendations

| Recommendation | Meaning | Action |
|---------------|---------|--------|
| STRONG BUY | High conviction bullish | Consider larger position |
| BUY | Bullish outlook | Standard position |
| HOLD | Neutral/Wait | No action needed |
| SELL | Bearish outlook | Consider exiting |
| STRONG SELL | High conviction bearish | Exit position |

### Confidence Levels

| Level | Meaning |
|-------|---------|
| 80%+ | Very high confidence |
| 60-80% | Moderate confidence |
| 40-60% | Low confidence |
| <40% | Very uncertain |

---

## Troubleshooting Quick Fixes

### "API Key not found"
```bash
# Check if set correctly
echo $OPENAI_API_KEY  # Mac/Linux
echo %OPENAI_API_KEY%  # Windows CMD
$env:OPENAI_API_KEY  # Windows PowerShell
```

### "Rate limit exceeded"
- Wait 60 seconds and try again
- Alpha Vantage free tier: 5 calls/minute, 500 calls/day

### "Connection error"
- Check internet connection
- Verify API keys are valid
- Try again in a few minutes

### "Module not found"
```bash
# Make sure virtual environment is activated
# Then reinstall dependencies
pip install -r requirements.txt
```

---

## Next Steps

Now that you've completed these 14 use cases, you're ready to:

1. **Read the full User Guide** (`docs/USER_GUIDE.md`)
   - Deeper understanding of all features
   - Paper Trading and Backtesting guides
   - Options analysis tutorials
   - Custom Agent creation

2. **Explore the Developer Guide** (`docs/DEVELOPER_GUIDE.md`)
   - Technical architecture of new features
   - Extend Paper Trading with custom slippage models
   - Add custom backtesting metrics
   - Build custom tools for your agents

3. **Check the Architecture Guide** (`docs/ARCHITECTURE.md`)
   - Understand the system design
   - Learn about the agent pipeline

4. **Explore Advanced Features**
   - Paper Trading: Build and test trading strategies risk-free
   - Backtesting: Validate strategies against historical data
   - Options Analysis: Leverage derivatives data for better signals
   - Custom Agents: Create analysts tailored to your investment style

---

## Getting Help

- **Documentation Issues:** Check the guides in the `docs/` folder
- **Bug Reports:** Create an issue on GitHub
- **Questions:** Review the FAQ in `docs/USER_GUIDE.md`

---

*Happy Trading! Remember: This is an educational tool. Always do your own research before making investment decisions.*

---

## Acknowledgements

This project was made possible by:

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - Inspired by ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg)
- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - The original multi-agent trading framework
- **[Claude Code](https://claude.ai/code) & Claude Opus 4.5** - AI-generated code and documentation
