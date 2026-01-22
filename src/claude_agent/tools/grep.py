"""Pattern search tool (grep)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .base import BaseTool, ToolResult


class GrepTool(BaseTool):
    """Tool for searching patterns in files."""

    @property
    def name(self) -> str:
        return "grep"

    @property
    def description(self) -> str:
        return (
            "Search for a pattern in files. Supports regular expressions. "
            "Can search in a single file or recursively in a directory. "
            "Returns matching lines with file paths and line numbers."
        )

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "pattern": {
                    "type": "string",
                    "description": "Regular expression pattern to search for",
                },
                "path": {
                    "type": "string",
                    "description": "File or directory path to search in",
                },
                "recursive": {
                    "type": "boolean",
                    "description": "Whether to search recursively in directories",
                    "default": True,
                },
                "ignore_case": {
                    "type": "boolean",
                    "description": "Whether to ignore case when matching",
                    "default": False,
                },
                "include": {
                    "type": "string",
                    "description": "File pattern to include (e.g., '*.py')",
                },
            },
            "required": ["pattern", "path"],
        }

    def execute(
        self,
        pattern: str,
        path: str,
        recursive: bool = True,
        ignore_case: bool = False,
        include: str | None = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Search for pattern in files.

        Args:
            pattern: Regex pattern to search
            path: File or directory path
            recursive: Search recursively in directories
            ignore_case: Case-insensitive matching
            include: File pattern to include

        Returns:
            ToolResult with matching lines or error
        """
        try:
            # Compile regex pattern
            flags = re.IGNORECASE if ignore_case else 0
            try:
                regex = re.compile(pattern, flags)
            except re.error as e:
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Invalid regex pattern: {str(e)}",
                )

            search_path = Path(path).resolve()

            if not search_path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Path not found: {path}",
                )

            matches = []
            files_searched = 0
            max_matches = 100  # Limit results

            if search_path.is_file():
                file_matches = self._search_file(search_path, regex)
                matches.extend(file_matches)
                files_searched = 1
            else:
                # Search directory
                if recursive:
                    files = search_path.rglob("*")
                else:
                    files = search_path.glob("*")

                for file_path in files:
                    if not file_path.is_file():
                        continue

                    # Apply include filter
                    if include and not file_path.match(include):
                        continue

                    # Skip binary and hidden files
                    if self._should_skip(file_path):
                        continue

                    files_searched += 1
                    file_matches = self._search_file(file_path, regex)
                    matches.extend(file_matches)

                    if len(matches) >= max_matches:
                        break

            if not matches:
                return ToolResult(
                    success=True,
                    output=f"No matches found for '{pattern}' in {files_searched} files",
                )

            truncated = ""
            if len(matches) >= max_matches:
                truncated = f"\n... (truncated at {max_matches} matches)"

            output = "\n".join(matches) + truncated
            summary = f"Found {len(matches)} matches in {files_searched} files:\n\n"

            return ToolResult(success=True, output=summary + output)

        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Search failed: {str(e)}",
            )

    def _search_file(self, file_path: Path, regex: re.Pattern) -> list[str]:
        """Search a single file for pattern matches."""
        matches = []
        try:
            content = file_path.read_text(encoding="utf-8")
            for i, line in enumerate(content.splitlines(), start=1):
                if regex.search(line):
                    # Get relative path for cleaner output
                    try:
                        rel_path = file_path.relative_to(Path.cwd())
                    except ValueError:
                        rel_path = file_path
                    matches.append(f"{rel_path}:{i}: {line.strip()}")
        except (UnicodeDecodeError, PermissionError):
            # Skip files that can't be read
            pass
        return matches

    @staticmethod
    def _should_skip(file_path: Path) -> bool:
        """Check if file should be skipped."""
        # Skip hidden directories and files
        for part in file_path.parts:
            if part.startswith(".") and part not in (".", ".."):
                return True

        # Skip common non-text files
        skip_extensions = {
            ".pyc", ".pyo", ".so", ".dylib", ".dll", ".exe",
            ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg",
            ".zip", ".tar", ".gz", ".bz2",
            ".pdf", ".doc", ".docx",
            ".sqlite", ".db",
        }
        if file_path.suffix.lower() in skip_extensions:
            return True

        # Skip node_modules and similar
        skip_dirs = {"node_modules", "__pycache__", ".git", "venv", ".venv"}
        if any(d in file_path.parts for d in skip_dirs):
            return True

        return False
