"""Integration module for custom agents with TradingAgentsGraph."""

from typing import Dict, Any, List, Callable, Optional, Union
from pathlib import Path

from .registry import get_registry, AgentDefinition
from .loader import AgentLoader, load_agents_from_directory
from .builder import AgentBuilder, CustomAgentNode


class CustomAgentIntegration:
    """
    Integrates custom agents with the TradingAgents graph.

    Example:
        ```python
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        from tradingagents.custom_agents import CustomAgentIntegration

        # Create integration
        integration = CustomAgentIntegration()

        # Load custom agents
        integration.load_from_directory("./my_custom_agents/")

        # Create graph with custom agents
        graph = TradingAgentsGraph(config=config)
        integration.inject_into_graph(graph)

        # Now run analysis - custom agents will be included
        result, decision = graph.propagate("AAPL", "2024-01-15")
        ```
    """

    def __init__(self):
        self.registry = get_registry()
        self.loader = AgentLoader()
        self.builder = None
        self._loaded_agents: List[str] = []

    def load_from_file(self, filepath: Union[str, Path]) -> AgentDefinition:
        """Load a single custom agent from YAML file."""
        definition = self.loader.load_file(filepath)
        self._loaded_agents.append(definition.name)
        return definition

    def load_from_directory(self, directory: Union[str, Path]) -> List[AgentDefinition]:
        """Load all custom agents from a directory."""
        definitions = load_agents_from_directory(directory)
        for d in definitions:
            self._loaded_agents.append(d.name)
        return definitions

    def load_from_string(self, yaml_string: str) -> AgentDefinition:
        """Load a custom agent from YAML string."""
        definition = self.loader.load_string(yaml_string)
        self._loaded_agents.append(definition.name)
        return definition

    def register_programmatic(
        self,
        name: str,
        role: str,
        system_prompt: str,
        tools: List[str] = None,
        category: str = "analyst",
        output_field: str = None,
    ) -> AgentDefinition:
        """Register a custom agent programmatically."""
        definition = self.registry.register(
            name=name,
            role=role,
            system_prompt=system_prompt,
            tools=tools or [],
            category=category,
            output_field=output_field,
        )
        self._loaded_agents.append(name)
        return definition

    def build_agents(self, llm, memory=None) -> Dict[str, Callable]:
        """
        Build all loaded custom agents.

        Args:
            llm: Language model to use
            memory: Optional memory system

        Returns:
            Dictionary of agent functions
        """
        self.builder = AgentBuilder(llm=llm, memory=memory)

        agents = {}
        for name in self._loaded_agents:
            try:
                agents[name] = self.builder.build(name)
            except Exception as e:
                print(f"Warning: Failed to build agent '{name}': {e}")

        return agents

    def inject_into_graph(self, graph, insert_after: str = "analyst_team"):
        """
        Inject custom agents into a TradingAgentsGraph.

        This modifies the graph to include custom analyst nodes that run
        after the standard analyst team.

        Args:
            graph: TradingAgentsGraph instance
            insert_after: Node name to insert custom agents after
        """
        if self.builder is None:
            self.builder = AgentBuilder(llm=graph.quick_think_llm, memory=graph.memory)

        # Get the compiled graph's builder
        # Note: This is a simplified version - full integration would
        # require modifying setup.py to support dynamic node addition

        # For now, we'll add custom agents to run in the propagate flow
        custom_agents = self.build_agents(
            llm=graph.quick_think_llm,
            memory=graph.memory,
        )

        # Store on graph for access during propagate
        if not hasattr(graph, '_custom_agents'):
            graph._custom_agents = {}
        graph._custom_agents.update(custom_agents)

        print(f"Injected {len(custom_agents)} custom agents into graph")

    def get_custom_reports(self, state: Dict[str, Any]) -> Dict[str, str]:
        """Extract custom agent reports from state."""
        reports = {}
        for name in self._loaded_agents:
            definition = self.registry.get(name)
            if definition:
                output_field = definition.output_field
                if output_field in state:
                    reports[name] = state[output_field]
                elif "custom_reports" in state and output_field in state["custom_reports"]:
                    reports[name] = state["custom_reports"][output_field]
        return reports

    def run_custom_agents(
        self,
        state: Dict[str, Any],
        llm,
        memory=None,
    ) -> Dict[str, Any]:
        """
        Run all custom agents and update state.

        Args:
            state: Current agent state
            llm: Language model
            memory: Optional memory

        Returns:
            Updated state with custom agent outputs
        """
        if self.builder is None:
            self.builder = AgentBuilder(llm=llm, memory=memory)

        agents = self.build_agents(llm, memory)

        updated_state = state.copy()
        for name, agent_func in agents.items():
            try:
                result = agent_func(updated_state)
                updated_state.update(result)
            except Exception as e:
                print(f"Warning: Custom agent '{name}' failed: {e}")

        return updated_state

    def list_loaded(self) -> List[str]:
        """List all loaded custom agent names."""
        return self._loaded_agents.copy()

    def clear(self):
        """Clear all loaded custom agents."""
        for name in self._loaded_agents:
            self.registry.unregister(name)
        self._loaded_agents.clear()


def create_quick_custom_agent(
    name: str,
    analysis_focus: str,
    tools: List[str] = None,
) -> str:
    """
    Generate YAML for a quick custom agent.

    Args:
        name: Agent name
        analysis_focus: What the agent should analyze
        tools: List of tools to use

    Returns:
        YAML string for the agent
    """
    tools_list = "\n".join(f"  - {t}" for t in (tools or ["get_news"]))

    yaml_content = f"""name: "{name}"
role: "{name}"
category: "analyst"
description: "Custom analyst for {analysis_focus}"

system_prompt: |
  You are a specialized analyst focusing on {analysis_focus}.

  Analyze {{ticker}} and provide detailed insights on:
  {analysis_focus}

  Your analysis should be thorough and actionable.
  Provide specific recommendations based on your findings.

tools:
{tools_list}

output_field: {name.lower().replace(' ', '_')}_report
"""
    return yaml_content


# Convenience singleton
_integration = None


def get_integration() -> CustomAgentIntegration:
    """Get the global custom agent integration instance."""
    global _integration
    if _integration is None:
        _integration = CustomAgentIntegration()
    return _integration
