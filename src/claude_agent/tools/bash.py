"""Bash command execution tool."""

import subprocess
from typing import Any

from .base import BaseTool, ToolResult


class BashTool(BaseTool):
    """Tool for executing bash commands."""

    @property
    def name(self) -> str:
        return "bash"

    @property
    def description(self) -> str:
        return (
            "Execute a bash command and return its output. "
            "Use this for tasks that require shell commands like git, npm, python, etc. "
            "Prefer using specific tools (cat, ls, grep) over bash when possible."
        )

    @property
    def input_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The bash command to execute",
                },
                "timeout": {
                    "type": "integer",
                    "description": "Timeout in seconds (default: 30)",
                    "default": 30,
                },
            },
            "required": ["command"],
        }

    def execute(
        self,
        command: str,
        timeout: int = 30,
        **kwargs: Any,
    ) -> ToolResult:
        """Execute a bash command.

        Args:
            command: Command to execute
            timeout: Timeout in seconds

        Returns:
            ToolResult with command output or error
        """
        # Basic safety checks
        dangerous_patterns = [
            "rm -rf /",
            "rm -rf /*",
            "mkfs",
            "dd if=",
            ":(){:|:&};:",  # Fork bomb
            "> /dev/sda",
            "chmod -R 777 /",
        ]

        for pattern in dangerous_patterns:
            if pattern in command:
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Command blocked for safety: contains dangerous pattern",
                )

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=None,  # Use current directory
            )

            stdout = result.stdout
            stderr = result.stderr

            # Combine output
            output_parts = []
            if stdout:
                output_parts.append(stdout)
            if stderr:
                if result.returncode != 0:
                    output_parts.append(f"[stderr]\n{stderr}")
                else:
                    # Some commands write to stderr for non-errors
                    output_parts.append(stderr)

            output = "\n".join(output_parts).strip()

            if result.returncode == 0:
                return ToolResult(
                    success=True,
                    output=output if output else "(no output)",
                )
            else:
                return ToolResult(
                    success=False,
                    output=output,
                    error=f"Command exited with code {result.returncode}",
                )

        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                output="",
                error=f"Command timed out after {timeout} seconds",
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Failed to execute command: {str(e)}",
            )
