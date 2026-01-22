"""Command-line interface for the Claude agent."""

import sys

from .agent import Agent, AgentEvent
from .config import Config
from .utils.formatting import Formatter


def print_help() -> None:
    """Print help message."""
    help_text = """
Claude Agent CLI - Available Commands:

  /help     - Show this help message
  /reset    - Reset conversation history
  /exit     - Exit the CLI
  /quit     - Same as /exit

Tips:
  - Use natural language to ask Claude to perform tasks
  - Claude can read files, list directories, search patterns,
    write files, edit files, and run bash commands
  - Claude will automatically use tools when needed

Examples:
  - "List the files in the current directory"
  - "Read the contents of pyproject.toml"
  - "Search for 'def main' in all Python files"
  - "Create a new file called test.py with a hello world program"
"""
    print(Formatter.info(help_text))


def process_command(command: str, agent: Agent) -> bool:
    """Process a CLI command.

    Args:
        command: The command (with leading /)
        agent: The agent instance

    Returns:
        True if should continue, False if should exit
    """
    cmd = command.lower().strip()

    if cmd in ("/exit", "/quit"):
        print(Formatter.info("Goodbye!"))
        return False

    if cmd == "/reset":
        agent.reset()
        print(Formatter.success("Conversation reset."))
        return True

    if cmd == "/help":
        print_help()
        return True

    print(Formatter.warning(f"Unknown command: {command}. Type /help for available commands."))
    return True


def handle_event(event: AgentEvent) -> None:
    """Handle an agent event for display.

    Args:
        event: The event to handle
    """
    if event.type == "text":
        print(f"{Formatter.assistant_label()}{event.data}")

    elif event.type == "tool_call":
        print(Formatter.tool_call(event.data["name"], event.data["args"]))

    elif event.type == "tool_result":
        print(Formatter.tool_result(
            event.data["name"],
            event.data["success"],
            event.data["output"],
        ))

    elif event.type == "error":
        print(Formatter.error(event.data))


def main() -> None:
    """Main entry point for the CLI."""
    print(Formatter.info("Claude Agent CLI"))
    print(Formatter.dim("Type /help for available commands, /exit to quit.\n"))

    # Initialize agent
    try:
        config = Config.from_env()
        agent = Agent(config)
    except ValueError as e:
        print(Formatter.error(str(e)))
        sys.exit(1)

    # REPL loop
    while True:
        try:
            user_input = input(Formatter.user_prompt()).strip()

            if not user_input:
                continue

            # Handle commands
            if user_input.startswith("/"):
                if not process_command(user_input, agent):
                    break
                continue

            # Process user input through agent
            for event in agent.process_user_input(user_input):
                handle_event(event)

            print()  # Add blank line after response

        except KeyboardInterrupt:
            print(Formatter.info("\nUse /exit to quit."))
            continue

        except EOFError:
            print(Formatter.info("\nGoodbye!"))
            break


if __name__ == "__main__":
    main()
