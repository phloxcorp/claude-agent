"""Tool registry and management."""

from __future__ import annotations

from typing import Any

from .base import BaseTool, ToolResult
from .cat import CatTool
from .ls import LsTool
from .grep import GrepTool
from .write import WriteTool
from .edit import EditTool
from .bash import BashTool


class ToolRegistry:
    """Registry for managing and executing tools."""

    def __init__(self) -> None:
        """Initialize the registry with default tools."""
        self._tools: dict[str, BaseTool] = {}
        self._register_default_tools()

    def _register_default_tools(self) -> None:
        """Register the default set of tools."""
        default_tools = [
            CatTool(),
            LsTool(),
            GrepTool(),
            WriteTool(),
            EditTool(),
            BashTool(),
        ]
        for tool in default_tools:
            self.register(tool)

    def register(self, tool: BaseTool) -> None:
        """Register a tool.

        Args:
            tool: Tool instance to register
        """
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        """Get a tool by name.

        Args:
            name: Tool name

        Returns:
            Tool instance or None if not found
        """
        return self._tools.get(name)

    def execute(self, name: str, **kwargs: Any) -> ToolResult:
        """Execute a tool by name.

        Args:
            name: Tool name
            **kwargs: Tool arguments

        Returns:
            ToolResult from tool execution

        Raises:
            ValueError: If tool not found
        """
        tool = self.get(name)
        if tool is None:
            return ToolResult(
                success=False,
                output="",
                error=f"Unknown tool: {name}",
            )
        try:
            return tool.execute(**kwargs)
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Tool execution failed: {str(e)}",
            )

    def get_all_definitions(self) -> list[dict[str, Any]]:
        """Get all tool definitions in Anthropic format.

        Returns:
            List of tool definitions
        """
        return [tool.to_anthropic_format() for tool in self._tools.values()]

    def list_tools(self) -> list[str]:
        """List all registered tool names.

        Returns:
            List of tool names
        """
        return list(self._tools.keys())


__all__ = [
    "BaseTool",
    "ToolResult",
    "ToolRegistry",
    "CatTool",
    "LsTool",
    "GrepTool",
    "WriteTool",
    "EditTool",
    "BashTool",
]
