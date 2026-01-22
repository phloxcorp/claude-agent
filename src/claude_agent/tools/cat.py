"""File reading tool (cat)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .base import BaseTool, ToolResult


class CatTool(BaseTool):
    """Tool for reading file contents."""

    @property
    def name(self) -> str:
        return "cat"

    @property
    def description(self) -> str:
        return (
            "Read the contents of a file. Returns the full file content. "
            "Use this to examine source code, configuration files, or any text file."
        )

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the file to read (relative or absolute)",
                },
                "line_start": {
                    "type": "integer",
                    "description": "Optional: Starting line number (1-indexed)",
                },
                "line_end": {
                    "type": "integer",
                    "description": "Optional: Ending line number (inclusive)",
                },
            },
            "required": ["path"],
        }

    def execute(
        self,
        path: str,
        line_start: int | None = None,
        line_end: int | None = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Read file contents.

        Args:
            path: Path to the file
            line_start: Optional starting line (1-indexed)
            line_end: Optional ending line (inclusive)

        Returns:
            ToolResult with file contents or error
        """
        try:
            file_path = Path(path).resolve()

            if not file_path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"File not found: {path}",
                )

            if not file_path.is_file():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Not a file: {path}",
                )

            content = file_path.read_text(encoding="utf-8")
            lines = content.splitlines(keepends=True)

            # Handle line range if specified
            if line_start is not None or line_end is not None:
                start_idx = (line_start - 1) if line_start else 0
                end_idx = line_end if line_end else len(lines)

                # Validate range
                start_idx = max(0, start_idx)
                end_idx = min(len(lines), end_idx)

                lines = lines[start_idx:end_idx]

                # Add line numbers
                output_lines = []
                for i, line in enumerate(lines, start=start_idx + 1):
                    output_lines.append(f"{i:4d} | {line.rstrip()}")
                output = "\n".join(output_lines)
            else:
                # Add line numbers for full file
                output_lines = []
                for i, line in enumerate(lines, start=1):
                    output_lines.append(f"{i:4d} | {line.rstrip()}")
                output = "\n".join(output_lines)

            return ToolResult(success=True, output=output)

        except UnicodeDecodeError:
            return ToolResult(
                success=False,
                output="",
                error=f"Cannot read file (binary or encoding issue): {path}",
            )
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
                error=f"Failed to read file: {str(e)}",
            )
