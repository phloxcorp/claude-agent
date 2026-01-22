"""Configuration management for the Claude agent."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class Config:
    """Agent configuration."""

    api_key: str
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        # Load .env file if it exists
        env_path = Path.cwd() / ".env"
        if env_path.exists():
            load_dotenv(env_path)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is required. "
                "Set it in your environment or create a .env file."
            )

        return cls(
            api_key=api_key,
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=int(os.getenv("CLAUDE_MAX_TOKENS", "4096")),
        )


# System prompt for the agent
SYSTEM_PROMPT = """You are Claude, an AI assistant that helps users with software engineering tasks through a command-line interface.

You have access to tools that allow you to:
- Read files (cat)
- List directory contents (ls)
- Search for patterns in files (grep)
- Write new files (write)
- Edit existing files (edit)
- Execute bash commands (bash)

When helping users:
1. Use tools to explore and understand the codebase before making changes
2. Be concise in your responses
3. Explain what you're doing when using tools
4. If a task requires multiple steps, execute them one at a time
5. Always verify your changes work as expected

Important guidelines:
- Always read a file before editing it
- Use grep to search for patterns across files
- Be careful with bash commands - avoid destructive operations unless explicitly asked
- Prefer using the specific tools (cat, ls, grep) over bash when possible
"""
