"""Anthropic API client wrapper."""

from __future__ import annotations

from typing import Any

import anthropic

from .config import Config


class ClaudeClient:
    """Wrapper for Anthropic API client."""

    def __init__(self, config: Config) -> None:
        """Initialize the client with configuration.

        Args:
            config: Agent configuration
        """
        self.config = config
        self.client = anthropic.Anthropic(api_key=config.api_key)

    def create_message(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        system_prompt: str | None = None,
    ) -> anthropic.types.Message:
        """Create a message using the Anthropic API.

        Args:
            messages: Conversation messages
            tools: Tool definitions in Anthropic format
            system_prompt: Optional system prompt

        Returns:
            Anthropic Message response
        """
        kwargs: dict[str, Any] = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "messages": messages,
        }

        if tools:
            kwargs["tools"] = tools

        if system_prompt:
            kwargs["system"] = system_prompt

        return self.client.messages.create(**kwargs)
