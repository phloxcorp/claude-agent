"""File editing tool."""

from pathlib import Path
from typing import Any

from .base import BaseTool, ToolResult


class EditTool(BaseTool):
    """Tool for editing existing files."""

    @property
    def name(self) -> str:
        return "edit"

    @property
    def description(self) -> str:
        return (
            "Edit an existing file by replacing text. Finds the first occurrence "
            "of 'old_string' and replaces it with 'new_string'. "
            "Always read the file with 'cat' first before editing."
        )

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path to the file to edit",
                },
                "old_string": {
                    "type": "string",
                    "description": "The exact text to find and replace",
                },
                "new_string": {
                    "type": "string",
                    "description": "The text to replace it with",
                },
                "replace_all": {
                    "type": "boolean",
                    "description": "Whether to replace all occurrences (default: false)",
                    "default": False,
                },
            },
            "required": ["path", "old_string", "new_string"],
        }

    def execute(
        self,
        path: str,
        old_string: str,
        new_string: str,
        replace_all: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Edit a file by replacing text.

        Args:
            path: File path to edit
            old_string: Text to find
            new_string: Text to replace with
            replace_all: Replace all occurrences

        Returns:
            ToolResult indicating success or failure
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

            # Read current content
            content = file_path.read_text(encoding="utf-8")

            # Check if old_string exists
            if old_string not in content:
                return ToolResult(
                    success=False,
                    output="",
                    error=(
                        f"String not found in file. "
                        f"Make sure to use 'cat' to read the file first "
                        f"and copy the exact text to replace."
                    ),
                )

            # Count occurrences
            count = content.count(old_string)

            # Perform replacement
            if replace_all:
                new_content = content.replace(old_string, new_string)
                replaced_count = count
            else:
                new_content = content.replace(old_string, new_string, 1)
                replaced_count = 1

            # Write back
            file_path.write_text(new_content, encoding="utf-8")

            # Generate diff-like output
            old_preview = old_string[:50] + ("..." if len(old_string) > 50 else "")
            new_preview = new_string[:50] + ("..." if len(new_string) > 50 else "")

            message = (
                f"Successfully edited {path}\n"
                f"  Replaced {replaced_count} occurrence(s)"
                f"{f' (of {count} total)' if count > 1 else ''}\n"
                f"  - {repr(old_preview)}\n"
                f"  + {repr(new_preview)}"
            )

            return ToolResult(success=True, output=message)

        except UnicodeDecodeError:
            return ToolResult(
                success=False,
                output="",
                error=f"Cannot edit file (binary or encoding issue): {path}",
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
                error=f"Failed to edit file: {str(e)}",
            )
