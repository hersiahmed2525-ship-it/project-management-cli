"""Validation and formatting helpers."""
import logging
import re

from rich.console import Console
from rich.table import Table

logger = logging.getLogger(__name__)
console = Console()


def validate_email(value: str) -> bool:
    """Lightweight email validation."""
    return bool(
        re.match(
            r"^[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@"
            r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+"
            r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$",
            value,
        )
    )


def print_table(title: str, columns: list, rows: list) -> None:
    """Render rows using rich Table."""
    table = Table(title=title, show_lines=False)
    for col in columns:
        table.add_column(col, style="cyan", no_wrap=True)
    for row in rows:
        table.add_row(*[str(c) for c in row]) # * is list unpacking
    console.print(table)


def status_color(status: str) -> str:
    """Return rich color for a task status."""
    return {"done": "green", "in-progress": "yellow", "pending": "red"}.get(status, "white")