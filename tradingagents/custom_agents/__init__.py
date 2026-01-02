"""Custom Agent Builder Module.

Provides tools for creating and managing custom agents dynamically.

Example Usage:
    ```python
    from tradingagents.custom_agents import (
        load_agents_from_file,
        build_custom_agent,
        register_agent,
    )

    # Option 1: Load from YAML file
    load_agents_from_file("my_analyst.yaml")
    agent = build_custom_agent("My Analyst", llm)

    # Option 2: Register programmatically
    register_agent(
        name="ESG Analyst",
        role="Environmental, Social, Governance Analyst",
        system_prompt="You analyze companies for ESG compliance...",
        tools=["get_news", "get_fundamentals"],
        category="analyst",
    )
    agent = build_custom_agent("ESG Analyst", llm)

    # Option 3: Quick one-liner
    from tradingagents.custom_agents import create_custom_analyst
    agent = create_custom_analyst(
        name="Sector Analyst",
        role="Industry Sector Specialist",
        system_prompt="Analyze sector trends...",
        llm=my_llm,
    )
    ```
"""

from .registry import (
    AgentRegistry,
    AgentDefinition,
    get_registry,
    register_agent,
    get_agent,
    list_agents,
)

from .loader import (
    AgentLoader,
    AgentConfigError,
    load_agents_from_file,
    load_agents_from_directory,
    load_agent_from_string,
)

from .builder import (
    AgentBuilder,
    CustomAgentNode,
    build_custom_agent,
    build_all_custom_agents,
    create_custom_analyst,
)

from .integration import (
    CustomAgentIntegration,
    get_integration,
    create_quick_custom_agent,
)

__all__ = [
    # Registry
    "AgentRegistry",
    "AgentDefinition",
    "get_registry",
    "register_agent",
    "get_agent",
    "list_agents",
    # Loader
    "AgentLoader",
    "AgentConfigError",
    "load_agents_from_file",
    "load_agents_from_directory",
    "load_agent_from_string",
    # Builder
    "AgentBuilder",
    "CustomAgentNode",
    "build_custom_agent",
    "build_all_custom_agents",
    "create_custom_analyst",
    # Integration
    "CustomAgentIntegration",
    "get_integration",
    "create_quick_custom_agent",
]
