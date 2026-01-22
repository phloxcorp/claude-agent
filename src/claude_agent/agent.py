"""Main agent loop and conversation management."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generator

from .client import ClaudeClient
from .config import Config, SYSTEM_PROMPT
from .tools import ToolRegistry


@dataclass
class AgentEvent:
    """Event emitted by the agent during processing."""

    type: str  # "text", "tool_call", "tool_result", "error", "end"
    data: Any = None


@dataclass
class ConversationState:
    """Manages conversation history."""

    messages: list[dict[str, Any]] = field(default_factory=list)

    def add_user_message(self, content: str) -> None:
        """Add a user message to the conversation."""
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: list[dict[str, Any]]) -> None:
        """Add an assistant message to the conversation."""
        self.messages.append({"role": "assistant", "content": content})

    def add_tool_result(self, tool_use_id: str, content: str) -> None:
        """Add a tool result to the conversation."""
        self.messages.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": content,
                }
            ],
        })

    def clear(self) -> None:
        """Clear the conversation history."""
        self.messages.clear()


class Agent:
    """Main agent that processes user input and manages tool execution."""

    def __init__(self, config: Config | None = None) -> None:
        """Initialize the agent.

        Args:
            config: Optional configuration (loads from env if not provided)
        """
        self.config = config or Config.from_env()
        self.client = ClaudeClient(self.config)
        self.tools = ToolRegistry()
        self.conversation = ConversationState()

    def reset(self) -> None:
        """Reset the conversation state."""
        self.conversation.clear()

    def process_user_input(self, user_input: str) -> Generator[AgentEvent, None, None]:
        """Process user input and yield agent events.

        This implements the main agent loop:
        1. Add user message to conversation
        2. Call Claude API
        3. If tool_use response, execute tool and loop back to step 2
        4. If text response, yield and exit

        Args:
            user_input: User's input text

        Yields:
            AgentEvent objects for each step of processing
        """
        # Add user message
        self.conversation.add_user_message(user_input)

        # Agent loop
        while True:
            try:
                # Call Claude API
                response = self.client.create_message(
                    messages=self.conversation.messages,
                    tools=self.tools.get_all_definitions(),
                    system_prompt=SYSTEM_PROMPT,
                )
            except Exception as e:
                yield AgentEvent(type="error", data=str(e))
                # Remove the last user message on error
                if self.conversation.messages:
                    self.conversation.messages.pop()
                return

            # Process response content
            assistant_content = []
            tool_uses = []
            text_parts = []

            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
                    assistant_content.append({
                        "type": "text",
                        "text": block.text,
                    })
                elif block.type == "tool_use":
                    tool_uses.append(block)
                    assistant_content.append({
                        "type": "tool_use",
                        "id": block.id,
                        "name": block.name,
                        "input": block.input,
                    })

            # Add assistant message to conversation
            self.conversation.add_assistant_message(assistant_content)

            # Yield text if present
            if text_parts:
                yield AgentEvent(type="text", data="\n".join(text_parts))

            # Process tool calls
            if tool_uses:
                for tool_use in tool_uses:
                    # Yield tool call event
                    yield AgentEvent(
                        type="tool_call",
                        data={
                            "name": tool_use.name,
                            "args": tool_use.input,
                        },
                    )

                    # Execute tool
                    result = self.tools.execute(tool_use.name, **tool_use.input)

                    # Yield tool result event
                    yield AgentEvent(
                        type="tool_result",
                        data={
                            "name": tool_use.name,
                            "success": result.success,
                            "output": result.to_content(),
                        },
                    )

                    # Add tool result to conversation
                    self.conversation.add_tool_result(
                        tool_use.id,
                        result.to_content(),
                    )

                # Continue the loop to get Claude's response to tool results
                continue

            # No tool calls - check stop reason
            if response.stop_reason == "end_turn":
                yield AgentEvent(type="end")
                return

            # Unexpected stop reason
            yield AgentEvent(type="end")
            return
