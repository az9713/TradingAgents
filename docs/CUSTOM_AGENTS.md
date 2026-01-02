# Custom Agent Builder Guide

> **Note:** This documentation is for an enhanced fork of the original [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) framework. Custom Agent Builder is one of the extended features added to this fork.

A comprehensive guide to creating and deploying custom analysis agents in TradingAgents.

---

## Overview

The Custom Agent Builder enables you to create specialized analysts without modifying the core TradingAgents code. Define agents in YAML or Python, and seamlessly integrate them into the analysis pipeline.

**Key Benefits:**
- **No Code Changes** - Add agents via YAML configuration
- **Domain Expertise** - Create analysts for specific sectors or strategies
- **Tool Flexibility** - Use any combination of available tools
- **Easy Sharing** - Share agent definitions as simple files

---

## Quick Start

### Method 1: YAML Definition (Recommended)

Create a file `esg_analyst.yaml`:

```yaml
name: "ESG Analyst"
role: "Environmental, Social, Governance Specialist"
category: "analyst"
description: "Evaluates companies on ESG factors"

system_prompt: |
  You are an ESG (Environmental, Social, Governance) Analyst
  specializing in sustainable investing for {ticker}.

  Analyze:
  1. Environmental: Carbon footprint, renewable energy usage
  2. Social: Labor practices, community impact, diversity
  3. Governance: Board composition, executive pay, transparency

  Provide:
  - ESG Score (1-10)
  - Key strengths and weaknesses
  - Investment implications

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
load_agents_from_file("esg_analyst.yaml")
llm = ChatOpenAI(model="gpt-4o-mini")
agent = build_custom_agent("ESG Analyst", llm)

# Run analysis
state = {"company_of_interest": "AAPL", "trade_date": "2024-05-10"}
result = agent(state)
print(result["esg_report"])
```

### Method 2: Programmatic Registration

```python
from tradingagents.custom_agents import register_agent, build_custom_agent

register_agent(
    name="Dividend Analyst",
    role="Income Investment Specialist",
    system_prompt="""Analyze {ticker} for dividend investing:
    - Current dividend yield
    - Payout ratio and sustainability
    - Dividend growth history
    - Free cash flow coverage""",
    tools=["get_fundamentals", "get_news"],
    category="analyst"
)

agent = build_custom_agent("Dividend Analyst", llm)
```

### Method 3: One-Line Creation

```python
from tradingagents.custom_agents import create_custom_analyst

agent = create_custom_analyst(
    name="Momentum Analyst",
    role="Technical Momentum Specialist",
    system_prompt="Analyze momentum indicators for {ticker}...",
    llm=my_llm,
    tools=["get_stock_data", "get_indicators"]
)

result = agent(state)
```

---

## YAML Schema

### Complete Schema Reference

```yaml
# Required fields
name: "Agent Name"                    # Unique identifier (string)
role: "Role Description"              # Shown in output (string)
system_prompt: |                      # LLM instructions (string)
  Your detailed instructions here.
  Use {ticker} for the stock symbol.
  Use {trade_date} for the analysis date.

# Optional fields
category: "analyst"                   # "analyst", "researcher", "manager", "risk"
description: "Human-readable desc"    # For documentation
output_field: "report_name"           # State field to write to (default: snake_case of name)

tools:                                # List of tool names
  - get_news
  - get_fundamentals
  - get_stock_data
  - get_indicators
  - get_balance_sheet
  - get_cashflow
  - get_income_statement
  - get_insider_sentiment
  - get_insider_transactions
  - get_global_news
  - get_options_chain
  - get_put_call_ratio
  - get_max_pain
  - analyze_unusual_activity

config:                               # Agent-specific settings
  temperature: 0.3                    # LLM temperature (0.0-1.0)
  max_tokens: 2000                    # Response length limit
  custom_key: "value"                 # Any additional config
```

### Placeholder Variables

| Placeholder | Value | Description |
|-------------|-------|-------------|
| `{ticker}` | Stock symbol | e.g., "AAPL" |
| `{trade_date}` | Analysis date | e.g., "2024-05-10" |

---

## Available Tools

### Market Data Tools

| Tool | Description | Returns |
|------|-------------|---------|
| `get_stock_data` | OHLCV price data | Historical prices |
| `get_indicators` | Technical indicators | MACD, RSI, etc. |

### Fundamental Tools

| Tool | Description | Returns |
|------|-------------|---------|
| `get_fundamentals` | Company overview | Financial metrics |
| `get_balance_sheet` | Balance sheet | Assets, liabilities |
| `get_cashflow` | Cash flow statement | Operating cash flow |
| `get_income_statement` | Income statement | Revenue, earnings |

### News & Sentiment Tools

| Tool | Description | Returns |
|------|-------------|---------|
| `get_news` | Company news | Recent articles |
| `get_global_news` | Market news | Macro headlines |
| `get_insider_sentiment` | Insider sentiment | Buy/sell signals |
| `get_insider_transactions` | Insider trades | Recent transactions |

### Options Tools

| Tool | Description | Returns |
|------|-------------|---------|
| `get_options_chain` | Options data | Chain with Greeks |
| `get_put_call_ratio` | Sentiment indicator | Ratio + interpretation |
| `get_max_pain` | Max pain price | Expiration target |
| `analyze_unusual_activity` | Volume anomalies | Unusual trades |

---

## Agent Categories

### Analyst Agents

For data gathering and analysis:

```yaml
category: "analyst"
```

Analysts run first, gathering information for other agents.

### Researcher Agents

For building investment cases:

```yaml
category: "researcher"
```

Researchers debate investment merits after analysts report.

### Manager Agents

For decision-making:

```yaml
category: "manager"
```

Managers synthesize research into recommendations.

### Risk Agents

For risk assessment:

```yaml
category: "risk"
```

Risk agents evaluate and modify recommendations.

---

## Example Agents

### 1. Crypto Exposure Analyst

```yaml
name: "Crypto Exposure Analyst"
role: "Cryptocurrency and Blockchain Analyst"
category: "analyst"
description: "Analyzes company exposure to cryptocurrency and blockchain"

system_prompt: |
  You are a Cryptocurrency and Blockchain Analyst for {ticker}.

  Analyze:
  1. Direct crypto holdings (Bitcoin, Ethereum on balance sheet)
  2. Mining operations or crypto services
  3. Blockchain technology initiatives
  4. Regulatory exposure and compliance
  5. Stock price correlation with Bitcoin

  Provide:
  - Crypto exposure rating (None/Low/Medium/High/Very High)
  - Key crypto-related revenue drivers
  - Major risks from crypto exposure
  - Impact on investment thesis

tools:
  - get_news
  - get_fundamentals
  - get_stock_data

output_field: crypto_exposure_report

config:
  temperature: 0.3
  crypto_assets_tracked:
    - bitcoin
    - ethereum
    - stablecoins
```

### 2. ESG Analyst

```yaml
name: "ESG Analyst"
role: "Environmental, Social, Governance Specialist"
category: "analyst"
description: "Comprehensive ESG analysis for sustainable investing"

system_prompt: |
  You are an ESG Analyst evaluating {ticker} for sustainable investing.

  ENVIRONMENTAL:
  - Carbon emissions and climate commitments
  - Energy efficiency and renewable usage
  - Waste management and recycling
  - Environmental controversies

  SOCIAL:
  - Employee relations and diversity
  - Supply chain labor practices
  - Community impact
  - Product safety

  GOVERNANCE:
  - Board independence and diversity
  - Executive compensation alignment
  - Shareholder rights
  - Transparency and disclosure

  Provide:
  - Overall ESG Score (1-10)
  - Individual E, S, G scores
  - Key strengths and weaknesses
  - ESG-related risks
  - Comparison to sector peers

tools:
  - get_news
  - get_fundamentals

output_field: esg_report
```

### 3. Sector Rotation Analyst

```yaml
name: "Sector Rotation Analyst"
role: "Economic Cycle and Sector Specialist"
category: "analyst"
description: "Analyzes sector positioning based on economic cycles"

system_prompt: |
  You are a Sector Rotation Analyst evaluating {ticker}'s
  sector positioning in the current economic cycle.

  Analyze:
  1. Current economic cycle phase (early, mid, late, recession)
  2. Sector performance in current phase
  3. {ticker}'s positioning within sector
  4. Relative strength vs other sectors
  5. Leading indicators for sector rotation

  Consider:
  - Interest rate environment
  - Yield curve shape
  - PMI and economic data
  - Sector fund flows

  Provide:
  - Economic cycle assessment
  - Sector attractiveness rating
  - Relative positioning recommendation
  - Key rotation signals to watch

tools:
  - get_news
  - get_stock_data
  - get_indicators
  - get_global_news

output_field: sector_rotation_report
```

### 4. Options Flow Analyst

```yaml
name: "Options Flow Analyst"
role: "Derivatives Market Specialist"
category: "analyst"
description: "Analyzes options market for trading signals"

system_prompt: |
  You are an Options Flow Analyst specializing in
  derivatives market analysis for {ticker}.

  Analyze:
  1. Put/Call Ratio
     - Current reading and historical context
     - Sentiment interpretation
     - Contrarian signals

  2. Unusual Options Activity
     - Large volume trades
     - Block trades analysis
     - Smart money positioning

  3. Implied Volatility
     - Current IV vs historical
     - IV percentile ranking
     - Expected move calculation

  4. Max Pain Analysis
     - Current max pain level
     - Distance from current price
     - Expiration dynamics

  5. Open Interest Analysis
     - Key support/resistance levels
     - Changes in positioning

  Provide:
  - Options sentiment summary (Bullish/Neutral/Bearish)
  - Key signals from unusual activity
  - Short-term price targets from options
  - Risk assessment from derivatives

tools:
  - get_options_chain
  - get_put_call_ratio
  - get_max_pain
  - analyze_unusual_activity

output_field: options_flow_report
```

### 5. Dividend Growth Analyst

```yaml
name: "Dividend Growth Analyst"
role: "Income and Dividend Specialist"
category: "analyst"
description: "Analyzes dividend sustainability and growth"

system_prompt: |
  You are a Dividend Growth Analyst evaluating {ticker}
  for income-focused investors.

  Analyze:
  1. Current Dividend Metrics
     - Yield vs sector average
     - Payout ratio
     - Dividend coverage ratio

  2. Dividend History
     - Years of consecutive increases
     - 5-year dividend growth rate
     - Historical payout ratio trend

  3. Sustainability Analysis
     - Free cash flow coverage
     - Debt levels and interest coverage
     - Earnings stability

  4. Growth Potential
     - Room for payout increases
     - Business growth outlook
     - Management dividend policy

  Provide:
  - Dividend Safety Score (1-10)
  - Expected dividend growth rate
  - Income investment recommendation
  - Key risks to dividend

tools:
  - get_fundamentals
  - get_balance_sheet
  - get_cashflow
  - get_income_statement
  - get_news

output_field: dividend_report
```

---

## Integration with TradingAgentsGraph

### Loading Custom Agents

```python
from tradingagents.custom_agents import CustomAgentIntegration

# Create integration instance
integration = CustomAgentIntegration()

# Load from directory
integration.load_from_directory("./my_custom_agents/")

# Or load individual files
integration.load_from_file("esg_analyst.yaml")
integration.load_from_file("crypto_analyst.yaml")
```

### Injecting into Graph

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

# Create graph
ta = TradingAgentsGraph(config=config)

# Inject custom agents
integration.inject_into_graph(ta)

# Run analysis - custom agents included automatically
state, decision = ta.propagate("AAPL", "2024-05-10")

# Access custom reports
custom_reports = integration.get_custom_reports(state)
print(custom_reports["ESG Analyst"])
print(custom_reports["Crypto Exposure Analyst"])
```

### Running Standalone

```python
# Run custom agents independently
from tradingagents.custom_agents import build_custom_agent

# Build agent
agent = build_custom_agent("ESG Analyst", llm)

# Create minimal state
state = {
    "company_of_interest": "AAPL",
    "trade_date": "2024-05-10",
    "messages": []
}

# Run analysis
result = agent(state)
print(result["esg_report"])
```

---

## Advanced Usage

### Multiple Agent Workflow

```python
from tradingagents.custom_agents import (
    load_agents_from_directory,
    build_custom_agent,
    list_agents
)

# Load all agents
load_agents_from_directory("./analysts/")

# Build all agents
agents = {}
for name in list_agents():
    agents[name] = build_custom_agent(name, llm)

# Run pipeline
state = {"company_of_interest": "NVDA", "trade_date": "2024-05-10", "messages": []}

for name, agent in agents.items():
    print(f"Running {name}...")
    result = agent(state)
    state.update(result)
    print(f"  Report saved to: {agent.output_field}")

# All reports now in state
print("\n=== Combined Analysis ===")
for name in agents:
    output_field = f"{name.lower().replace(' ', '_')}_report"
    if output_field in state:
        print(f"\n{name}:")
        print(state[output_field][:500] + "...")
```

### Custom Tool Binding

```python
from tradingagents.custom_agents.builder import AgentBuilder

class ExtendedBuilder(AgentBuilder):
    def _build_tool_registry(self):
        # Get default tools
        registry = super()._build_tool_registry()

        # Add custom tools
        from my_tools import custom_api_tool, my_analysis_tool
        registry["custom_api"] = custom_api_tool
        registry["my_analysis"] = my_analysis_tool

        return registry

# Use extended builder
builder = ExtendedBuilder(llm=my_llm)
agent = builder.build("My Agent")
```

### Agent Chaining

```python
def chain_agents(state, agent_names, llm):
    """Run agents in sequence, each building on previous."""
    for name in agent_names:
        agent = build_custom_agent(name, llm)
        result = agent(state)
        state.update(result)
    return state

# Analysis chain
state = {"company_of_interest": "TSLA", "trade_date": "2024-05-10"}
state = chain_agents(
    state,
    ["ESG Analyst", "Crypto Exposure Analyst", "Sector Rotation Analyst"],
    llm
)
```

---

## Sharing and Collaboration

### Template Library

Store reusable templates in `tradingagents/custom_agents/templates/`:

```
templates/
├── crypto_analyst.yaml
├── esg_analyst.yaml
├── dividend_analyst.yaml
├── sector_rotation.yaml
├── options_flow.yaml
└── macro_analyst.yaml
```

Load all templates:

```python
from tradingagents.custom_agents import load_agents_from_directory

load_agents_from_directory("tradingagents/custom_agents/templates/")
```

### Exporting Agent Definitions

```python
from tradingagents.custom_agents import get_registry

registry = get_registry()
definition = registry.get("ESG Analyst")

# Export to YAML
import yaml
with open("exported_agent.yaml", "w") as f:
    yaml.dump(definition.to_dict(), f)
```

---

## Best Practices

### 1. Clear System Prompts

```yaml
# Good: Specific and structured
system_prompt: |
  You are an ESG Analyst for {ticker}.

  Analyze these specific areas:
  1. Environmental impact...
  2. Social responsibility...
  3. Governance quality...

  Provide these specific outputs:
  - ESG Score (1-10)
  - Key findings
  - Investment implications

# Bad: Vague and unstructured
system_prompt: |
  Analyze ESG stuff for {ticker}.
  Tell me what you find.
```

### 2. Appropriate Tool Selection

```yaml
# Good: Relevant tools only
tools:
  - get_news          # For ESG news
  - get_fundamentals  # For governance metrics

# Bad: Every tool available
tools:
  - get_stock_data
  - get_indicators
  - get_options_chain
  - get_news
  # ... too many irrelevant tools
```

### 3. Meaningful Output Fields

```yaml
# Good: Descriptive field name
output_field: esg_comprehensive_report

# Bad: Generic name
output_field: report
```

### 4. Reasonable Temperature

```yaml
config:
  temperature: 0.3  # Lower for analytical tasks
  # Use 0.5-0.7 for creative tasks
```

---

## Troubleshooting

### Agent Not Found

```python
# Check if agent is registered
from tradingagents.custom_agents import list_agents
print(list_agents())

# Reload if needed
load_agents_from_file("my_agent.yaml")
```

### Tool Not Available

```python
# List available tools
from tradingagents.custom_agents.builder import AgentBuilder
builder = AgentBuilder(llm)
print(builder.tool_registry.keys())
```

### Invalid YAML

```python
# Validate YAML before loading
import yaml
with open("agent.yaml") as f:
    try:
        data = yaml.safe_load(f)
        print("YAML is valid")
    except yaml.YAMLError as e:
        print(f"YAML error: {e}")
```

### Missing Placeholders

```python
# Ensure {ticker} is in system_prompt
if "{ticker}" not in system_prompt:
    print("Warning: No {ticker} placeholder found")
```

---

## API Reference

### Module Exports

```python
from tradingagents.custom_agents import (
    # Registry
    AgentRegistry,
    AgentDefinition,
    get_registry,
    register_agent,
    get_agent,
    list_agents,

    # Loader
    AgentLoader,
    AgentConfigError,
    load_agents_from_file,
    load_agents_from_directory,
    load_agent_from_string,

    # Builder
    AgentBuilder,
    CustomAgentNode,
    build_custom_agent,
    build_all_custom_agents,
    create_custom_analyst,

    # Integration
    CustomAgentIntegration,
    get_integration,
    create_quick_custom_agent,
)
```

### Key Functions

```python
def register_agent(
    name: str,
    role: str,
    system_prompt: str,
    tools: List[str] = None,
    category: str = "analyst",
    output_field: str = None,
    config: Dict[str, Any] = None
) -> AgentDefinition

def build_custom_agent(
    name: str,
    llm,
    memory = None
) -> Callable[[AgentState], dict]

def create_custom_analyst(
    name: str,
    role: str,
    system_prompt: str,
    llm,
    tools: List[str] = None
) -> Callable[[AgentState], dict]

def load_agents_from_file(filepath: str) -> AgentDefinition

def load_agents_from_directory(directory: str) -> List[AgentDefinition]
```

---

*Custom agents are for educational purposes. Always validate agent outputs and do your own research before making investment decisions.*

---

## Acknowledgements

- **[Better Stack](https://www.youtube.com/@BetterStackDev)** - Inspired by ["I Let AI Argue About a Stock"](https://www.youtube.com/watch?v=ce3_LzVm2Jg)
- **[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)** - Original multi-agent trading framework
- **[Claude Code](https://claude.ai/code) & Opus 4.5** - AI-generated code and documentation
