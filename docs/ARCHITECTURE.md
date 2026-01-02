# TradingAgents Architecture Guide

This document provides a comprehensive view of the TradingAgents system architecture for developers who need to understand, maintain, or extend the system.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Component Details](#3-component-details)
4. [Data Flow](#4-data-flow)
5. [Agent System](#5-agent-system)
6. [State Management](#6-state-management)
7. [LangGraph Workflow](#7-langgraph-workflow)
8. [Data Layer](#8-data-layer)
9. [Memory System](#9-memory-system)
10. [Configuration System](#10-configuration-system)
11. [Extension Points](#11-extension-points)
12. [Design Decisions](#12-design-decisions)

---

## 1. System Overview

### What is TradingAgents?

TradingAgents is a multi-agent AI system that simulates a professional trading firm. It uses multiple specialized AI agents that collaborate to analyze stocks and make trading decisions.

### Core Philosophy

The system is built on these principles:

1. **Specialization**: Each agent has one job and does it well
2. **Debate**: Conflicting viewpoints lead to better decisions
3. **Risk Management**: Every decision goes through risk assessment
4. **Memory**: The system learns from past decisions
5. **Transparency**: All reasoning is visible and traceable

### Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                      User Interface                          │
│                    (CLI - Rich/Typer)                        │
├─────────────────────────────────────────────────────────────┤
│                   Orchestration Layer                        │
│                  (LangGraph StateGraph)                      │
├─────────────────────────────────────────────────────────────┤
│                      Agent Layer                             │
│    ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│    │ Analysts │  │Researchers│  │  Trader  │  │Risk Team │  │
│    └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
├─────────────────────────────────────────────────────────────┤
│                       LLM Layer                              │
│         (OpenAI / Anthropic / Google Models)                 │
├─────────────────────────────────────────────────────────────┤
│                      Data Layer                              │
│    ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│    │ yfinance │  │Alpha Vant│  │  Google  │  │  OpenAI  │  │
│    └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
├─────────────────────────────────────────────────────────────┤
│                     Memory Layer                             │
│                      (ChromaDB)                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. High-Level Architecture

### The Trading Firm Metaphor

TradingAgents mirrors a real trading firm structure:

```
                    ┌─────────────────┐
                    │   Risk Judge    │ ← Final decision authority
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │  Risky   │  │  Neutral │  │   Safe   │ ← Risk perspectives
        │ Analyst  │  │  Analyst │  │  Analyst │
        └──────────┘  └──────────┘  └──────────┘
                             │
                    ┌────────┴────────┐
                    │     Trader      │ ← Investment plan
                    └────────┬────────┘
                             │
                    ┌────────┴────────┐
                    │Research Manager │ ← Debate judge
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              ▼                              ▼
        ┌──────────┐                  ┌──────────┐
        │   Bull   │  ←── Debate ──→  │   Bear   │ ← Researchers
        │Researcher│                  │Researcher│
        └──────────┘                  └──────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
   ┌──────────┐        ┌──────────┐       ┌──────────┐
   │  Market  │        │   News   │       │  Social  │
   │ Analyst  │        │ Analyst  │       │ Analyst  │  ← Specialists
   └──────────┘        └──────────┘       └──────────┘
         │                   │                   │
         │            ┌──────────┐               │
         └───────────→│Fundamental│←─────────────┘
                      │ Analyst  │
                      └──────────┘
```

### Information Flow

1. **Input**: Ticker symbol + optional date
2. **Analysts**: Gather and analyze data
3. **Researchers**: Debate bullish vs bearish case
4. **Research Manager**: Judge debate, create plan
5. **Trader**: Synthesize into actionable plan
6. **Risk Team**: Debate risk perspectives
7. **Risk Judge**: Make final decision
8. **Output**: Trading recommendation with reasoning

---

## 3. Component Details

### Directory Structure

```
tradingagents/
├── __init__.py
├── default_config.py          # Configuration management
│
├── agents/                    # All agent implementations
│   ├── __init__.py
│   ├── analysts/             # Data analysis agents
│   │   ├── __init__.py
│   │   ├── market_analyst.py      # Technical analysis
│   │   ├── news_analyst.py        # News analysis
│   │   ├── social_analyst.py      # Sentiment analysis
│   │   └── fundamentals_analyst.py # Financial analysis
│   │
│   ├── researchers/          # Research debate agents
│   │   ├── __init__.py
│   │   ├── bull_researcher.py     # Bullish advocate
│   │   └── bear_researcher.py     # Bearish advocate
│   │
│   ├── managers/             # Decision-making agents
│   │   ├── __init__.py
│   │   ├── research_manager.py    # Research debate judge
│   │   └── risk_manager.py        # Risk debate judge
│   │
│   ├── trader/               # Trading agent
│   │   ├── __init__.py
│   │   └── trader.py              # Investment planning
│   │
│   ├── risk_mgmt/            # Risk assessment agents
│   │   ├── __init__.py
│   │   ├── aggressive_analyst.py  # Risk-on perspective
│   │   ├── conservative_analyst.py # Risk-off perspective
│   │   └── neutral_analyst.py     # Balanced perspective
│   │
│   └── utils/                # Shared utilities
│       ├── __init__.py
│       ├── agent_states.py        # State definitions
│       ├── agent_tools.py         # Tool definitions
│       └── agent_memory.py        # Memory system
│
├── dataflows/                # Data vendor implementations
│   ├── __init__.py
│   ├── interface.py               # Vendor routing
│   ├── yfinance_data.py           # Yahoo Finance data
│   ├── alphavantage_data.py       # Alpha Vantage data
│   ├── google_data.py             # Google News data
│   ├── openai_data.py             # OpenAI-powered data
│   └── local_data.py              # Local/cached data
│
└── graph/                    # Workflow orchestration
    ├── __init__.py
    ├── trading_graph.py           # Main orchestrator
    └── setup.py                   # Graph construction

cli/                          # Command-line interface
├── __init__.py
└── main.py                   # CLI implementation
```

### Key Files Explained

#### `tradingagents/graph/trading_graph.py`

The main entry point and orchestrator:

```python
class TradingAgentsGraph:
    """
    Main orchestrator for the multi-agent trading system.

    Responsibilities:
    - Initialize LLM connections
    - Create agent instances
    - Build the workflow graph
    - Execute analysis pipeline
    - Return final decision
    """

    def __init__(self, selected_analysts, config, debug):
        # Initialize LLMs (deep_think for reasoning, quick_think for simple tasks)
        # Create tool nodes for data access
        # Initialize agent memories (ChromaDB)
        # Build the StateGraph workflow

    def propagate(self, ticker, date):
        """
        Main entry point for analysis.

        Args:
            ticker: Stock symbol (e.g., "AAPL")
            date: Analysis date (e.g., "2024-05-10")

        Returns:
            tuple: (final_state, decision_string)
        """
```

#### `tradingagents/graph/setup.py`

Graph construction logic:

```python
class GraphSetup:
    """
    Builds the LangGraph StateGraph dynamically.

    The graph is constructed based on:
    - Selected analysts (configurable subset)
    - Debate round limits
    - Risk discussion limits
    """

    def create_graph(self):
        # Add analyst nodes
        # Add researcher debate loop
        # Add trader node
        # Add risk team debate loop
        # Wire all edges
        # Compile to executable
```

#### `tradingagents/agents/utils/agent_states.py`

State definitions for the workflow:

```python
class AgentState(TypedDict):
    """Main state that flows through the entire pipeline."""
    ticker: str
    date: str

    # Analyst reports
    market_report: str
    news_report: str
    social_report: str
    fundamentals_report: str

    # Research debate
    investment_debate_state: InvestDebateState

    # Trading plan
    trader_investment_plan: str

    # Risk assessment
    risk_debate_state: RiskDebateState

    # Final output
    final_trade_decision: str

class InvestDebateState(TypedDict):
    """Tracks the bull/bear research debate."""
    current_round: int
    max_rounds: int
    bull_argument: str
    bear_argument: str
    research_manager_decision: str

class RiskDebateState(TypedDict):
    """Tracks the risk assessment debate."""
    current_round: int
    max_rounds: int
    aggressive_view: str
    conservative_view: str
    neutral_view: str
    risk_judge_decision: str
```

---

## 4. Data Flow

### Complete Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                           USER INPUT                                 │
│                      ticker="AAPL", date="2024-05-10"               │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      INITIAL STATE CREATION                          │
│  AgentState(ticker="AAPL", date="2024-05-10", all_reports="")       │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
        ▼                         ▼                         ▼
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│Market Analyst │       │ News Analyst  │       │Social Analyst │
│               │       │               │       │               │
│ Tools:        │       │ Tools:        │       │ Tools:        │
│ -get_indicators│      │ -get_news     │       │ -get_news     │
│ -get_stock_data│      │ -get_global   │       │ (sentiment)   │
│               │       │ -get_insider  │       │               │
└───────┬───────┘       └───────┬───────┘       └───────┬───────┘
        │                       │                       │
        │    ┌──────────────────┴──────────────────┐   │
        │    │                                      │   │
        │    ▼                                      │   │
        │  ┌───────────────────┐                   │   │
        │  │Fundamentals Analyst│                  │   │
        │  │                   │                   │   │
        │  │ Tools:            │                   │   │
        │  │ -get_fundamentals │                   │   │
        │  │ -get_balance_sheet│                   │   │
        │  │ -get_income_stmt  │                   │   │
        │  │ -get_cash_flow    │                   │   │
        │  └─────────┬─────────┘                   │   │
        │            │                             │   │
        ▼            ▼                             ▼   ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      STATE WITH ANALYST REPORTS                      │
│  market_report="Technical analysis shows..."                         │
│  news_report="Recent headlines indicate..."                          │
│  social_report="Sentiment analysis reveals..."                       │
│  fundamentals_report="Financial metrics show..."                     │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
                    ▼                           ▼
            ┌───────────────┐           ┌───────────────┐
            │Bull Researcher│◄─────────►│Bear Researcher│
            │               │  Debate   │               │
            │ Makes bullish │  Rounds   │ Makes bearish │
            │ case from     │  (1-3)    │ case from     │
            │ analyst data  │           │ analyst data  │
            └───────┬───────┘           └───────┬───────┘
                    │                           │
                    └───────────┬───────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   Research Manager    │
                    │                       │
                    │ Evaluates debate      │
                    │ Produces investment   │
                    │ recommendation        │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │        Trader         │
                    │                       │
                    │ Synthesizes all info  │
                    │ Creates actionable    │
                    │ trading plan          │
                    └───────────┬───────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│   Aggressive  │       │    Neutral    │       │ Conservative  │
│ Risk Analyst  │◄─────►│ Risk Analyst  │◄─────►│ Risk Analyst  │
│               │Debate │               │       │               │
│ "Take risks"  │Rounds │ "Balanced"    │       │ "Be cautious" │
└───────┬───────┘       └───────┬───────┘       └───────┬───────┘
        │                       │                       │
        └───────────────────────┼───────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │      Risk Judge       │
                    │                       │
                    │ Final decision:       │
                    │ - Approve/Reject/     │
                    │   Modify trade        │
                    │ - Set position size   │
                    │ - Define risk limits  │
                    └───────────┬───────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        FINAL OUTPUT                                  │
│  final_trade_decision="BUY AAPL with 75% position size..."          │
└─────────────────────────────────────────────────────────────────────┘
```

### State Mutations

Each agent receives the state and updates specific fields:

| Agent | Reads | Writes |
|-------|-------|--------|
| Market Analyst | ticker, date | market_report |
| News Analyst | ticker, date | news_report |
| Social Analyst | ticker, date | social_report |
| Fundamentals Analyst | ticker, date | fundamentals_report |
| Bull Researcher | all reports | investment_debate_state.bull_argument |
| Bear Researcher | all reports | investment_debate_state.bear_argument |
| Research Manager | debate state | investment_debate_state.research_manager_decision |
| Trader | all above | trader_investment_plan |
| Risk Analysts | trader plan | risk_debate_state.*_view |
| Risk Judge | risk debate | final_trade_decision |

---

## 5. Agent System

### Agent Structure

Each agent follows this pattern:

```python
def create_agent(llm, tools, system_prompt):
    """
    Creates an agent with:
    - LLM: The language model for reasoning
    - Tools: Data access functions
    - System Prompt: Role-specific instructions
    """

    # Bind tools to the LLM
    llm_with_tools = llm.bind_tools(tools)

    # Create agent function
    def agent(state: AgentState) -> dict:
        # Prepare messages
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=format_task(state))
        ]

        # Get LLM response
        response = llm_with_tools.invoke(messages)

        # Process tool calls if any
        if response.tool_calls:
            tool_results = execute_tools(response.tool_calls)
            # Continue conversation with tool results

        # Return state update
        return {"relevant_field": response.content}

    return agent
```

### Agent Types

#### 1. Tool-Using Agents (Analysts)

These agents use tools to gather data:

```python
# Market Analyst Example
system_prompt = """
You are a Market Analyst specializing in technical analysis.
Your job is to analyze price patterns, volume, and technical indicators.

Available tools:
- get_indicators: Get MACD, RSI, moving averages
- get_stock_data: Get price and volume data

Provide a comprehensive technical analysis report.
"""

tools = [get_indicators, get_stock_data]
market_analyst = create_agent(llm, tools, system_prompt)
```

#### 2. Debate Agents (Researchers, Risk Analysts)

These agents argue positions:

```python
# Bull Researcher Example
system_prompt = """
You are a Bull Researcher. Your job is to build the strongest
possible bullish case for the stock.

Use the analyst reports to support your argument.
Be persuasive but honest about limitations.
"""

# No tools - uses analyst reports from state
bull_researcher = create_agent(llm, [], system_prompt)
```

#### 3. Judge Agents (Managers)

These agents evaluate debates and make decisions:

```python
# Research Manager Example
system_prompt = """
You are the Research Manager. You evaluate the bull and bear
cases presented by your researchers.

Your job is to:
1. Identify strengths/weaknesses in each argument
2. Make a balanced assessment
3. Provide a clear investment recommendation
"""

research_manager = create_agent(llm, [], system_prompt)
```

### Agent Communication

Agents don't communicate directly. Instead:

1. Agent A writes to state
2. Graph moves to Agent B
3. Agent B reads from state
4. Agent B writes to state
5. Continue...

```
Agent A ──write──► State ──read──► Agent B ──write──► State ──read──► Agent C
```

---

## 6. State Management

### State Definition

```python
from typing import TypedDict, Optional, List

class InvestDebateState(TypedDict):
    """Tracks the research debate between bull and bear researchers."""
    current_round: int          # Current debate round (1, 2, 3...)
    max_rounds: int             # Maximum allowed rounds
    bull_argument: str          # Bull researcher's current argument
    bear_argument: str          # Bear researcher's current argument
    research_manager_decision: str  # Manager's verdict

class RiskDebateState(TypedDict):
    """Tracks the risk assessment debate."""
    current_round: int          # Current discussion round
    max_rounds: int             # Maximum allowed rounds
    aggressive_view: str        # Risk-on perspective
    conservative_view: str      # Risk-off perspective
    neutral_view: str           # Balanced perspective
    risk_judge_decision: str    # Final risk verdict

class AgentState(TypedDict):
    """Main state that flows through the entire workflow."""
    # Input
    ticker: str                 # Stock symbol
    date: str                   # Analysis date

    # Analyst outputs
    market_report: str          # Technical analysis
    news_report: str            # News analysis
    social_report: str          # Sentiment analysis
    fundamentals_report: str    # Financial analysis

    # Research phase
    investment_debate_state: InvestDebateState

    # Trading phase
    trader_investment_plan: str

    # Risk phase
    risk_debate_state: RiskDebateState

    # Final output
    final_trade_decision: str

    # Metadata
    messages: List[dict]        # Conversation history
```

### State Transitions

```
┌─────────────────────────────────────────────────────────────────┐
│ INITIAL STATE                                                    │
│ {                                                                │
│   ticker: "AAPL",                                               │
│   date: "2024-05-10",                                           │
│   market_report: "",                                            │
│   news_report: "",                                              │
│   ...all empty...                                               │
│ }                                                                │
└─────────────────────────────┬───────────────────────────────────┘
                              │ Market Analyst
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ AFTER MARKET ANALYST                                             │
│ {                                                                │
│   ...                                                            │
│   market_report: "Technical Analysis: MACD shows...",           │
│   ...                                                            │
│ }                                                                │
└─────────────────────────────┬───────────────────────────────────┘
                              │ News Analyst
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ AFTER NEWS ANALYST                                               │
│ {                                                                │
│   ...                                                            │
│   market_report: "Technical Analysis: MACD shows...",           │
│   news_report: "Recent Headlines: Apple announces...",          │
│   ...                                                            │
│ }                                                                │
└─────────────────────────────┬───────────────────────────────────┘
                              │ ... more agents ...
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ FINAL STATE                                                      │
│ {                                                                │
│   ticker: "AAPL",                                               │
│   date: "2024-05-10",                                           │
│   market_report: "Technical Analysis: MACD shows...",           │
│   news_report: "Recent Headlines: Apple announces...",          │
│   social_report: "Sentiment Analysis: Twitter shows...",        │
│   fundamentals_report: "Financial Metrics: P/E ratio...",       │
│   investment_debate_state: {                                    │
│     current_round: 2,                                           │
│     bull_argument: "Strong buy case because...",                │
│     bear_argument: "Concerns include...",                       │
│     research_manager_decision: "Recommend BUY with..."          │
│   },                                                            │
│   trader_investment_plan: "Execute buy order for...",           │
│   risk_debate_state: {                                          │
│     aggressive_view: "Full position size...",                   │
│     conservative_view: "Reduce to 50%...",                      │
│     neutral_view: "Standard allocation...",                     │
│     risk_judge_decision: "Approved at 75%..."                   │
│   },                                                            │
│   final_trade_decision: "BUY AAPL at market..."                 │
│ }                                                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 7. LangGraph Workflow

### What is LangGraph?

LangGraph is a library for building stateful, multi-agent applications. Key concepts:

- **Nodes**: Processing units (agents, tools)
- **Edges**: Connections between nodes
- **State**: Data that flows through the graph
- **Conditional Edges**: Dynamic routing based on state

### Graph Construction

```python
from langgraph.graph import StateGraph, END

def build_trading_graph(config):
    # Create the graph with state schema
    graph = StateGraph(AgentState)

    # Add analyst nodes
    graph.add_node("market_analyst", market_analyst_fn)
    graph.add_node("market_tools", market_tools_fn)
    graph.add_node("news_analyst", news_analyst_fn)
    graph.add_node("news_tools", news_tools_fn)
    graph.add_node("social_analyst", social_analyst_fn)
    graph.add_node("fundamentals_analyst", fundamentals_analyst_fn)

    # Add research nodes
    graph.add_node("bull_researcher", bull_researcher_fn)
    graph.add_node("bear_researcher", bear_researcher_fn)
    graph.add_node("research_manager", research_manager_fn)

    # Add trading node
    graph.add_node("trader", trader_fn)

    # Add risk nodes
    graph.add_node("aggressive_analyst", aggressive_fn)
    graph.add_node("conservative_analyst", conservative_fn)
    graph.add_node("neutral_analyst", neutral_fn)
    graph.add_node("risk_judge", risk_judge_fn)

    # Wire edges (simplified)
    graph.set_entry_point("market_analyst")

    # Analyst chain
    graph.add_edge("market_analyst", "market_tools")
    graph.add_edge("market_tools", "news_analyst")
    graph.add_edge("news_analyst", "news_tools")
    graph.add_edge("news_tools", "social_analyst")
    graph.add_edge("social_analyst", "fundamentals_analyst")

    # Research debate loop
    graph.add_edge("fundamentals_analyst", "bull_researcher")
    graph.add_edge("bull_researcher", "bear_researcher")
    graph.add_conditional_edges(
        "bear_researcher",
        should_continue_debate,
        {
            "continue": "bull_researcher",  # More rounds
            "end": "research_manager"       # Debate finished
        }
    )

    # Trader
    graph.add_edge("research_manager", "trader")

    # Risk debate loop
    graph.add_edge("trader", "aggressive_analyst")
    graph.add_edge("aggressive_analyst", "conservative_analyst")
    graph.add_edge("conservative_analyst", "neutral_analyst")
    graph.add_conditional_edges(
        "neutral_analyst",
        should_continue_risk_discussion,
        {
            "continue": "aggressive_analyst",
            "end": "risk_judge"
        }
    )

    # Final decision
    graph.add_edge("risk_judge", END)

    return graph.compile()
```

### Visual Graph Representation

```
                          ┌─────────────┐
                          │    START    │
                          └──────┬──────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │    Market Analyst      │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │    Market Tools        │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │     News Analyst       │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │      News Tools        │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │    Social Analyst      │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │ Fundamentals Analyst   │
                    └────────────┬───────────┘
                                 │
                                 ▼
              ┌──────────────────────────────────────┐
              │         RESEARCH DEBATE LOOP         │
              │  ┌─────────────────────────────────┐ │
              │  │                                 │ │
              │  │  ┌─────────┐     ┌─────────┐   │ │
              │  └─►│  Bull   │────►│  Bear   │───┘ │
              │     │Researcher│    │Researcher│     │
              │     └─────────┘     └────┬────┘     │
              │                          │          │
              │            rounds < max? │          │
              │                          ▼          │
              │                   ┌───────────┐     │
              │                   │  Research │     │
              │                   │  Manager  │     │
              │                   └─────┬─────┘     │
              └─────────────────────────┼──────────┘
                                        │
                                        ▼
                          ┌────────────────────────┐
                          │        Trader          │
                          └────────────┬───────────┘
                                       │
                                       ▼
              ┌──────────────────────────────────────┐
              │          RISK DEBATE LOOP            │
              │  ┌─────────────────────────────────┐ │
              │  │                                 │ │
              │  │  ┌────────┐ ┌────────┐ ┌─────┐ │ │
              │  └─►│Aggress.│►│Conserv.│►│Neut.│─┘ │
              │     └────────┘ └────────┘ └──┬──┘   │
              │                              │      │
              │              rounds < max?   │      │
              │                              ▼      │
              │                      ┌────────────┐ │
              │                      │Risk Judge  │ │
              │                      └─────┬──────┘ │
              └────────────────────────────┼───────┘
                                           │
                                           ▼
                              ┌────────────────────────┐
                              │          END           │
                              └────────────────────────┘
```

### Conditional Edge Functions

```python
def should_continue_debate(state: AgentState) -> str:
    """Decide whether to continue the research debate."""
    debate_state = state["investment_debate_state"]

    if debate_state["current_round"] >= debate_state["max_rounds"]:
        return "end"

    # Could also check if consensus reached
    return "continue"

def should_continue_risk_discussion(state: AgentState) -> str:
    """Decide whether to continue risk assessment."""
    risk_state = state["risk_debate_state"]

    if risk_state["current_round"] >= risk_state["max_rounds"]:
        return "end"

    return "continue"
```

---

## 8. Data Layer

### Vendor Interface

The data layer uses a routing system for flexible data sourcing:

```python
# tradingagents/dataflows/interface.py

# Define which vendor handles each method
VENDOR_METHODS = {
    "yfinance": {
        "get_stock_data": yfinance_get_stock_data,
        "get_indicators": yfinance_get_indicators,
        # ...
    },
    "alpha_vantage": {
        "get_stock_data": av_get_stock_data,
        "get_news": av_get_news,
        "get_fundamentals": av_get_fundamentals,
        # ...
    },
    "google": {
        "get_news": google_get_news,
        "get_global_news": google_get_global_news,
    },
    "openai": {
        "analyze_sentiment": openai_analyze_sentiment,
    },
    "local": {
        "get_cached_data": local_get_cached_data,
    }
}

def route_to_vendor(method_name: str, *args, **kwargs):
    """
    Route a data request to the appropriate vendor.

    Uses configuration to determine primary vendor,
    with automatic fallback to alternatives.
    """
    config = get_current_config()

    # Check for tool-specific override
    if method_name in config["tool_vendors"]:
        vendor = config["tool_vendors"][method_name]
    else:
        # Use category-level vendor
        category = get_method_category(method_name)
        vendor = config["data_vendors"][category]

    # Try primary vendor
    try:
        return VENDOR_METHODS[vendor][method_name](*args, **kwargs)
    except Exception as e:
        # Fallback to alternatives
        for alt_vendor in get_fallback_vendors(vendor):
            if method_name in VENDOR_METHODS.get(alt_vendor, {}):
                try:
                    return VENDOR_METHODS[alt_vendor][method_name](*args, **kwargs)
                except:
                    continue
        raise e
```

### Data Categories

```python
# Configuration categories
DATA_CATEGORIES = {
    "core_stock_apis": [
        "get_stock_data",
        "get_historical_prices",
        "get_realtime_quote"
    ],
    "technical_indicators": [
        "get_indicators",
        "get_macd",
        "get_rsi",
        "get_moving_averages"
    ],
    "fundamental_data": [
        "get_fundamentals",
        "get_balance_sheet",
        "get_income_statement",
        "get_cash_flow"
    ],
    "news_data": [
        "get_news",
        "get_global_news",
        "get_insider_trading",
        "get_earnings_calendar"
    ]
}
```

### Adding a New Data Vendor

1. Create vendor module:
```python
# tradingagents/dataflows/my_vendor.py

def get_stock_data(ticker: str, date: str) -> dict:
    """Fetch stock data from MyVendor API."""
    response = my_vendor_api.fetch(ticker, date)
    return normalize_response(response)

def get_news(ticker: str, date: str) -> list:
    """Fetch news from MyVendor."""
    # Implementation
    pass
```

2. Register in interface:
```python
# In interface.py
from .my_vendor import get_stock_data, get_news

VENDOR_METHODS["my_vendor"] = {
    "get_stock_data": get_stock_data,
    "get_news": get_news,
}
```

3. Configure usage:
```python
config["data_vendors"]["news_data"] = "my_vendor"
```

---

## 9. Memory System

### ChromaDB Integration

TradingAgents uses ChromaDB for persistent agent memory:

```python
# tradingagents/agents/utils/agent_memory.py

import chromadb
from chromadb.config import Settings

class FinancialSituationMemory:
    """
    Persistent memory for financial agents.

    Stores:
    - Past analyses
    - Decision outcomes
    - Market patterns
    - Learned insights
    """

    def __init__(self, agent_name: str):
        self.client = chromadb.Client(Settings(
            persist_directory="./chroma_db",
            anonymized_telemetry=False
        ))

        self.collection = self.client.get_or_create_collection(
            name=f"{agent_name}_memory",
            metadata={"agent": agent_name}
        )

    def store_situation(self, situation: dict, outcome: str):
        """Store a situation and its outcome for future reference."""
        # Create embedding from situation
        embedding = self._create_embedding(situation)

        self.collection.add(
            documents=[json.dumps(situation)],
            embeddings=[embedding],
            metadatas=[{"outcome": outcome, "timestamp": time.time()}],
            ids=[str(uuid.uuid4())]
        )

    def retrieve_similar_situations(self, current: dict, n: int = 5) -> list:
        """Find similar past situations to inform current decision."""
        embedding = self._create_embedding(current)

        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=n
        )

        return results

    def reflect_and_remember(self, returns: float):
        """
        Reflect on recent decisions based on actual returns.
        Update memory with learnings.
        """
        # Get recent decisions
        recent = self._get_recent_decisions()

        # Analyze what worked and what didn't
        for decision in recent:
            if returns > 0:
                self._reinforce_positive(decision)
            else:
                self._note_failure(decision)
```

### Memory Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Memory System                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐    ┌──────────────────┐                  │
│  │ Market Analyst   │    │  News Analyst    │                  │
│  │     Memory       │    │     Memory       │                  │
│  └────────┬─────────┘    └────────┬─────────┘                  │
│           │                       │                             │
│           ▼                       ▼                             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    ChromaDB                              │   │
│  │  ┌───────────────────────────────────────────────────┐  │   │
│  │  │ Collection: market_analyst_memory                  │  │   │
│  │  │   - Past technical analyses                        │  │   │
│  │  │   - Pattern recognition outcomes                   │  │   │
│  │  └───────────────────────────────────────────────────┘  │   │
│  │  ┌───────────────────────────────────────────────────┐  │   │
│  │  │ Collection: news_analyst_memory                    │  │   │
│  │  │   - News correlation with price movements          │  │   │
│  │  │   - Sentiment accuracy history                     │  │   │
│  │  └───────────────────────────────────────────────────┘  │   │
│  │  ┌───────────────────────────────────────────────────┐  │   │
│  │  │ Collection: trader_memory                          │  │   │
│  │  │   - Past trade decisions                           │  │   │
│  │  │   - Success/failure patterns                       │  │   │
│  │  └───────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 10. Configuration System

### Default Configuration

```python
# tradingagents/default_config.py

DEFAULT_CONFIG = {
    # LLM Settings
    "llm_provider": "openai",      # "openai", "anthropic", "google"
    "deep_think_llm": "gpt-4o",    # For complex reasoning
    "quick_think_llm": "gpt-4o-mini",  # For simple tasks

    # Data Vendor Settings (category-level)
    "data_vendors": {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "alpha_vantage",
        "news_data": "alpha_vantage"
    },

    # Tool-specific overrides (takes precedence)
    "tool_vendors": {
        # "get_news": "google"  # Would override for just this tool
    },

    # Debate Settings
    "max_debate_rounds": 2,
    "max_risk_discuss_rounds": 1,

    # Memory Settings
    "use_memory": True,
    "memory_persist_dir": "./chroma_db",

    # Debug Settings
    "debug": False,
    "log_level": "INFO"
}
```

### Configuration Priority

```
Tool-Specific Override  (highest priority)
         ↓
Category-Level Vendor
         ↓
Default Configuration   (lowest priority)
```

### Example Custom Configuration

```python
# Custom configuration for different use cases

# High-performance configuration
performance_config = DEFAULT_CONFIG.copy()
performance_config.update({
    "llm_provider": "openai",
    "deep_think_llm": "gpt-4o",
    "quick_think_llm": "gpt-4o-mini",
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
})

# Research configuration (more thorough)
research_config = DEFAULT_CONFIG.copy()
research_config.update({
    "llm_provider": "anthropic",
    "deep_think_llm": "claude-3-5-sonnet-20241022",
    "max_debate_rounds": 3,
    "max_risk_discuss_rounds": 2,
})

# Cost-effective configuration
budget_config = DEFAULT_CONFIG.copy()
budget_config.update({
    "deep_think_llm": "gpt-4o-mini",
    "quick_think_llm": "gpt-4o-mini",
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
})
```

---

## 11. Extension Points

### Adding a New Analyst

1. **Create the analyst module:**

```python
# tradingagents/agents/analysts/options_analyst.py

from langchain_core.messages import SystemMessage, HumanMessage

SYSTEM_PROMPT = """
You are an Options Analyst specializing in derivatives analysis.
Your job is to analyze options flow and implied volatility.

Available tools:
- get_options_chain: Get put/call data
- get_implied_volatility: Get IV metrics

Provide a comprehensive options analysis report.
"""

def create_options_analyst(llm, tools):
    def options_analyst(state: AgentState) -> dict:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Analyze options for {state['ticker']}")
        ]

        # Bind tools and invoke
        response = llm.bind_tools(tools).invoke(messages)

        return {"options_report": response.content}

    return options_analyst
```

2. **Add to state:**

```python
# In agent_states.py
class AgentState(TypedDict):
    # ... existing fields ...
    options_report: str  # Add new field
```

3. **Wire into graph:**

```python
# In setup.py
graph.add_node("options_analyst", options_analyst_fn)
graph.add_edge("fundamentals_analyst", "options_analyst")
graph.add_edge("options_analyst", "bull_researcher")  # Before research
```

### Adding a New Data Source

1. **Create vendor module:**

```python
# tradingagents/dataflows/polygon_data.py

import polygon

def get_stock_data(ticker: str, date: str) -> dict:
    client = polygon.RESTClient(api_key=os.getenv("POLYGON_API_KEY"))
    aggs = client.get_aggs(ticker, 1, "day", date, date)
    return format_data(aggs)

def get_options_flow(ticker: str) -> list:
    # Implementation
    pass
```

2. **Register vendor:**

```python
# In interface.py
VENDOR_METHODS["polygon"] = {
    "get_stock_data": polygon_get_stock_data,
    "get_options_flow": polygon_get_options_flow,
}
```

3. **Configure:**

```python
config["tool_vendors"]["get_options_flow"] = "polygon"
```

### Adding a New LLM Provider

1. **Create provider initialization:**

```python
# In trading_graph.py

def init_llm(provider: str, model: str):
    if provider == "openai":
        return ChatOpenAI(model=model)
    elif provider == "anthropic":
        return ChatAnthropic(model=model)
    elif provider == "google":
        return ChatGoogleGenerativeAI(model=model)
    elif provider == "mistral":  # New provider
        from langchain_mistralai import ChatMistralAI
        return ChatMistralAI(model=model)
    else:
        raise ValueError(f"Unknown provider: {provider}")
```

---

## 12. Design Decisions

### Why Multiple Agents?

**Problem:** Single LLM can have biased or one-dimensional analysis.

**Solution:** Multiple specialized agents that:
- Each focus on specific domain expertise
- Debate to surface conflicting viewpoints
- Produce more balanced decisions

### Why Debate Mechanism?

**Problem:** Confirmation bias in analysis.

**Solution:** Explicit bull/bear debate:
- Forces consideration of both sides
- Manager must justify decision
- Creates audit trail of reasoning

### Why Sequential Workflow?

**Problem:** Information dependencies between agents.

**Solution:** LangGraph StateGraph with defined edges:
- Analysts run first (data gathering)
- Researchers use analyst reports
- Trader uses research conclusions
- Risk team reviews trader plan

### Why Vendor Routing?

**Problem:** Single data source creates dependency and failure risk.

**Solution:** Vendor abstraction layer:
- Configure preferred vendors per category
- Automatic fallback on failure
- Easy to add new sources
- Tool-level overrides for flexibility

### Why ChromaDB for Memory?

**Problem:** LLMs have no persistent memory between sessions.

**Solution:** Vector database for semantic memory:
- Store past situations with outcomes
- Retrieve similar cases for context
- Enable learning from history

### Trade-offs

| Decision | Benefit | Cost |
|----------|---------|------|
| Multi-agent | Better analysis | Higher latency, more API calls |
| Debate rounds | More thorough | Increased cost per analysis |
| Memory system | Learning capability | Storage requirements |
| Vendor fallback | Reliability | Complexity |

---

## Summary

TradingAgents is built on these architectural pillars:

1. **Multi-Agent Collaboration**: Specialized agents work together
2. **Structured Debate**: Bull/bear and risk debates ensure balanced decisions
3. **Flexible Data Layer**: Vendor routing with fallback
4. **Stateful Workflow**: LangGraph manages complex agent interactions
5. **Persistent Memory**: ChromaDB enables learning from history
6. **Configurable Everything**: Easy to customize for different needs

This architecture enables a robust, extensible trading analysis system that can evolve with new data sources, agents, and capabilities.

---

*For implementation details, see the Developer Guide. For usage examples, see the Quick Start Guide.*
