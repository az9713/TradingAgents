"""Custom Agent Registry - Central registry for all custom agents."""

from typing import Dict, Any, Callable, List, Optional, TYPE_CHECKING
from dataclasses import dataclass, field
import threading

if TYPE_CHECKING:
    from langchain_core.language_models import BaseChatModel


@dataclass
class AgentDefinition:
    """Definition of a custom agent."""
    name: str
    role: str
    system_prompt: str
    tools: List[str] = field(default_factory=list)
    output_field: str = ""
    description: str = ""
    category: str = "custom"
    config: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.output_field:
            self.output_field = f"{self.name.lower().replace(' ', '_')}_report"


class AgentRegistry:
    """
    Central registry for custom agents.

    Thread-safe singleton pattern for managing agent definitions.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._agents: Dict[str, AgentDefinition] = {}
        self._agent_functions: Dict[str, Callable] = {}
        self._categories: Dict[str, List[str]] = {}
        self._initialized = True

    def register(
        self,
        name: str,
        role: str,
        system_prompt: str,
        tools: List[str] = None,
        output_field: str = None,
        description: str = "",
        category: str = "custom",
        config: Dict[str, Any] = None,
    ) -> AgentDefinition:
        """
        Register a new custom agent.

        Args:
            name: Unique agent name
            role: Agent's role/title
            system_prompt: System prompt for the agent
            tools: List of tool names agent can use
            output_field: State field for agent output
            description: Human-readable description
            category: Category for grouping (analyst, researcher, etc.)
            config: Additional configuration

        Returns:
            AgentDefinition object
        """
        if name in self._agents:
            raise ValueError(f"Agent '{name}' already registered")

        definition = AgentDefinition(
            name=name,
            role=role,
            system_prompt=system_prompt,
            tools=tools or [],
            output_field=output_field or f"{name.lower().replace(' ', '_')}_report",
            description=description,
            category=category,
            config=config or {},
        )

        self._agents[name] = definition

        # Track by category
        if category not in self._categories:
            self._categories[category] = []
        self._categories[category].append(name)

        return definition

    def register_from_dict(self, data: Dict[str, Any]) -> AgentDefinition:
        """Register agent from dictionary configuration."""
        return self.register(
            name=data["name"],
            role=data.get("role", data["name"]),
            system_prompt=data["system_prompt"],
            tools=data.get("tools", []),
            output_field=data.get("output_field"),
            description=data.get("description", ""),
            category=data.get("category", "custom"),
            config=data.get("config", {}),
        )

    def unregister(self, name: str) -> bool:
        """
        Remove an agent from registry.

        Args:
            name: Agent name to remove

        Returns:
            True if removed, False if not found
        """
        if name not in self._agents:
            return False

        definition = self._agents.pop(name)

        # Remove from category
        if definition.category in self._categories:
            self._categories[definition.category].remove(name)
            if not self._categories[definition.category]:
                del self._categories[definition.category]

        # Remove function if registered
        if name in self._agent_functions:
            del self._agent_functions[name]

        return True

    def get(self, name: str) -> Optional[AgentDefinition]:
        """Get agent definition by name."""
        return self._agents.get(name)

    def get_all(self) -> Dict[str, AgentDefinition]:
        """Get all registered agents."""
        return self._agents.copy()

    def get_by_category(self, category: str) -> List[AgentDefinition]:
        """Get all agents in a category."""
        names = self._categories.get(category, [])
        return [self._agents[name] for name in names]

    def list_names(self) -> List[str]:
        """List all registered agent names."""
        return list(self._agents.keys())

    def list_categories(self) -> List[str]:
        """List all categories."""
        return list(self._categories.keys())

    def register_function(self, name: str, func: Callable):
        """Register the built agent function."""
        if name not in self._agents:
            raise ValueError(f"Agent '{name}' not registered")
        self._agent_functions[name] = func

    def get_function(self, name: str) -> Optional[Callable]:
        """Get the agent function for a registered agent."""
        return self._agent_functions.get(name)

    def clear(self):
        """Clear all registrations."""
        self._agents.clear()
        self._agent_functions.clear()
        self._categories.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Export registry to dictionary."""
        return {
            "agents": {
                name: {
                    "name": d.name,
                    "role": d.role,
                    "system_prompt": d.system_prompt,
                    "tools": d.tools,
                    "output_field": d.output_field,
                    "description": d.description,
                    "category": d.category,
                    "config": d.config,
                }
                for name, d in self._agents.items()
            },
            "categories": self._categories.copy(),
        }


# Global registry instance
_global_registry = None


def get_registry() -> AgentRegistry:
    """Get the global agent registry."""
    global _global_registry
    if _global_registry is None:
        _global_registry = AgentRegistry()
    return _global_registry


def register_agent(
    name: str,
    role: str,
    system_prompt: str,
    tools: List[str] = None,
    output_field: str = None,
    description: str = "",
    category: str = "custom",
    config: Dict[str, Any] = None,
) -> AgentDefinition:
    """Convenience function to register agent to global registry."""
    return get_registry().register(
        name=name,
        role=role,
        system_prompt=system_prompt,
        tools=tools,
        output_field=output_field,
        description=description,
        category=category,
        config=config,
    )


def get_agent(name: str) -> Optional[AgentDefinition]:
    """Convenience function to get agent from global registry."""
    return get_registry().get(name)


def list_agents() -> List[str]:
    """Convenience function to list all agents."""
    return get_registry().list_names()
