# TradingAgents Developer Guide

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

**Document Version:** 1.0
**Last Updated:** January 2025
