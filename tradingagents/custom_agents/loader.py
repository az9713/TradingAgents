"""Custom Agent Loader - Load agent definitions from YAML files."""

from pathlib import Path
from typing import Dict, Any, List, Union, Optional
import yaml
import re

from .registry import get_registry, AgentDefinition


class AgentConfigError(Exception):
    """Error in agent configuration."""
    pass


class AgentLoader:
    """
    Load and validate custom agent configurations from YAML files.

    YAML Schema:
    ```yaml
    name: "My Custom Agent"
    role: "Custom Analyst"
    category: "analyst"  # analyst, researcher, manager, risk, custom
    description: "Analyzes custom data sources"

    system_prompt: |
      You are a {role} specializing in...
      Your task is to analyze {ticker} and provide insights.

    tools:
      - get_stock_data
      - get_news

    output_field: my_custom_report  # Optional, auto-generated from name

    config:
      temperature: 0.7
      max_tokens: 2000
    ```
    """

    REQUIRED_FIELDS = ["name", "system_prompt"]
    VALID_CATEGORIES = ["analyst", "researcher", "manager", "risk", "trader", "custom"]

    def __init__(self):
        self.registry = get_registry()

    def load_file(self, filepath: Union[str, Path]) -> AgentDefinition:
        """
        Load agent definition from a YAML file.

        Args:
            filepath: Path to YAML file

        Returns:
            AgentDefinition object

        Raises:
            AgentConfigError: If configuration is invalid
            FileNotFoundError: If file doesn't exist
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Agent config file not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return self._load_config(data, source=str(filepath))

    def load_string(self, yaml_string: str, source: str = "string") -> AgentDefinition:
        """
        Load agent definition from a YAML string.

        Args:
            yaml_string: YAML content
            source: Source identifier for error messages

        Returns:
            AgentDefinition object
        """
        data = yaml.safe_load(yaml_string)
        return self._load_config(data, source=source)

    def load_dict(self, data: Dict[str, Any], source: str = "dict") -> AgentDefinition:
        """
        Load agent definition from a dictionary.

        Args:
            data: Configuration dictionary
            source: Source identifier for error messages

        Returns:
            AgentDefinition object
        """
        return self._load_config(data, source=source)

    def load_directory(self, directory: Union[str, Path]) -> List[AgentDefinition]:
        """
        Load all agent definitions from a directory.

        Args:
            directory: Path to directory containing YAML files

        Returns:
            List of AgentDefinition objects
        """
        directory = Path(directory)
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        definitions = []
        for filepath in sorted(directory.glob("*.yaml")):
            try:
                definition = self.load_file(filepath)
                definitions.append(definition)
            except AgentConfigError as e:
                print(f"Warning: Skipping {filepath}: {e}")

        for filepath in sorted(directory.glob("*.yml")):
            try:
                definition = self.load_file(filepath)
                definitions.append(definition)
            except AgentConfigError as e:
                print(f"Warning: Skipping {filepath}: {e}")

        return definitions

    def _load_config(self, data: Dict[str, Any], source: str) -> AgentDefinition:
        """Internal method to load and validate configuration."""
        if not isinstance(data, dict):
            raise AgentConfigError(f"Invalid config format in {source}: expected dict")

        # Validate required fields
        for field in self.REQUIRED_FIELDS:
            if field not in data:
                raise AgentConfigError(f"Missing required field '{field}' in {source}")

        # Validate name
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            raise AgentConfigError(f"Invalid name in {source}: must be non-empty string")

        # Validate category
        category = data.get("category", "custom")
        if category not in self.VALID_CATEGORIES:
            raise AgentConfigError(
                f"Invalid category '{category}' in {source}. "
                f"Valid: {self.VALID_CATEGORIES}"
            )

        # Validate tools
        tools = data.get("tools", [])
        if not isinstance(tools, list):
            raise AgentConfigError(f"Invalid tools in {source}: must be list")

        # Validate system_prompt
        system_prompt = data["system_prompt"]
        if not isinstance(system_prompt, str) or not system_prompt.strip():
            raise AgentConfigError(
                f"Invalid system_prompt in {source}: must be non-empty string"
            )

        # Process template variables in system_prompt
        system_prompt = self._process_template(system_prompt, data)

        # Register the agent
        return self.registry.register(
            name=name,
            role=data.get("role", name),
            system_prompt=system_prompt,
            tools=tools,
            output_field=data.get("output_field"),
            description=data.get("description", ""),
            category=category,
            config=data.get("config", {}),
        )

    def _process_template(self, template: str, data: Dict[str, Any]) -> str:
        """
        Process template variables in system prompt.

        Supports: {name}, {role}, {category}, and any custom variables.
        """
        variables = {
            "name": data.get("name", ""),
            "role": data.get("role", data.get("name", "")),
            "category": data.get("category", "custom"),
        }

        # Add any custom config variables
        if "config" in data and isinstance(data["config"], dict):
            for key, value in data["config"].items():
                if isinstance(value, (str, int, float, bool)):
                    variables[key] = str(value)

        # Simple template substitution (don't fail on missing vars)
        result = template
        for key, value in variables.items():
            result = result.replace(f"{{{key}}}", str(value))

        return result

    def validate_file(self, filepath: Union[str, Path]) -> List[str]:
        """
        Validate a YAML file without registering.

        Args:
            filepath: Path to YAML file

        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        filepath = Path(filepath)

        if not filepath.exists():
            return [f"File not found: {filepath}"]

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            return [f"YAML parse error: {e}"]

        if not isinstance(data, dict):
            return ["Invalid config format: expected dict"]

        # Check required fields
        for field in self.REQUIRED_FIELDS:
            if field not in data:
                errors.append(f"Missing required field: {field}")

        # Check name
        if "name" in data:
            name = data["name"]
            if not isinstance(name, str) or not name.strip():
                errors.append("Invalid name: must be non-empty string")
            elif self.registry.get(name) is not None:
                errors.append(f"Agent name already registered: {name}")

        # Check category
        if "category" in data:
            if data["category"] not in self.VALID_CATEGORIES:
                errors.append(f"Invalid category: {data['category']}")

        # Check tools
        if "tools" in data and not isinstance(data["tools"], list):
            errors.append("Invalid tools: must be list")

        # Check system_prompt
        if "system_prompt" in data:
            prompt = data["system_prompt"]
            if not isinstance(prompt, str) or not prompt.strip():
                errors.append("Invalid system_prompt: must be non-empty string")

        return errors


def load_agents_from_file(filepath: Union[str, Path]) -> AgentDefinition:
    """Convenience function to load agent from file."""
    return AgentLoader().load_file(filepath)


def load_agents_from_directory(directory: Union[str, Path]) -> List[AgentDefinition]:
    """Convenience function to load agents from directory."""
    return AgentLoader().load_directory(directory)


def load_agent_from_string(yaml_string: str) -> AgentDefinition:
    """Convenience function to load agent from YAML string."""
    return AgentLoader().load_string(yaml_string)
