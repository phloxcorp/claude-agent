"""Directory listing tool (ls)."""

import os
from pathlib import Path
from typing import Any

from .base import BaseTool, ToolResult


class LsTool(BaseTool):
    """Tool for listing directory contents."""

    @property
    def name(self) -> str:
        return "ls"

    @property
    def description(self) -> str:
        return (
            "List contents of a directory. Shows files and subdirectories "
            "with their types. Use this to explore the project structure."
        )

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the directory (defaults to current directory)",
                    "default": ".",
                },
                "show_hidden": {
                    "type": "boolean",
                    "description": "Whether to show hidden files (starting with .)",
                    "default": False,
                },
            },
            "required": [],
        }

    def execute(
        self,
        path: str = ".",
        show_hidden: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """List directory contents.

        Args:
            path: Directory path
            show_hidden: Whether to show hidden files

        Returns:
            ToolResult with directory listing or error
        """
        try:
            dir_path = Path(path).resolve()

            if not dir_path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Directory not found: {path}",
                )

            if not dir_path.is_dir():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Not a directory: {path}",
                )

            entries = []
            for entry in sorted(dir_path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                name = entry.name

                # Skip hidden files if not requested
                if not show_hidden and name.startswith("."):
                    continue

                # Determine type indicator
                if entry.is_dir():
                    type_indicator = "[dir]"
                elif entry.is_symlink():
                    type_indicator = "[link]"
                elif os.access(entry, os.X_OK):
                    type_indicator = "[exec]"
                else:
                    type_indicator = ""

                # Get file size for files
                if entry.is_file():
                    size = entry.stat().st_size
                    size_str = self._format_size(size)
                    entries.append(f"  {name:<40} {type_indicator:>6} {size_str:>10}")
                else:
                    entries.append(f"  {name:<40} {type_indicator:>6}")

            if not entries:
                return ToolResult(
                    success=True,
                    output=f"Directory '{path}' is empty",
                )

            header = f"Contents of {dir_path}:\n"
            return ToolResult(success=True, output=header + "\n".join(entries))

        except PermissionError:
            return ToolResult(
                success=False,
                output="",
                error=f"Permission denied: {path}",
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Failed to list directory: {str(e)}",
            )

    @staticmethod
    def _format_size(size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f}{unit}" if unit != "B" else f"{size}{unit}"
            size /= 1024
        return f"{size:.1f}TB"
