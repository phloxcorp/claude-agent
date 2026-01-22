"""Terminal output formatting utilities."""

from typing import Any


class Colors:
    """ANSI color codes for terminal output."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright foreground colors
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"


class Formatter:
    """Utility class for formatting terminal output."""

    @staticmethod
    def user_prompt() -> str:
        """Return the user input prompt."""
        return f"{Colors.BOLD}{Colors.GREEN}You:{Colors.RESET} "

    @staticmethod
    def assistant_label() -> str:
        """Return the assistant response label."""
        return f"{Colors.BOLD}{Colors.BLUE}Claude:{Colors.RESET} "

    @staticmethod
    def tool_call(name: str, args: dict[str, Any]) -> str:
        """Format a tool call for display."""
        args_str = ", ".join(f"{k}={repr(v)[:50]}" for k, v in args.items())
        return f"{Colors.DIM}[Tool: {name}({args_str})]{Colors.RESET}"

    @staticmethod
    def tool_result(name: str, success: bool, output: str) -> str:
        """Format a tool result for display."""
        status_color = Colors.GREEN if success else Colors.RED
        status = "success" if success else "error"

        # Truncate long output
        if len(output) > 500:
            output = output[:500] + f"\n... ({len(output) - 500} more characters)"

        return (
            f"{Colors.DIM}[{name} {status_color}{status}{Colors.RESET}"
            f"{Colors.DIM}]{Colors.RESET}\n"
            f"{Colors.BRIGHT_BLACK}{output}{Colors.RESET}"
        )

    @staticmethod
    def error(message: str) -> str:
        """Format an error message."""
        return f"{Colors.RED}Error: {message}{Colors.RESET}"

    @staticmethod
    def warning(message: str) -> str:
        """Format a warning message."""
        return f"{Colors.YELLOW}Warning: {message}{Colors.RESET}"

    @staticmethod
    def info(message: str) -> str:
        """Format an info message."""
        return f"{Colors.CYAN}{message}{Colors.RESET}"

    @staticmethod
    def success(message: str) -> str:
        """Format a success message."""
        return f"{Colors.GREEN}{message}{Colors.RESET}"

    @staticmethod
    def dim(message: str) -> str:
        """Format dimmed text."""
        return f"{Colors.DIM}{message}{Colors.RESET}"
