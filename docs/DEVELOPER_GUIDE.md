# TradingAgents Developer Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework, extended with Options Analysis, Paper Trading, Backtesting, and Custom Agent Builder features.

A comprehensive guide for developers who want to understand, modify, and extend the TradingAgents framework. This guide assumes you have programming experience (C, C++, Java) but are new to Python, LLM applications, and modern web development patterns.

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Prerequisites and Setup](#2-prerequisites-and-setup)
3. [Python Fundamentals for C/C++/Java Developers](#3-python-fundamentals-for-ccjava-developers)
4. [Understanding the Technology Stack](#4-understanding-the-technology-stack)
5. [Project Structure Deep Dive](#5-project-structure-deep-dive)
6. [Core Concepts](#6-core-concepts)
7. [The Agent System](#7-the-agent-system)
8. [The Data Layer](#8-the-data-layer)
9. [The Workflow Engine (LangGraph)](#9-the-workflow-engine-langgraph)
10. [Memory and Learning System](#10-memory-and-learning-system)
11. [Configuration System](#11-configuration-system)
12. [Adding New Features](#12-adding-new-features)
13. [Testing and Debugging](#13-testing-and-debugging)
14. [Common Patterns and Best Practices](#14-common-patterns-and-best-practices)
15. [Troubleshooting Guide](#15-troubleshooting-guide)
16. [Options Chain Data Module](#16-options-chain-data-module)
17. [Paper Trading System](#17-paper-trading-system)
18. [Backtesting Engine](#18-backtesting-engine)
19. [Custom Agent Builder](#19-custom-agent-builder)

---

## 1. Introduction

### What is TradingAgents?

TradingAgents is a **multi-agent LLM (Large Language Model) framework** that simulates how a professional trading firm makes investment decisions. Instead of one monolithic program, it uses 12 specialized AI "agents" that work together:

- **Analyst agents** gather data (like junior analysts at a firm)
- **Researcher agents** debate the investment case (bullish vs. bearish)
- **A trader agent** synthesizes recommendations
- **Risk management agents** assess and approve/reject decisions

### Why Multi-Agent Architecture?

Think of it like a software system with multiple microservices instead of a monolith:

| Monolithic Approach | Multi-Agent Approach |
|---------------------|----------------------|
| Single prompt to LLM | Multiple specialized prompts |
| One perspective | Multiple perspectives (bull, bear, risk) |
| Hard to debug | Each agent's output is traceable |
| Limited reasoning | Debate mechanism improves quality |

### How This Guide is Organized

This guide follows a "building blocks" approach:
1. First, we cover Python basics for developers from other languages
2. Then, we explain each technology layer (LangChain, LangGraph, ChromaDB)
3. Finally, we show how to modify and extend the system

---

## 2. Prerequisites and Setup

### Required Software

| Software | Version | Purpose | Download |
|----------|---------|---------|----------|
| Python | 3.10+ | Runtime | python.org |
| Git | Any | Version control | git-scm.com |
| VS Code (recommended) | Any | IDE | code.visualstudio.com |

### Step-by-Step Setup

#### Step 1: Install Python

**Windows:**
1. Download Python from https://www.python.org/downloads/
2. Run installer, **CHECK "Add Python to PATH"** (very important!)
3. Open Command Prompt, verify: `python --version`

**Mac:**
```bash
brew install python@3.11
```

**Linux:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv
```

#### Step 2: Clone the Repository

```bash
# Navigate to where you want the project
cd ~/projects

# Clone (or download and extract ZIP)
git clone <repository-url>
cd TradingAgents-main
```

#### Step 3: Create Virtual Environment

**What is a virtual environment?**
In Python, a virtual environment is like a sandbox that keeps project dependencies isolated. Think of it like having separate `node_modules` folders for each Node.js project, or separate Maven local repositories.

```bash
# Create virtual environment
python -m venv .venv

# Activate it (MUST do this every time you open a new terminal)
# Windows Git Bash:
source .venv/Scripts/activate

# Windows CMD:
.venv\Scripts\activate

# Windows PowerShell:
.venv\Scripts\Activate.ps1

# Mac/Linux:
source .venv/bin/activate

# You'll see (.venv) at the start of your prompt when activated
```

#### Step 4: Install Dependencies

```bash
# This reads requirements.txt and installs all packages
pip install -r requirements.txt
```

This installs ~200 packages including:
- `langchain` - LLM application framework
- `langgraph` - Workflow orchestration
- `chromadb` - Vector database for memory
- `yfinance` - Stock data
- `rich` - Beautiful terminal UI

#### Step 5: Configure API Keys

Create a file named `.env` in the project root:

```bash
# .env file
OPENAI_API_KEY=sk-your-key-here
ALPHA_VANTAGE_API_KEY=your-key-here
```

**Getting API Keys:**
- **OpenAI**: https://platform.openai.com/api-keys (requires account, has costs)
- **Alpha Vantage**: https://www.alphavantage.co/support/#api-key (free, 25 calls/day)

#### Step 6: Verify Setup

```bash
# Test that data sources work
python test.py

# Expected output: MACD indicator values for AAPL
```

---

## 3. Python Fundamentals for C/C++/Java Developers

### Key Differences from C/C++/Java

#### No Semicolons, Indentation Matters

```python
# Python uses indentation instead of braces
def calculate_sum(a, b):
    result = a + b    # 4 spaces indentation
    return result     # No semicolon needed

# Equivalent C++:
# int calculateSum(int a, int b) {
#     int result = a + b;
#     return result;
# }
```

#### Dynamic Typing

```python
# Variables don't have declared types
x = 5           # x is an int
x = "hello"     # Now x is a string (this is valid!)

# Type hints (optional, for documentation)
def greet(name: str) -> str:
    return f"Hello, {name}"
```

#### Dictionaries (Like HashMap/Map)

```python
# Creating a dictionary
config = {
    "llm_provider": "openai",
    "max_rounds": 3
}

# Accessing values
provider = config["llm_provider"]  # "openai"
provider = config.get("llm_provider", "default")  # With default

# Adding/modifying
config["new_key"] = "new_value"
```

#### Lists (Like ArrayList/Vector)

```python
# Creating a list
analysts = ["market", "news", "fundamentals"]

# Accessing
first = analysts[0]  # "market"
last = analysts[-1]  # "fundamentals" (negative indexing!)

# List comprehension (powerful Python feature)
upper = [a.upper() for a in analysts]  # ["MARKET", "NEWS", "FUNDAMENTALS"]
```

#### Functions as First-Class Citizens

```python
# Functions can be passed as arguments
def apply_twice(func, value):
    return func(func(value))

def double(x):
    return x * 2

result = apply_twice(double, 5)  # 20
```

#### Decorators (Like Java Annotations)

```python
# A decorator wraps a function
def log_calls(func):
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_calls  # This is a decorator
def my_function():
    print("Inside function")

my_function()
# Output:
# Calling my_function
# Inside function
```

#### Classes

```python
class TradingAgent:
    # Constructor
    def __init__(self, name: str, llm):
        self.name = name      # Instance variable
        self.llm = llm

    # Instance method
    def analyze(self, ticker: str) -> str:
        return f"{self.name} analyzing {ticker}"

    # No explicit access modifiers
    # Convention: _private (single underscore) means "internal"
    def _internal_method(self):
        pass
```

#### Importing Modules

```python
# Import entire module
import os

# Import specific items
from tradingagents.graph.trading_graph import TradingAgentsGraph

# Import with alias
import pandas as pd

# Relative imports (within same package)
from .utils import helper_function
from ..dataflows import interface
```

---

## 4. Understanding the Technology Stack

### Layer 1: LangChain

**What it is:** A framework for building LLM-powered applications.

**Key concepts:**

```python
# 1. Chat Models - Interface to LLMs
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7  # 0=deterministic, 1=creative
)

# 2. Messages - Structured communication
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

messages = [
    SystemMessage(content="You are a financial analyst"),
    HumanMessage(content="Analyze AAPL stock")
]
response = llm.invoke(messages)  # Returns AIMessage

# 3. Tools - Functions LLMs can call
from langchain_core.tools import tool

@tool
def get_stock_price(symbol: str) -> float:
    """Get current stock price for a symbol."""
    # Implementation here
    return 150.0

# 4. Tool Binding - Attach tools to LLM
llm_with_tools = llm.bind_tools([get_stock_price])
```

### Layer 2: LangGraph

**What it is:** A library for building stateful, multi-step LLM workflows as graphs.

**Key concepts:**

```python
from langgraph.graph import StateGraph, START, END
from typing import TypedDict

# 1. Define State - Data that flows through the graph
class MyState(TypedDict):
    input: str
    analysis: str
    decision: str

# 2. Define Nodes - Functions that process state
def analyze_node(state: MyState) -> dict:
    # Read from state, do work, return updates
    return {"analysis": f"Analyzed: {state['input']}"}

def decide_node(state: MyState) -> dict:
    return {"decision": "BUY" if "good" in state["analysis"] else "HOLD"}

# 3. Build Graph
workflow = StateGraph(MyState)
workflow.add_node("analyze", analyze_node)
workflow.add_node("decide", decide_node)

# 4. Define Edges (flow)
workflow.add_edge(START, "analyze")
workflow.add_edge("analyze", "decide")
workflow.add_edge("decide", END)

# 5. Compile and Run
app = workflow.compile()
result = app.invoke({"input": "AAPL looks good"})
```

### Layer 3: ChromaDB

**What it is:** A vector database for storing and retrieving by semantic similarity.

**Key concepts:**

```python
import chromadb

# 1. Create client and collection
client = chromadb.PersistentClient(path="./my_db")
collection = client.get_or_create_collection("memories")

# 2. Add documents (automatically creates embeddings)
collection.add(
    documents=["Market was volatile, recommended HOLD"],
    ids=["memory_1"]
)

# 3. Query by similarity (not exact match!)
results = collection.query(
    query_texts=["Current market is unstable"],
    n_results=3
)
# Returns most semantically similar documents
```

**Why vector databases?**
- Traditional DB: `SELECT * FROM memories WHERE text = "exact match"`
- Vector DB: Find documents with similar *meaning*, even if words differ

---

## 5. Project Structure Deep Dive

```
TradingAgents-main/
├── cli/                          # Command-line interface
│   └── main.py                   # Interactive CLI with Rich UI
│
├── tradingagents/                # Main package
│   ├── __init__.py               # Package initializer
│   │
│   ├── agents/                   # All agent implementations
│   │   ├── __init__.py           # Exports all agent creators
│   │   │
│   │   ├── analysts/             # Data-gathering agents
│   │   │   ├── market_analyst.py       # Technical analysis
│   │   │   ├── social_media_analyst.py # Sentiment analysis
│   │   │   ├── news_analyst.py         # News analysis
│   │   │   └── fundamentals_analyst.py # Financial statements
│   │   │
│   │   ├── researchers/          # Debate agents
│   │   │   ├── bull_researcher.py  # Argues FOR investment
│   │   │   └── bear_researcher.py  # Argues AGAINST investment
│   │   │
│   │   ├── managers/             # Decision-making agents
│   │   │   ├── research_manager.py # Judges investment debate
│   │   │   └── risk_manager.py     # Final decision maker
│   │   │
│   │   ├── risk_mgmt/            # Risk assessment agents
│   │   │   ├── aggresive_debator.py   # High-risk perspective
│   │   │   ├── conservative_debator.py # Low-risk perspective
│   │   │   └── neutral_debator.py     # Balanced perspective
│   │   │
│   │   ├── trader/               # Trading agent
│   │   │   └── trader.py         # Synthesizes recommendations
│   │   │
│   │   └── utils/                # Shared utilities
│   │       ├── agent_states.py   # State type definitions
│   │       ├── agent_utils.py    # Helper functions
│   │       ├── memory.py         # ChromaDB memory wrapper
│   │       └── *_tools.py        # Tool definitions
│   │
│   ├── dataflows/                # Data vendors
│   │   ├── interface.py          # Vendor routing logic
│   │   ├── config.py             # Vendor configuration
│   │   ├── y_finance.py          # Yahoo Finance implementation
│   │   ├── alpha_vantage.py      # Alpha Vantage implementation
│   │   ├── google.py             # Google News
│   │   ├── openai.py             # OpenAI-based data
│   │   └── local.py              # Local data sources
│   │
│   ├── graph/                    # LangGraph workflow
│   │   ├── trading_graph.py      # Main TradingAgentsGraph class
│   │   ├── setup.py              # Graph construction
│   │   ├── conditional_logic.py  # Routing conditions
│   │   ├── propagation.py        # State initialization
│   │   ├── reflection.py         # Learning from outcomes
│   │   └── signal_processing.py  # Extract BUY/SELL/HOLD
│   │
│   └── default_config.py         # Default configuration
│
├── docs/                         # Documentation
├── results/                      # Output directory (auto-created)
│
├── main.py                       # Simple programmatic example
├── test.py                       # Data vendor test
├── requirements.txt              # Python dependencies
├── pyproject.toml                # Project metadata
├── setup.py                      # Package installation
└── .env                          # API keys (you create this)
```

---

## 6. Core Concepts

### Concept 1: State

State is the data structure that flows through all agents. Think of it as a shared document that each agent reads and updates.

**Location:** `tradingagents/agents/utils/agent_states.py`

```python
class AgentState(MessagesState):
    # Who and when
    company_of_interest: str  # e.g., "AAPL"
    trade_date: str           # e.g., "2024-05-10"

    # Analyst reports (populated by analyst agents)
    market_report: str        # Technical analysis
    sentiment_report: str     # Social sentiment
    news_report: str          # News summary
    fundamentals_report: str  # Financial statements

    # Research team output
    investment_debate_state: InvestDebateState  # Bull vs Bear history
    investment_plan: str      # Research manager's recommendation

    # Trader output
    trader_investment_plan: str

    # Risk team output
    risk_debate_state: RiskDebateState  # Risk debate history
    final_trade_decision: str  # FINAL DECISION
```

### Concept 2: Agents as Functions

Each agent is a function that:
1. Receives the current state
2. Does some processing (usually calling an LLM)
3. Returns a dictionary of state updates

```python
def create_market_analyst(llm):
    """Factory function that creates the market analyst."""

    def market_analyst(state: AgentState) -> dict:
        # 1. Read from state
        ticker = state["company_of_interest"]
        date = state["trade_date"]

        # 2. Do work (call LLM with tools)
        response = llm.invoke(...)

        # 3. Return state updates
        return {
            "market_report": response.content
        }

    return market_analyst
```

### Concept 3: Tools

Tools are Python functions that agents can call to get data. The LLM decides when to call them.

```python
from langchain_core.tools import tool

@tool
def get_stock_data(symbol: str, start_date: str, end_date: str) -> str:
    """
    Fetches OHLCV stock data for a given symbol.

    Args:
        symbol: Stock ticker (e.g., 'AAPL')
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format

    Returns:
        CSV formatted stock data
    """
    # The docstring is crucial - LLM reads it to understand the tool
    return route_to_vendor("get_stock_data", symbol, start_date, end_date)
```

### Concept 4: Vendor Routing

Data can come from multiple sources. The vendor system abstracts this:

```python
# Configuration says: use yfinance for stock data
config = {
    "data_vendors": {
        "core_stock_apis": "yfinance"
    }
}

# Tool calls route_to_vendor
result = route_to_vendor("get_stock_data", "AAPL", "2024-01-01", "2024-12-31")

# Under the hood:
# 1. Look up "get_stock_data" -> category "core_stock_apis"
# 2. Get vendor for category -> "yfinance"
# 3. Call yfinance implementation
# 4. If fails, try fallback vendors (alpha_vantage, local)
```

---

## 7. The Agent System

### Agent Categories

| Category | Agents | Purpose |
|----------|--------|---------|
| Analysts | Market, Social, News, Fundamentals | Gather and analyze data |
| Researchers | Bull, Bear | Debate investment merits |
| Managers | Research Manager, Risk Manager | Make decisions |
| Risk | Risky, Safe, Neutral | Assess risk from different angles |
| Trader | Trader | Create actionable plan |

### Anatomy of an Agent

Let's examine the Market Analyst as an example:

**File:** `tradingagents/agents/analysts/market_analyst.py`

```python
from langchain_core.messages import HumanMessage, SystemMessage

def create_market_analyst(llm):
    """Creates a market analyst agent."""

    # System prompt defines the agent's personality and capabilities
    system_prompt = """You are a Market Analyst specializing in technical analysis.
    You have access to tools to fetch stock data and indicators.
    Analyze the data and produce a comprehensive market report."""

    def market_analyst(state):
        # Get context from state
        ticker = state["company_of_interest"]
        date = state["trade_date"]

        # Create messages for LLM
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Analyze {ticker} as of {date}")
        ]

        # Invoke LLM (it may call tools automatically)
        response = llm.invoke(messages)

        # Return state update
        return {
            "market_report": response.content,
            "messages": [response]  # Keep message history for tool calls
        }

    return market_analyst
```

### The Debate Pattern

Bull and Bear researchers engage in structured debate:

```
Round 1:
  Bull: "AAPL shows strong momentum, RSI indicates uptrend..."
  Bear: "However, P/E ratio is elevated, suggesting overvaluation..."

Round 2:
  Bull: "Growth justifies premium valuation, revenue up 15%..."
  Bear: "Competitive pressure from Android increasing..."

After max_debate_rounds:
  Research Manager: "Considering both perspectives, I recommend HOLD..."
```

**Implementation:** The graph's conditional edges route back to continue debate until `count >= max_debate_rounds`.

---

## 8. The Data Layer

### Vendor Architecture

```
           ┌─────────────────────────────────────────┐
           │           interface.py                  │
           │  route_to_vendor("get_stock_data", ...) │
           └─────────────┬───────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│  y_finance.py │ │alpha_vantage.py│ │   local.py    │
│               │ │               │ │               │
│ get_YFin_data │ │ get_stock()   │ │ get_YFin_data │
│   _online()   │ │               │ │    ()         │
└───────────────┘ └───────────────┘ └───────────────┘
```

### Adding a New Data Vendor

**Step 1:** Create vendor file

```python
# tradingagents/dataflows/my_vendor.py

def get_stock_data_my_vendor(symbol: str, start_date: str, end_date: str) -> str:
    """
    Your implementation to fetch stock data.
    Must match the signature expected by the tool.
    """
    # Call your API, process data
    response = requests.get(f"https://my-api.com/stock/{symbol}")
    data = response.json()

    # Return as string (tools return strings)
    return format_as_csv(data)
```

**Step 2:** Register in interface.py

```python
# In VENDOR_METHODS dict
VENDOR_METHODS = {
    "get_stock_data": {
        "yfinance": get_YFin_data_online,
        "alpha_vantage": get_alpha_vantage_stock,
        "my_vendor": get_stock_data_my_vendor,  # Add here
        "local": get_YFin_data,
    },
    # ...
}
```

**Step 3:** Update config

```python
# In default_config.py or your config
config = {
    "data_vendors": {
        "core_stock_apis": "my_vendor"  # Use your vendor
    }
}
```

### Available Tools Reference

| Tool | Category | Parameters | Returns |
|------|----------|------------|---------|
| `get_stock_data` | core_stock_apis | symbol, start_date, end_date | OHLCV CSV |
| `get_indicators` | technical_indicators | symbol, indicator, curr_date, look_back_days | Indicator values |
| `get_fundamentals` | fundamental_data | ticker, curr_date | Company analysis |
| `get_balance_sheet` | fundamental_data | ticker, freq, curr_date | Balance sheet |
| `get_cashflow` | fundamental_data | ticker, freq, curr_date | Cash flow statement |
| `get_income_statement` | fundamental_data | ticker, freq, curr_date | Income statement |
| `get_news` | news_data | ticker, start_date, end_date | News articles |
| `get_global_news` | news_data | curr_date, look_back_days, limit | Global news |
| `get_insider_sentiment` | news_data | ticker, curr_date | Sentiment scores |
| `get_insider_transactions` | news_data | ticker, curr_date | Insider trades |

---

## 9. The Workflow Engine (LangGraph)

### Graph Structure

The workflow is defined as a directed graph:

```
                    ┌─────────────────────────────────────────────────┐
                    │                                                 │
START ──► Market ──► Social ──► News ──► Fundamentals                 │
          Analyst    Analyst    Analyst   Analyst                     │
                                            │                         │
                                            ▼                         │
                              ┌─────────────────────────┐             │
                              │     Bull Researcher     │◄────────────┤
                              └───────────┬─────────────┘             │
                                          │                           │
                                          ▼                           │
                              ┌─────────────────────────┐             │
                              │     Bear Researcher     │─────────────┘
                              └───────────┬─────────────┘   (loop until
                                          │                 max_rounds)
                                          ▼
                              ┌─────────────────────────┐
                              │    Research Manager     │
                              └───────────┬─────────────┘
                                          │
                                          ▼
                              ┌─────────────────────────┐
                              │        Trader           │
                              └───────────┬─────────────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    │                     │                     │
                    ▼                     ▼                     ▼
            ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
            │ Risky       │◄─────►│ Safe        │◄─────►│ Neutral     │
            │ Analyst     │       │ Analyst     │       │ Analyst     │
            └─────────────┘       └─────────────┘       └─────────────┘
                    │                     │                     │
                    └─────────────────────┼─────────────────────┘
                                          │ (loop until max_rounds)
                                          ▼
                              ┌─────────────────────────┐
                              │      Risk Judge         │
                              └───────────┬─────────────┘
                                          │
                                          ▼
                                         END
```

### How the Graph is Built

**File:** `tradingagents/graph/setup.py`

```python
def setup_graph(self, selected_analysts):
    # Create workflow
    workflow = StateGraph(AgentState)

    # Add analyst nodes dynamically based on selection
    for analyst_type in selected_analysts:
        workflow.add_node(f"{analyst_type} Analyst", analyst_nodes[analyst_type])
        workflow.add_node(f"tools_{analyst_type}", tool_nodes[analyst_type])

    # Add research and risk nodes
    workflow.add_node("Bull Researcher", bull_researcher_node)
    workflow.add_node("Bear Researcher", bear_researcher_node)
    # ... more nodes

    # Define edges (flow)
    workflow.add_edge(START, "Market Analyst")
    workflow.add_edge("Market Analyst", "Social Analyst")
    # ... more edges

    # Conditional edges for debate loops
    workflow.add_conditional_edges(
        "Bull Researcher",
        self.should_continue_debate,
        {
            "Bear Researcher": "Bear Researcher",
            "Research Manager": "Research Manager"
        }
    )

    return workflow.compile()
```

### Conditional Logic

**File:** `tradingagents/graph/conditional_logic.py`

```python
def should_continue_debate(self, state):
    """Determines whether to continue Bull/Bear debate."""
    debate_state = state["investment_debate_state"]
    count = debate_state.get("count", 0)

    if count >= self.max_debate_rounds:
        return "Research Manager"  # End debate

    # Alternate between Bull and Bear
    if "Bull" in str(state.get("sender", "")):
        return "Bear Researcher"
    else:
        return "Bull Researcher"
```

---

## 10. Memory and Learning System

### How Memory Works

The system uses ChromaDB to store past situations and recommendations. When making new decisions, it retrieves similar past situations for context.

**File:** `tradingagents/agents/utils/memory.py`

```python
class FinancialSituationMemory:
    def __init__(self, memory_id: str, db_path: str):
        # ChromaDB stores vectors (embeddings) of text
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection(memory_id)

    def add_situations(self, situations_and_advice: list):
        """Store (situation, recommendation) pairs."""
        for i, (situation, advice) in enumerate(situations_and_advice):
            self.collection.add(
                documents=[situation],
                metadatas=[{"advice": advice}],
                ids=[f"mem_{i}_{hash(situation)}"]
            )

    def get_memories(self, current_situation: str, n_matches: int = 3):
        """Retrieve similar past situations."""
        results = self.collection.query(
            query_texts=[current_situation],
            n_results=n_matches
        )
        return results
```

### Memory Usage in Agents

```python
def create_bull_researcher(llm, memory):
    def bull_researcher(state):
        current_situation = f"""
        Analyzing {state['company_of_interest']}
        Market: {state['market_report'][:500]}
        News: {state['news_report'][:500]}
        """

        # Retrieve similar past situations
        past = memory.get_memories(current_situation, n_matches=2)

        # Include in prompt
        context = "Past similar situations:\n"
        for doc, metadata in zip(past['documents'], past['metadatas']):
            context += f"- {doc}: {metadata['advice']}\n"

        # LLM considers past experience in response
        response = llm.invoke([
            SystemMessage(content=f"You are a bull researcher. {context}"),
            HumanMessage(content=current_situation)
        ])

        return {"investment_debate_state": {...}}

    return bull_researcher
```

### Learning from Outcomes

**File:** `tradingagents/graph/reflection.py`

```python
def reflect_and_remember(self, returns: float):
    """Called after trade to update memories based on outcome."""

    # If trade was profitable, reinforce the decision
    if returns > 0:
        situation = f"Decided to BUY {self.ticker}, market showed..."
        advice = f"Good decision, returned {returns}%"
    else:
        situation = f"Decided to BUY {self.ticker}, market showed..."
        advice = f"Poor decision, lost {abs(returns)}%. Consider more caution."

    # Update all agent memories
    self.bull_memory.add_situations([(situation, advice)])
    self.trader_memory.add_situations([(situation, advice)])
    # ...
```

---

## 11. Configuration System

### Configuration Hierarchy

```
DEFAULT_CONFIG (default_config.py)
       │
       ▼
config parameter to TradingAgentsGraph
       │
       ▼
CLI selections (override specific values)
```

### All Configuration Options

```python
DEFAULT_CONFIG = {
    # === LLM Configuration ===
    "llm_provider": "openai",    # "openai", "anthropic", "google"
    "deep_think_llm": "o4-mini", # For complex reasoning (Research/Risk managers)
    "quick_think_llm": "gpt-4o-mini",  # For faster tasks (Analysts)
    "backend_url": "https://api.openai.com/v1",  # Can use Ollama, OpenRouter

    # === Debate Configuration ===
    "max_debate_rounds": 1,       # Bull/Bear debate iterations
    "max_risk_discuss_rounds": 1, # Risk team debate iterations
    "max_recur_limit": 100,       # LangGraph recursion limit

    # === Data Vendor Configuration ===
    "data_vendors": {
        "core_stock_apis": "yfinance",       # Price data
        "technical_indicators": "yfinance",  # MACD, RSI, etc.
        "fundamental_data": "alpha_vantage", # Financial statements
        "news_data": "alpha_vantage",        # News articles
    },

    # === Tool-Level Overrides ===
    "tool_vendors": {
        # Uncomment to override specific tools:
        # "get_stock_data": "alpha_vantage",
        # "get_news": "google",
    },

    # === Paths ===
    "project_dir": "...",
    "results_dir": "./results",
    "data_cache_dir": "...",
}
```

### Using Custom Configuration

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# Copy and modify
config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "anthropic"
config["deep_think_llm"] = "claude-3-5-sonnet-20241022"
config["max_debate_rounds"] = 3  # More thorough debate

# Create graph with custom config
ta = TradingAgentsGraph(
    selected_analysts=["market", "fundamentals"],  # Only these two
    config=config,
    debug=True
)

# Run analysis
state, decision = ta.propagate("NVDA", "2024-12-01")
```

---

## 12. Adding New Features

### Example 1: Adding a New Analyst

Let's add a "Crypto Analyst" that analyzes cryptocurrency correlations.

**Step 1:** Create the agent file

```python
# tradingagents/agents/analysts/crypto_analyst.py

from langchain_core.messages import HumanMessage, SystemMessage

def create_crypto_analyst(llm):
    """Creates a crypto analyst that examines cryptocurrency market correlations."""

    system_prompt = """You are a Cryptocurrency Market Analyst.
    Your job is to analyze correlations between traditional stocks and cryptocurrencies.
    Consider Bitcoin and Ethereum trends when evaluating tech stocks.
    Use available tools to gather crypto market data."""

    def crypto_analyst(state):
        ticker = state["company_of_interest"]
        date = state["trade_date"]

        messages = state.get("messages", [])
        messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(
            content=f"Analyze crypto correlations for {ticker} as of {date}"
        ))

        response = llm.invoke(messages)

        return {
            "crypto_report": response.content,  # New state field
            "messages": [response]
        }

    return crypto_analyst
```

**Step 2:** Update state definition

```python
# tradingagents/agents/utils/agent_states.py

class AgentState(MessagesState):
    # ... existing fields ...
    crypto_report: Annotated[str, "Report from the Crypto Analyst"]  # Add this
```

**Step 3:** Register in __init__.py

```python
# tradingagents/agents/__init__.py

from .analysts.crypto_analyst import create_crypto_analyst
# Add to __all__ list
```

**Step 4:** Add to graph setup

```python
# tradingagents/graph/setup.py

if "crypto" in selected_analysts:
    analyst_nodes["crypto"] = create_crypto_analyst(self.quick_thinking_llm)
    # Add corresponding tool node if needed
```

### Example 2: Adding a New Tool

Let's add a tool to fetch cryptocurrency prices.

**Step 1:** Create tool definition

```python
# tradingagents/agents/utils/crypto_tools.py

from langchain_core.tools import tool
from tradingagents.dataflows.interface import route_to_vendor

@tool
def get_crypto_price(symbol: str, date: str) -> str:
    """
    Get cryptocurrency price data.

    Args:
        symbol: Crypto symbol (e.g., 'BTC', 'ETH')
        date: Date in YYYY-MM-DD format

    Returns:
        Price data as formatted string
    """
    return route_to_vendor("get_crypto_price", symbol, date)
```

**Step 2:** Create vendor implementation

```python
# tradingagents/dataflows/crypto_vendor.py

import requests

def get_crypto_price_impl(symbol: str, date: str) -> str:
    """Fetch crypto price from CoinGecko API."""
    url = f"https://api.coingecko.com/api/v3/coins/{symbol.lower()}/history"
    params = {"date": date.replace("-", "-")}

    response = requests.get(url, params=params)
    data = response.json()

    return f"{symbol} price on {date}: ${data['market_data']['current_price']['usd']}"
```

**Step 3:** Register in interface.py

```python
# tradingagents/dataflows/interface.py

from .crypto_vendor import get_crypto_price_impl

VENDOR_METHODS = {
    # ... existing methods ...
    "get_crypto_price": {
        "coingecko": get_crypto_price_impl,
    }
}

TOOLS_CATEGORIES["crypto_data"] = {
    "description": "Cryptocurrency market data",
    "tools": ["get_crypto_price"]
}
```

---

## 13. Testing and Debugging

### Running Tests

```bash
# Test data vendors
python test.py

# Test specific vendor
python -c "from tradingagents.dataflows.y_finance import get_YFin_data_online; print(get_YFin_data_online('AAPL', '2024-01-01', '2024-01-31'))"
```

### Debug Mode

Enable verbose logging:

```python
ta = TradingAgentsGraph(config=config, debug=True)
```

This prints:
- Each agent execution
- Tool calls and responses
- State updates

### Examining Output

After running analysis, check:

```
results/{TICKER}/{DATE}/
├── message_tool.log      # All messages and tool calls
├── reports/
│   ├── market_report.md
│   ├── sentiment_report.md
│   ├── news_report.md
│   ├── fundamentals_report.md
│   ├── investment_plan.md
│   ├── trader_investment_plan.md
│   └── final_trade_decision.md
```

### Common Debugging Techniques

**1. Inspect State:**
```python
state, decision = ta.propagate("AAPL", "2024-05-10")

# Check what each analyst produced
print(state["market_report"])
print(state["investment_debate_state"]["history"])
```

**2. Test Individual Agents:**
```python
from tradingagents.agents.analysts.market_analyst import create_market_analyst
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")
analyst = create_market_analyst(llm)

# Create minimal state
test_state = {
    "company_of_interest": "AAPL",
    "trade_date": "2024-05-10",
    "messages": []
}

result = analyst(test_state)
print(result["market_report"])
```

**3. Test Vendor Routing:**
```python
from tradingagents.dataflows.interface import route_to_vendor

# This shows which vendor is called
result = route_to_vendor("get_stock_data", "AAPL", "2024-01-01", "2024-01-31")
```

---

## 14. Common Patterns and Best Practices

### Pattern 1: Factory Functions for Agents

```python
# GOOD: Factory function with dependency injection
def create_market_analyst(llm, memory=None):
    def market_analyst(state):
        # Use injected llm and memory
        pass
    return market_analyst

# BAD: Global dependencies
llm = ChatOpenAI()  # Global!
def market_analyst(state):
    response = llm.invoke(...)  # Uses global
```

### Pattern 2: State Updates are Dictionaries

```python
# GOOD: Return only the fields you're updating
def my_agent(state):
    return {
        "my_report": "..."  # Only this field is updated
    }

# BAD: Returning full state (can cause issues)
def my_agent(state):
    state["my_report"] = "..."
    return state  # Don't do this
```

### Pattern 3: Tool Docstrings are Critical

```python
# GOOD: Detailed docstring helps LLM understand when to use tool
@tool
def get_indicators(symbol: str, indicator: str, curr_date: str) -> str:
    """
    Fetches technical indicators for a stock.

    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
        indicator: One of: 'macd', 'rsi', 'bollinger', 'atr', 'vwma'
        curr_date: Current date in YYYY-MM-DD format

    Returns:
        Technical indicator values with analysis
    """
    pass

# BAD: Minimal docstring
@tool
def get_indicators(symbol, indicator, date):
    """Get indicators."""  # LLM doesn't know what this does
    pass
```

### Pattern 4: Graceful Vendor Fallback

```python
# The interface.py handles this automatically, but for custom code:
def get_data_with_fallback(symbol):
    vendors = ["yfinance", "alpha_vantage", "local"]

    for vendor in vendors:
        try:
            return call_vendor(vendor, symbol)
        except Exception as e:
            print(f"Vendor {vendor} failed: {e}")
            continue

    raise RuntimeError("All vendors failed")
```

---

## 15. Troubleshooting Guide

### Error: "OPENAI_API_KEY not found"

**Cause:** Environment variable not set

**Solution:**
1. Create `.env` file in project root:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```
2. Or set in terminal:
   ```bash
   export OPENAI_API_KEY=sk-your-key-here  # Mac/Linux
   set OPENAI_API_KEY=sk-your-key-here     # Windows CMD
   ```

### Error: "UnicodeEncodeError: 'charmap' codec can't encode"

**Cause:** Windows default encoding can't handle special characters

**Solution:** Ensure all file operations use UTF-8:
```python
with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
```

### Error: "Alpha Vantage rate limit exceeded"

**Cause:** Free tier limited to 25 API calls per day

**Solution:**
1. Use yfinance as primary vendor:
   ```python
   config["data_vendors"]["fundamental_data"] = "yfinance"
   ```
2. Or get premium Alpha Vantage API key

### Error: "ChromaDB collection not found"

**Cause:** Corrupted or missing database

**Solution:** Delete and recreate:
```bash
rm -rf tradingagents/memory/chroma_db/
# Run again - databases will be recreated
```

### Error: "Graph recursion limit reached"

**Cause:** Too many debate rounds or infinite loop

**Solution:**
```python
config["max_recur_limit"] = 200  # Increase limit
config["max_debate_rounds"] = 2  # Or reduce debate rounds
```

### Error: "Module not found"

**Cause:** Virtual environment not activated or dependencies not installed

**Solution:**
```bash
# Activate venv
source .venv/Scripts/activate  # Windows Git Bash

# Reinstall dependencies
pip install -r requirements.txt
```

### Analysis Produces Empty Reports

**Cause:** LLM not calling tools or tools returning empty data

**Solution:**
1. Enable debug mode: `debug=True`
2. Check tool calls in `results/{TICKER}/{DATE}/message_tool.log`
3. Test tools individually:
   ```python
   from tradingagents.dataflows.interface import route_to_vendor
   result = route_to_vendor("get_stock_data", "AAPL", "2024-01-01", "2024-01-31")
   print(result)
   ```

---

## 16. Options Chain Data Module

The Options Chain Data module provides comprehensive options market analysis for trading decisions.

### Architecture Overview

```
tradingagents/
├── dataflows/
│   └── options_data.py         # Core options data fetching
└── agents/utils/
    └── options_tools.py        # LangChain tool wrappers
```

### Core Components

**File:** `tradingagents/dataflows/options_data.py`

```python
class OptionsDataProvider:
    """
    Fetches and processes options chain data using yfinance.

    Key methods:
    - get_options_chain(): Full chain with Greeks and IV
    - get_put_call_ratio(): Market sentiment indicator
    - get_max_pain(): Price where most options expire worthless
    - analyze_unusual_activity(): Volume spike detection
    """
```

### Data Structures

```python
# Options chain entry structure
{
    "strike": 150.0,
    "expiration": "2024-02-16",
    "type": "call",
    "lastPrice": 5.25,
    "bid": 5.20,
    "ask": 5.30,
    "volume": 1500,
    "openInterest": 5000,
    "impliedVolatility": 0.35,
    "inTheMoney": True,
    # Greeks (calculated)
    "delta": 0.65,
    "gamma": 0.03,
    "theta": -0.05,
    "vega": 0.12
}
```

### Tool Reference

| Tool | Parameters | Returns |
|------|------------|---------|
| `get_options_chain` | symbol, expiration_date | Full chain with Greeks |
| `get_put_call_ratio` | symbol | Ratio + interpretation |
| `get_max_pain` | symbol, expiration_date | Max pain price |
| `get_implied_volatility_surface` | symbol | IV across strikes/expirations |
| `analyze_unusual_activity` | symbol, threshold | Volume anomalies |

### Implementation Details

#### Greeks Calculation

The module calculates Greeks using the Black-Scholes model:

```python
def _calculate_greeks(self, option_data: dict, spot_price: float,
                      risk_free_rate: float = 0.05) -> dict:
    """
    Calculate option Greeks.

    Delta: Rate of change in option price vs underlying
    Gamma: Rate of change in delta
    Theta: Time decay per day
    Vega: Sensitivity to IV changes
    """
    # Black-Scholes implementation
    d1 = (np.log(spot_price / strike) +
          (risk_free_rate + 0.5 * iv**2) * time_to_exp) / (iv * np.sqrt(time_to_exp))
    d2 = d1 - iv * np.sqrt(time_to_exp)

    delta = norm.cdf(d1) if is_call else norm.cdf(d1) - 1
    gamma = norm.pdf(d1) / (spot_price * iv * np.sqrt(time_to_exp))
    # ... theta, vega calculations
```

#### Put/Call Ratio Analysis

```python
def get_put_call_ratio(self, symbol: str) -> dict:
    """
    Calculate and interpret put/call ratio.

    Returns:
        {
            "ratio": 0.85,
            "interpretation": "neutral",  # bullish < 0.7, bearish > 1.0
            "put_volume": 15000,
            "call_volume": 17647
        }
    """
```

### Extending the Options Module

#### Adding New Metrics

```python
# 1. Add calculation method to OptionsDataProvider
def get_skew_index(self, symbol: str, expiration: str) -> dict:
    """Calculate volatility skew across strikes."""
    chain = self._fetch_chain(symbol, expiration)
    # Calculate IV difference between OTM puts and calls
    return {"skew": skew_value, "interpretation": "..."}

# 2. Create tool wrapper in options_tools.py
@tool
def get_volatility_skew(symbol: str, expiration_date: str) -> str:
    """
    Get volatility skew for options analysis.

    Args:
        symbol: Stock ticker
        expiration_date: Option expiration date

    Returns:
        Skew analysis with interpretation
    """
    provider = OptionsDataProvider()
    return str(provider.get_skew_index(symbol, expiration_date))

# 3. Register tool with analyst agents
# In trading_graph.py, add to relevant ToolNode
```

#### Adding Alternative Data Sources

```python
# tradingagents/dataflows/options_vendor.py

def get_options_chain_cboe(symbol: str, expiration: str) -> dict:
    """CBOE implementation for options data."""
    # Your CBOE API implementation
    pass

# Register in interface.py
VENDOR_METHODS["get_options_chain"] = {
    "yfinance": get_options_chain_yfinance,
    "cboe": get_options_chain_cboe,  # Add new vendor
}
```

### Integration with Agents

Options tools are automatically bound to analyst agents:

```python
# In trading_graph.py create_tool_nodes()
options_tools = [
    get_options_chain,
    get_put_call_ratio,
    get_max_pain,
    analyze_unusual_activity,
]

self.tools["market_tools"].extend(options_tools)
```

---

## 17. Paper Trading System

The Paper Trading System provides a complete virtual trading environment for testing strategies without real capital.

### Architecture Overview

```
tradingagents/paper_trading/
├── __init__.py           # Module exports
├── portfolio.py          # Virtual portfolio management
├── order_executor.py     # Order execution simulation
├── market_simulator.py   # Price/fill simulation
├── position_tracker.py   # Position and P&L tracking
└── reporting.py          # Performance reports
```

### Class Hierarchy

```
PaperTradingEngine
    ├── VirtualPortfolio
    │   ├── positions: Dict[str, Position]
    │   ├── cash: float
    │   └── transaction_history: List[Transaction]
    │
    ├── OrderExecutor
    │   ├── pending_orders: List[Order]
    │   └── execution_model: ExecutionModel
    │
    └── MarketSimulator
        ├── slippage_model: SlippageModel
        └── fill_probability_model: FillModel
```

### Core Components

#### VirtualPortfolio

```python
class VirtualPortfolio:
    """
    Manages virtual positions and cash.

    Key methods:
    - buy(symbol, shares, price) -> Transaction
    - sell(symbol, shares, price) -> Transaction
    - get_total_value(current_prices) -> float
    - get_positions() -> Dict[str, Position]
    """

    def __init__(self, initial_cash: float = 100000.0):
        self.cash = initial_cash
        self.positions: Dict[str, Position] = {}
        self.transaction_history: List[Transaction] = []

    def buy(self, symbol: str, shares: int, price: float,
            commission: float = 0.0) -> Transaction:
        """
        Execute a buy order.

        Args:
            symbol: Stock ticker
            shares: Number of shares
            price: Execution price
            commission: Trading commission

        Returns:
            Transaction record

        Raises:
            InsufficientFundsError: If not enough cash
        """
        total_cost = (shares * price) + commission
        if total_cost > self.cash:
            raise InsufficientFundsError(f"Need ${total_cost}, have ${self.cash}")

        self.cash -= total_cost
        # Update position...
```

#### OrderExecutor

```python
class OrderExecutor:
    """
    Simulates order execution with realistic fills.

    Supports:
    - Market orders (immediate execution)
    - Limit orders (price-conditional)
    - Stop orders (triggered on price movement)
    - Stop-limit orders (combination)
    """

    class Order(TypedDict):
        symbol: str
        side: Literal["buy", "sell"]
        order_type: Literal["market", "limit", "stop", "stop_limit"]
        quantity: int
        limit_price: Optional[float]
        stop_price: Optional[float]
        time_in_force: Literal["day", "gtc", "ioc"]

    def submit_order(self, order: Order) -> str:
        """Submit order, returns order_id."""

    def check_fills(self, current_prices: Dict[str, float]) -> List[Fill]:
        """Check pending orders against current prices."""
```

#### MarketSimulator

```python
class MarketSimulator:
    """
    Simulates realistic market conditions.

    Features:
    - Slippage modeling (price impact)
    - Partial fills for large orders
    - Bid-ask spread simulation
    """

    def calculate_execution_price(
        self,
        symbol: str,
        side: str,
        quantity: int,
        order_type: str,
        market_price: float
    ) -> float:
        """
        Calculate realistic execution price with slippage.

        Slippage model: price_impact = base_slippage * sqrt(quantity / avg_volume)
        """
        avg_volume = self._get_avg_volume(symbol)
        base_slippage = 0.001  # 0.1% base

        impact = base_slippage * np.sqrt(quantity / avg_volume)

        if side == "buy":
            return market_price * (1 + impact)
        else:
            return market_price * (1 - impact)
```

### State Persistence

```python
class PortfolioPersistence:
    """Save and load portfolio state."""

    def save(self, portfolio: VirtualPortfolio, path: str):
        """Save portfolio to JSON file."""
        state = {
            "cash": portfolio.cash,
            "positions": {
                symbol: {
                    "shares": pos.shares,
                    "avg_cost": pos.avg_cost,
                    "realized_pnl": pos.realized_pnl
                }
                for symbol, pos in portfolio.positions.items()
            },
            "transactions": [t.to_dict() for t in portfolio.transaction_history]
        }
        with open(path, "w") as f:
            json.dump(state, f, indent=2)

    def load(self, path: str) -> VirtualPortfolio:
        """Load portfolio from JSON file."""
        with open(path) as f:
            state = json.load(f)
        # Reconstruct portfolio...
```

### Usage Examples

#### Basic Trading Session

```python
from tradingagents.paper_trading import PaperTradingEngine

# Initialize with $100k
engine = PaperTradingEngine(initial_cash=100000)

# Execute trades
engine.buy("AAPL", shares=100, price=150.00)
engine.buy("GOOGL", shares=50, price=140.00)

# Check portfolio
print(engine.get_portfolio_summary())
# Output:
# Cash: $78,000.00
# Positions:
#   AAPL: 100 shares @ $150.00 = $15,000.00
#   GOOGL: 50 shares @ $140.00 = $7,000.00
# Total Value: $100,000.00

# Later, sell with profit
engine.sell("AAPL", shares=50, price=160.00)
print(engine.get_realized_pnl())  # $500.00
```

#### Limit Orders

```python
# Place limit order
order_id = engine.submit_limit_order(
    symbol="NVDA",
    side="buy",
    quantity=25,
    limit_price=450.00,
    time_in_force="gtc"
)

# Simulate market update
engine.update_prices({"NVDA": 448.50})

# Check if order filled
fills = engine.check_pending_orders()
# Order fills at $448.50 (better than limit)
```

### Extending the System

#### Custom Slippage Model

```python
class VolumeWeightedSlippage(SlippageModel):
    """Custom slippage based on order size vs volume."""

    def calculate_slippage(self, symbol: str, quantity: int,
                          side: str, market_data: dict) -> float:
        volume = market_data["volume"]
        participation_rate = quantity / volume

        # Higher participation = more slippage
        if participation_rate < 0.01:
            return 0.0005  # 5 bps
        elif participation_rate < 0.05:
            return 0.001   # 10 bps
        else:
            return 0.002 + (participation_rate * 0.01)

# Use custom model
engine = PaperTradingEngine(
    slippage_model=VolumeWeightedSlippage()
)
```

#### Adding Options Trading

```python
class OptionsPortfolio(VirtualPortfolio):
    """Extended portfolio supporting options."""

    def buy_option(self, symbol: str, expiration: str, strike: float,
                   option_type: str, contracts: int, premium: float):
        """Buy options contracts."""
        total_cost = contracts * 100 * premium  # 100 shares per contract
        # Track option position...

    def exercise_option(self, position_id: str):
        """Exercise option position."""
        # Convert to stock position...
```

### Integration with TradingAgentsGraph

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.paper_trading import PaperTradingEngine

# Create paper trading engine
paper_engine = PaperTradingEngine(initial_cash=100000)

# Run analysis
ta = TradingAgentsGraph(config=config)
state, decision = ta.propagate("AAPL", "2024-05-10")

# Execute recommendation
if "BUY" in decision:
    # Parse quantity from decision
    shares = extract_shares(decision)
    current_price = get_current_price("AAPL")
    paper_engine.buy("AAPL", shares, current_price)

# Save state for next session
paper_engine.save_state("portfolio_2024_05_10.json")
```

---

## 18. Backtesting Engine

The Backtesting Engine enables historical performance evaluation of trading strategies.

### Architecture Overview

```
tradingagents/backtesting/
├── __init__.py           # Module exports
├── engine.py             # Core backtesting logic
├── data_loader.py        # Historical data management
├── metrics.py            # Performance calculations
├── strategy.py           # Strategy base classes
└── report.py             # Report generation
```

### Core Components

#### BacktestEngine

```python
class BacktestEngine:
    """
    Runs historical simulations of trading strategies.

    Workflow:
    1. Load historical data for date range
    2. Initialize virtual portfolio
    3. For each trading day:
       a. Run TradingAgents analysis
       b. Execute trading signals
       c. Update portfolio values
    4. Calculate performance metrics
    5. Generate report
    """

    def __init__(
        self,
        strategy: TradingStrategy,
        initial_capital: float = 100000,
        commission: float = 0.001,  # 0.1%
        slippage: float = 0.0005,   # 0.05%
    ):
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.results: Optional[BacktestResults] = None
```

#### Performance Metrics

```python
class PerformanceMetrics:
    """
    Calculate comprehensive performance statistics.

    Metrics calculated:
    - Total return (%)
    - Annualized return (%)
    - Sharpe ratio (risk-adjusted return)
    - Sortino ratio (downside risk-adjusted)
    - Maximum drawdown (%)
    - Calmar ratio (return / max drawdown)
    - Win rate (% profitable trades)
    - Profit factor (gross profit / gross loss)
    - Average trade duration
    """

    @staticmethod
    def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sharpe ratio.

        Formula: (mean_return - risk_free_rate) / std_return * sqrt(252)
        """
        excess_returns = returns - risk_free_rate / 252
        if returns.std() == 0:
            return 0.0
        return (excess_returns.mean() / returns.std()) * np.sqrt(252)

    @staticmethod
    def max_drawdown(equity_curve: pd.Series) -> float:
        """
        Calculate maximum drawdown.

        Formula: max((peak - trough) / peak)
        """
        rolling_max = equity_curve.expanding().max()
        drawdowns = (equity_curve - rolling_max) / rolling_max
        return abs(drawdowns.min())

    @staticmethod
    def sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sortino ratio (only penalizes downside volatility).
        """
        excess_returns = returns - risk_free_rate / 252
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std()
        if downside_std == 0:
            return 0.0
        return (excess_returns.mean() / downside_std) * np.sqrt(252)
```

#### BacktestResults

```python
@dataclass
class BacktestResults:
    """Container for backtest output."""

    # Time series data
    equity_curve: pd.Series
    daily_returns: pd.Series
    positions: pd.DataFrame
    trades: List[Trade]

    # Performance metrics
    total_return: float
    annualized_return: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    win_rate: float
    profit_factor: float
    total_trades: int

    # Period info
    start_date: str
    end_date: str
    trading_days: int
```

### Usage Examples

#### Basic Backtest

```python
from tradingagents.backtesting import quick_backtest

# Simple one-liner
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

#### Advanced Configuration

```python
from tradingagents.backtesting import BacktestEngine, BacktestConfig
from tradingagents.graph.trading_graph import TradingAgentsGraph

# Configure backtest
config = BacktestConfig(
    initial_capital=100000,
    commission=0.001,
    slippage=0.0005,
    position_sizing="fixed_fraction",  # or "fixed_shares", "volatility_scaled"
    position_size=0.1,  # 10% of portfolio per trade
    max_positions=5,
    stop_loss=0.05,     # 5% stop loss
    take_profit=0.15,   # 15% take profit
)

# Create strategy using TradingAgents
ta = TradingAgentsGraph(config=trading_config)

class TradingAgentsStrategy:
    def generate_signal(self, date: str, ticker: str) -> Signal:
        state, decision = ta.propagate(ticker, date)

        if "BUY" in decision:
            return Signal.BUY
        elif "SELL" in decision:
            return Signal.SELL
        return Signal.HOLD

# Run backtest
engine = BacktestEngine(
    strategy=TradingAgentsStrategy(),
    config=config
)

results = engine.run(
    tickers=["AAPL", "GOOGL", "MSFT"],
    start_date="2024-01-01",
    end_date="2024-06-30"
)

# Generate report
engine.generate_report(results, output_path="backtest_report.html")
```

#### Multi-Ticker Backtest

```python
# Backtest across multiple tickers
results = engine.run_multi_ticker(
    tickers=["AAPL", "GOOGL", "MSFT", "AMZN", "NVDA"],
    start_date="2024-01-01",
    end_date="2024-06-30",
    rebalance_frequency="monthly"  # or "weekly", "daily"
)

# Compare per-ticker performance
for ticker, ticker_results in results.per_ticker.items():
    print(f"{ticker}: {ticker_results.total_return:.2%}")
```

### Report Generation

```python
class BacktestReport:
    """Generate comprehensive backtest reports."""

    def generate_html(self, results: BacktestResults, path: str):
        """
        Generate interactive HTML report with:
        - Equity curve chart
        - Drawdown chart
        - Monthly returns heatmap
        - Trade log table
        - Performance summary
        """

    def generate_tearsheet(self, results: BacktestResults, path: str):
        """Generate PDF tearsheet (requires weasyprint)."""
```

### Extending the Engine

#### Custom Position Sizing

```python
class KellyPositionSizer(PositionSizer):
    """Kelly Criterion position sizing."""

    def calculate_size(self, signal: Signal, portfolio_value: float,
                      win_rate: float, avg_win: float, avg_loss: float) -> int:
        """
        Kelly formula: f* = W - (1-W)/R
        Where: W = win rate, R = win/loss ratio
        """
        if avg_loss == 0:
            return 0

        win_loss_ratio = avg_win / avg_loss
        kelly_fraction = win_rate - (1 - win_rate) / win_loss_ratio

        # Use half-Kelly for safety
        kelly_fraction = max(0, kelly_fraction * 0.5)

        position_value = portfolio_value * kelly_fraction
        return int(position_value / signal.price)

# Use custom sizer
engine = BacktestEngine(
    strategy=my_strategy,
    position_sizer=KellyPositionSizer()
)
```

#### Custom Metrics

```python
def calmar_ratio(returns: pd.Series, equity_curve: pd.Series) -> float:
    """Calmar ratio = annualized return / max drawdown."""
    ann_return = (1 + returns.sum()) ** (252 / len(returns)) - 1
    max_dd = PerformanceMetrics.max_drawdown(equity_curve)
    return ann_return / max_dd if max_dd > 0 else 0

# Add to results
results.calmar_ratio = calmar_ratio(results.daily_returns, results.equity_curve)
```

---

## 19. Custom Agent Builder

The Custom Agent Builder enables dynamic creation of specialized analysis agents without modifying core code.

### Architecture Overview

```
tradingagents/custom_agents/
├── __init__.py           # Module exports
├── registry.py           # Agent registration system
├── loader.py             # YAML/JSON loading
├── builder.py            # Agent construction
├── integration.py        # Graph integration
└── templates/            # Example templates
    ├── crypto_analyst.yaml
    ├── esg_analyst.yaml
    └── sector_analyst.yaml
```

### Core Components

#### AgentRegistry

```python
class AgentRegistry:
    """
    Singleton registry for custom agent definitions.

    Responsibilities:
    - Store agent configurations
    - Validate agent definitions
    - Provide lookup by name/category
    """

    _instance = None

    def __init__(self):
        self._agents: Dict[str, AgentDefinition] = {}

    @classmethod
    def get_instance(cls) -> "AgentRegistry":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register(
        self,
        name: str,
        role: str,
        system_prompt: str,
        tools: List[str],
        category: str = "analyst",
        output_field: str = None,
        config: Dict[str, Any] = None
    ) -> AgentDefinition:
        """Register a new agent definition."""
        definition = AgentDefinition(
            name=name,
            role=role,
            system_prompt=system_prompt,
            tools=tools,
            category=category,
            output_field=output_field or f"{name.lower().replace(' ', '_')}_report",
            config=config or {}
        )
        self._agents[name] = definition
        return definition
```

#### AgentDefinition

```python
@dataclass
class AgentDefinition:
    """Schema for custom agent configuration."""

    name: str                    # Display name
    role: str                    # Role description
    system_prompt: str           # LLM system prompt (supports {ticker} placeholder)
    tools: List[str]             # Tool names to bind
    category: str                # "analyst", "researcher", "manager"
    output_field: str            # State field to write to
    config: Dict[str, Any]       # Additional configuration
    description: str = ""        # Human-readable description
```

#### AgentLoader

```python
class AgentLoader:
    """Load agent definitions from YAML/JSON files."""

    def load_file(self, filepath: Union[str, Path]) -> AgentDefinition:
        """
        Load agent from YAML file.

        Expected format:
        ```yaml
        name: "Crypto Analyst"
        role: "Cryptocurrency Market Analyst"
        category: "analyst"
        description: "Analyzes crypto market correlations"

        system_prompt: |
          You are a Cryptocurrency Analyst for {ticker}.
          Analyze crypto exposure and correlations.

        tools:
          - get_news
          - get_fundamentals
          - get_stock_data

        output_field: crypto_report

        config:
          temperature: 0.3
          crypto_assets_tracked:
            - bitcoin
            - ethereum
        ```
        """
        with open(filepath, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return self._parse_definition(data)

    def load_directory(self, directory: Union[str, Path]) -> List[AgentDefinition]:
        """Load all .yaml files from directory."""
        definitions = []
        for file in Path(directory).glob("*.yaml"):
            definitions.append(self.load_file(file))
        return definitions
```

#### AgentBuilder

```python
class AgentBuilder:
    """Construct runnable agents from definitions."""

    def __init__(self, llm, memory=None):
        self.llm = llm
        self.memory = memory
        self.tool_registry = self._build_tool_registry()

    def build(self, name: str) -> Callable[[AgentState], dict]:
        """
        Build agent function from registered definition.

        Returns:
            Function that takes AgentState and returns state updates
        """
        registry = AgentRegistry.get_instance()
        definition = registry.get(name)

        # Resolve tools
        tools = [self.tool_registry[t] for t in definition.tools]

        # Bind tools to LLM
        llm_with_tools = self.llm.bind_tools(tools)

        def agent_func(state: AgentState) -> dict:
            ticker = state["company_of_interest"]

            # Format prompt with ticker
            prompt = definition.system_prompt.format(ticker=ticker)

            messages = [
                SystemMessage(content=prompt),
                HumanMessage(content=f"Analyze {ticker}")
            ]

            response = llm_with_tools.invoke(messages)

            return {
                definition.output_field: response.content,
                "messages": [response]
            }

        return agent_func

    def _build_tool_registry(self) -> Dict[str, Callable]:
        """Map tool names to actual tool functions."""
        from tradingagents.agents.utils import market_tools, news_tools

        return {
            "get_news": news_tools.get_news,
            "get_stock_data": market_tools.get_stock_data,
            "get_fundamentals": market_tools.get_fundamentals,
            "get_indicators": market_tools.get_indicators,
            # ... more tools
        }
```

### YAML Schema Reference

```yaml
# Required fields
name: "Agent Display Name"      # Unique identifier
role: "Role Description"        # Shown in agent output
system_prompt: |                # LLM instructions
  Your detailed prompt here.
  Use {ticker} placeholder.

# Optional fields
category: "analyst"             # analyst, researcher, manager, risk
description: "Human description"
output_field: "report_field"    # Defaults to snake_case of name

tools:                          # Available tools
  - get_news
  - get_fundamentals
  - get_stock_data
  - get_indicators
  - get_balance_sheet
  - get_cashflow
  - get_income_statement
  - get_insider_sentiment
  - get_global_news

config:                         # Agent-specific settings
  temperature: 0.3              # LLM temperature
  max_tokens: 2000              # Response limit
  custom_key: "value"           # Arbitrary config
```

### Usage Examples

#### Method 1: YAML File

```yaml
# my_analyst.yaml
name: "ESG Analyst"
role: "Environmental, Social, Governance Analyst"
category: "analyst"
description: "Analyzes company ESG factors"

system_prompt: |
  You are an ESG (Environmental, Social, Governance) Analyst.

  For {ticker}, analyze:
  1. Environmental impact and initiatives
  2. Social responsibility programs
  3. Corporate governance quality
  4. ESG ratings from major providers
  5. Sustainability reporting quality

  Provide an ESG score and investment implications.

tools:
  - get_news
  - get_fundamentals

output_field: esg_report
```

```python
from tradingagents.custom_agents import load_agents_from_file, build_custom_agent

# Load definition
load_agents_from_file("my_analyst.yaml")

# Build and use
agent = build_custom_agent("ESG Analyst", llm)
result = agent(state)
print(result["esg_report"])
```

#### Method 2: Programmatic Registration

```python
from tradingagents.custom_agents import register_agent, build_custom_agent

# Register directly in code
register_agent(
    name="Sector Rotation Analyst",
    role="Sector Specialist",
    system_prompt="""You analyze sector rotation patterns for {ticker}.

    Examine:
    - Current sector positioning
    - Sector momentum indicators
    - Economic cycle phase
    - Relative strength vs other sectors

    Recommend sector allocation adjustments.""",
    tools=["get_news", "get_stock_data", "get_indicators"],
    category="analyst"
)

# Build and use
agent = build_custom_agent("Sector Rotation Analyst", llm)
```

#### Method 3: Quick One-Liner

```python
from tradingagents.custom_agents import create_custom_analyst

# Create agent in one call
agent = create_custom_analyst(
    name="Momentum Analyst",
    role="Technical Momentum Specialist",
    system_prompt="Analyze momentum indicators for {ticker}...",
    llm=my_llm,
    tools=["get_stock_data", "get_indicators"]
)

result = agent(state)
```

### Integration with TradingAgentsGraph

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.custom_agents import CustomAgentIntegration

# Load custom agents
integration = CustomAgentIntegration()
integration.load_from_directory("./my_custom_agents/")

# Alternative: register programmatically
integration.register_programmatic(
    name="AI Exposure Analyst",
    role="AI/ML Technology Analyst",
    system_prompt="Analyze {ticker}'s AI and machine learning initiatives...",
    tools=["get_news", "get_fundamentals"]
)

# Create graph with custom agents
ta = TradingAgentsGraph(config=config)
integration.inject_into_graph(ta)

# Run analysis - custom agents automatically included
state, decision = ta.propagate("NVDA", "2024-05-10")

# Access custom reports
custom_reports = integration.get_custom_reports(state)
print(custom_reports["AI Exposure Analyst"])
```

### Extending the Builder

#### Adding Custom Tool Categories

```python
# Register new tools for custom agents
from tradingagents.custom_agents.builder import AgentBuilder

class ExtendedAgentBuilder(AgentBuilder):
    def _build_tool_registry(self) -> Dict[str, Callable]:
        registry = super()._build_tool_registry()

        # Add custom tools
        registry["get_crypto_data"] = my_crypto_tool
        registry["get_alternative_data"] = my_alt_data_tool

        return registry
```

#### Custom Agent Categories

```python
# Support new agent categories beyond analyst/researcher/manager

class CustomAgentNode:
    """Wrapper for custom agent in LangGraph."""

    VALID_CATEGORIES = ["analyst", "researcher", "manager", "risk", "specialist"]

    def __init__(self, definition: AgentDefinition, llm):
        if definition.category not in self.VALID_CATEGORIES:
            raise ValueError(f"Invalid category: {definition.category}")

        self.definition = definition
        self.agent_func = AgentBuilder(llm).build(definition.name)

    def __call__(self, state: AgentState) -> dict:
        return self.agent_func(state)
```

### Template Library

The `templates/` directory contains ready-to-use agent definitions:

| Template | Description | Tools |
|----------|-------------|-------|
| `crypto_analyst.yaml` | Cryptocurrency exposure analysis | news, fundamentals, stock_data |
| `esg_analyst.yaml` | ESG factor analysis | news, fundamentals |
| `sector_analyst.yaml` | Sector rotation analysis | news, stock_data, indicators |
| `macro_analyst.yaml` | Macroeconomic analysis | global_news, fundamentals |
| `quant_analyst.yaml` | Quantitative factor analysis | stock_data, indicators |

```python
# Load all templates
from tradingagents.custom_agents import load_agents_from_directory

load_agents_from_directory("tradingagents/custom_agents/templates/")
```

---

## Appendix: Glossary

| Term | Definition |
|------|------------|
| **Agent** | An LLM-powered component with a specific role and capabilities |
| **LLM** | Large Language Model (e.g., GPT-4, Claude) |
| **Tool** | A function that an agent can call to get data or perform actions |
| **State** | The shared data structure passed between agents |
| **Graph** | The workflow structure defining agent execution order |
| **Node** | A single step in the graph (usually an agent) |
| **Edge** | A connection between nodes defining flow |
| **Conditional Edge** | An edge that routes based on state values |
| **Vector Database** | Database that stores and retrieves by semantic similarity |
| **Embedding** | Numerical representation of text for similarity comparison |
| **Vendor** | A data provider implementation (yfinance, Alpha Vantage, etc.) |

---

**Document Version:** 2.0
**Last Updated:** January 2025

---

*This guide covers all TradingAgents features including Options Chain Data, Paper Trading, Backtesting Engine, and Custom Agent Builder.*

---

## Acknowledgements

This project was made possible by the generous contributions of:

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - This project was inspired by the excellent YouTube video ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg), which demonstrated the exciting potential of multi-agent AI systems for financial analysis.

- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - The foundational multi-agent LLM trading framework created by Yijia Xiao, Edward Sun, Di Luo, and Wei Wang at [Tauric Research](https://tauric.ai/).

- **[Claude Code](https://claude.ai/code) & Claude Opus 4.5** by [Anthropic](https://www.anthropic.com/) - All code enhancements and documentation in this extended version were generated with the assistance of Claude Code powered by the Opus 4.5 model.
