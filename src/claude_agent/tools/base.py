"""Base tool class for all agent tools."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ToolResult:
    """Result from executing a tool."""

    success: bool
    output: str
    error: str | None = None

    def to_content(self) -> str:
        """Convert to content string for API response."""
        if self.success:
            return self.output
        return f"Error: {self.error or self.output}"


class BaseTool(ABC):
    """Abstract base class for all tools."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name used in API calls."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description for the LLM."""
        ...

    @property
    @abstractmethod
    def input_schema(self) -> dict[str, Any]:
        """JSON schema for tool input parameters."""
        ...

    @abstractmethod
    def execute(self, **kwargs: Any) -> ToolResult:
        """Execute the tool with given arguments.

        Args:
            **kwargs: Tool-specific arguments

        Returns:
            ToolResult with success status and output/error
        """
        ...

    def to_anthropic_format(self) -> dict[str, Any]:
        """Convert tool to Anthropic API format.

        Returns:
            Dictionary in Anthropic tool format
        """
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        }
