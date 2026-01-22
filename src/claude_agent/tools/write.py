"""File writing tool."""

from pathlib import Path
from typing import Any

from .base import BaseTool, ToolResult


class WriteTool(BaseTool):
    """Tool for writing new files."""

    @property
    def name(self) -> str:
        return "write"

    @property
    def description(self) -> str:
        return (
            "Write content to a new file. Creates parent directories if needed. "
            "Use this to create new source files, configuration files, etc. "
            "Will fail if the file already exists - use 'edit' for existing files."
        )

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path where the file should be created",
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to the file",
                },
                "overwrite": {
                    "type": "boolean",
                    "description": "Whether to overwrite if file exists (default: false)",
                    "default": False,
                },
            },
            "required": ["path", "content"],
        }

    def execute(
        self,
        path: str,
        content: str,
        overwrite: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Write content to a file.

        Args:
            path: File path to write to
            content: Content to write
            overwrite: Whether to overwrite existing files

        Returns:
            ToolResult indicating success or failure
        """
        try:
            file_path = Path(path).resolve()

            # Check if file exists
            if file_path.exists() and not overwrite:
                return ToolResult(
                    success=False,
                    output="",
                    error=(
                        f"File already exists: {path}. "
                        "Use 'edit' to modify existing files or set overwrite=true."
                    ),
                )

            # Create parent directories
            file_path.parent.mkdir(parents=True, exist_ok=True)

            # Write the file
            file_path.write_text(content, encoding="utf-8")

            # Calculate some stats
            lines = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
            size = len(content.encode("utf-8"))

            return ToolResult(
                success=True,
                output=f"Successfully wrote {size} bytes ({lines} lines) to {path}",
            )

        except PermissionError:
            return ToolResult(
                success=False,
                output="",
                error=f"Permission denied: {path}",
            )
        except OSError as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Failed to write file: {str(e)}",
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Unexpected error: {str(e)}",
            )
