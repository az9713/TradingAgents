"""Custom Agent Builder - Build runnable agent functions from definitions."""

from typing import Dict, Any, Callable, List, Optional, TYPE_CHECKING
from functools import partial

from langchain_core.messages import HumanMessage, SystemMessage

from .registry import get_registry, AgentDefinition

if TYPE_CHECKING:
    from langchain_core.language_models import BaseChatModel


class AgentBuilder:
    """
    Build executable agent functions from AgentDefinitions.

    Creates agents compatible with the TradingAgents graph structure.
    """

    # Map of tool names to actual tool functions
    _tool_registry: Dict[str, Callable] = {}

    def __init__(self, llm: "BaseChatModel" = None, memory=None):
        """
        Initialize builder.

        Args:
            llm: Language model to use for agents
            memory: Optional memory system
        """
        self.llm = llm
        self.memory = memory
        self.registry = get_registry()

    @classmethod
    def register_tool(cls, name: str, tool_func: Callable):
        """
        Register a tool that can be used by custom agents.

        Args:
            name: Tool name (as referenced in YAML)
            tool_func: The actual tool function
        """
        cls._tool_registry[name] = tool_func

    @classmethod
    def register_tools(cls, tools: Dict[str, Callable]):
        """Register multiple tools at once."""
        cls._tool_registry.update(tools)

    @classmethod
    def get_available_tools(cls) -> List[str]:
        """Get list of available tool names."""
        return list(cls._tool_registry.keys())

    def build(self, name: str) -> Callable:
        """
        Build an agent function from a registered definition.

        Args:
            name: Name of registered agent

        Returns:
            Callable that takes AgentState and returns dict

        Raises:
            ValueError: If agent not registered or LLM not set
        """
        definition = self.registry.get(name)
        if definition is None:
            raise ValueError(f"Agent '{name}' not registered")

        if self.llm is None:
            raise ValueError("LLM not set - call set_llm() first")

        return self._build_agent_function(definition)

    def build_all(self) -> Dict[str, Callable]:
        """
        Build all registered agents.

        Returns:
            Dictionary mapping agent names to functions
        """
        agents = {}
        for name in self.registry.list_names():
            try:
                agents[name] = self.build(name)
            except ValueError as e:
                print(f"Warning: Failed to build agent '{name}': {e}")
        return agents

    def build_by_category(self, category: str) -> Dict[str, Callable]:
        """Build all agents in a specific category."""
        agents = {}
        for definition in self.registry.get_by_category(category):
            try:
                agents[definition.name] = self.build(definition.name)
            except ValueError as e:
                print(f"Warning: Failed to build agent '{definition.name}': {e}")
        return agents

    def set_llm(self, llm: "BaseChatModel"):
        """Set the language model to use."""
        self.llm = llm

    def set_memory(self, memory):
        """Set the memory system to use."""
        self.memory = memory

    def _build_agent_function(self, definition: AgentDefinition) -> Callable:
        """
        Build the actual agent function.

        Returns a function compatible with LangGraph nodes.
        """
        # Get tools for this agent
        agent_tools = []
        for tool_name in definition.tools:
            if tool_name in self._tool_registry:
                agent_tools.append(self._tool_registry[tool_name])

        # Build the agent function
        def agent_function(state: Dict[str, Any]) -> Dict[str, Any]:
            """Execute the custom agent."""
            # Get context from state
            ticker = state.get("ticker", "")
            curr_date = state.get("curr_date", "")

            # Format system prompt with runtime context
            system_prompt = definition.system_prompt
            system_prompt = system_prompt.replace("{ticker}", ticker)
            system_prompt = system_prompt.replace("{curr_date}", curr_date)

            # Add memory context if available
            memory_context = ""
            if self.memory is not None:
                try:
                    # Try to retrieve relevant memories
                    query = f"Analysis for {ticker} on {curr_date}"
                    memories = self.memory.get_memories(query, n_matches=3)
                    if memories:
                        memory_context = "\n\nRelevant past situations:\n"
                        for mem in memories:
                            memory_context += f"- {mem}\n"
                except Exception:
                    pass

            # Build messages
            messages = [
                SystemMessage(content=system_prompt + memory_context),
            ]

            # Add context from other agents' reports
            context_parts = []
            for field in ["market_report", "news_report", "sentiment_report",
                          "fundamentals_report", "options_report"]:
                if field in state and state[field]:
                    context_parts.append(f"{field}:\n{state[field][:1000]}")

            # Add custom reports
            if "custom_reports" in state:
                for report_name, report_content in state.get("custom_reports", {}).items():
                    if report_content:
                        context_parts.append(f"{report_name}:\n{report_content[:1000]}")

            if context_parts:
                context = "\n\n".join(context_parts)
                messages.append(HumanMessage(content=f"Context:\n{context}\n\nProvide your analysis."))
            else:
                messages.append(HumanMessage(content=f"Analyze {ticker} for {curr_date}. Provide your analysis."))

            # Execute with tools if available
            if agent_tools:
                llm_with_tools = self.llm.bind_tools(agent_tools)
                response = llm_with_tools.invoke(messages)
            else:
                response = self.llm.invoke(messages)

            # Extract response content
            if hasattr(response, "content"):
                result = response.content
            else:
                result = str(response)

            # Prepare output
            output = {}

            # Write to the agent's output field
            if definition.output_field:
                # Check if this should go to custom_reports dict
                if definition.category == "custom":
                    custom_reports = state.get("custom_reports", {}).copy()
                    custom_reports[definition.output_field] = result
                    output["custom_reports"] = custom_reports
                else:
                    output[definition.output_field] = result

            return output

        # Store the function in registry
        self.registry.register_function(definition.name, agent_function)

        return agent_function


class CustomAgentNode:
    """
    LangGraph-compatible node wrapper for custom agents.

    Allows custom agents to be added to the TradingAgents graph.
    """

    def __init__(self, agent_func: Callable, name: str):
        """
        Initialize node.

        Args:
            agent_func: The agent function to wrap
            name: Node name
        """
        self.agent_func = agent_func
        self.name = name

    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent."""
        return self.agent_func(state)


def build_custom_agent(
    name: str,
    llm: "BaseChatModel",
    memory=None,
) -> Callable:
    """
    Convenience function to build a single custom agent.

    Args:
        name: Name of registered agent
        llm: Language model to use
        memory: Optional memory system

    Returns:
        Agent function
    """
    builder = AgentBuilder(llm=llm, memory=memory)
    return builder.build(name)


def build_all_custom_agents(
    llm: "BaseChatModel",
    memory=None,
) -> Dict[str, Callable]:
    """
    Convenience function to build all registered custom agents.

    Args:
        llm: Language model to use
        memory: Optional memory system

    Returns:
        Dictionary of agent functions
    """
    builder = AgentBuilder(llm=llm, memory=memory)
    return builder.build_all()


def create_custom_analyst(
    name: str,
    role: str,
    system_prompt: str,
    tools: List[str] = None,
    llm: "BaseChatModel" = None,
    memory=None,
) -> Callable:
    """
    One-liner to create and register a custom analyst agent.

    Args:
        name: Unique agent name
        role: Agent's role
        system_prompt: System prompt
        tools: List of tool names to use
        llm: Language model
        memory: Optional memory

    Returns:
        Agent function ready to use
    """
    from .registry import register_agent

    # Register the agent
    register_agent(
        name=name,
        role=role,
        system_prompt=system_prompt,
        tools=tools or [],
        category="analyst",
    )

    # Build and return
    if llm is not None:
        return build_custom_agent(name, llm, memory)
    return None
