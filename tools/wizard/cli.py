"""Terminal I/O layer using rich for styled output."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, IntPrompt, FloatPrompt, Confirm


@dataclass
class Choice:
    """A selectable option in a wizard prompt."""

    key: str  # Internal key
    label: str  # Display label
    description: str = ""  # Optional description


class WizardCLI:
    """Handles all terminal I/O with rich formatting."""

    def __init__(self):
        self.console = Console()

    def banner(self):
        """Display the wizard banner."""
        self.console.print()
        self.console.print(
            Panel(
                "[bold cyan]Olympiad-AI Training Wizard[/]\n"
                "[dim]Interactive CLI for building training commands[/]",
                border_style="cyan",
                padding=(1, 2),
            )
        )
        self.console.print()

    def ask_choice(
        self,
        question: str,
        options: list[Choice],
        *,
        default: str | None = None,
    ) -> Choice:
        """Present numbered choices, return selection."""
        self.console.print(f"\n[bold]{question}[/]")

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("num", style="cyan bold", width=4)
        table.add_column("label", style="white")
        table.add_column("desc", style="dim")

        for i, opt in enumerate(options, 1):
            marker = " *" if opt.key == default else ""
            table.add_row(f"  {i}.", opt.label + marker, opt.description)

        self.console.print(table)

        default_idx = None
        if default:
            for i, opt in enumerate(options, 1):
                if opt.key == default:
                    default_idx = str(i)
                    break

        while True:
            raw = Prompt.ask(
                "  Select",
                default=default_idx,
                console=self.console,
            )
            try:
                idx = int(raw) - 1
                if 0 <= idx < len(options):
                    selected = options[idx]
                    self.console.print(f"  [dim]-> {selected.label}[/]")
                    return selected
            except ValueError:
                pass
            self.console.print(f"  [red]Enter 1-{len(options)}[/]")

    def ask_yes_no(self, question: str, default: bool = True) -> bool:
        """Simple yes/no prompt."""
        return Confirm.ask(f"\n{question}", default=default, console=self.console)

    def ask_int(
        self,
        question: str,
        default: int | None = None,
        min_val: int | None = None,
        max_val: int | None = None,
    ) -> int:
        """Ask for an integer value."""
        prompt = f"\n{question}"
        if min_val is not None and max_val is not None:
            prompt += f" [{min_val}-{max_val}]"
        val = IntPrompt.ask(prompt, default=default, console=self.console)
        if min_val is not None and val < min_val:
            self.console.print(f"  [yellow]Clamped to minimum: {min_val}[/]")
            val = min_val
        if max_val is not None and val > max_val:
            self.console.print(f"  [yellow]Clamped to maximum: {max_val}[/]")
            val = max_val
        return val

    def ask_float(
        self,
        question: str,
        default: float | None = None,
    ) -> float:
        """Ask for a float value."""
        return FloatPrompt.ask(f"\n{question}", default=default, console=self.console)

    def ask_string(
        self,
        question: str,
        default: str | None = None,
    ) -> str:
        """Ask for a string value."""
        return Prompt.ask(f"\n{question}", default=default, console=self.console)

    def show_info(self, title: str, body: str):
        """Display an information panel."""
        self.console.print(Panel(body, title=f"[bold]{title}[/]", border_style="blue", padding=(0, 2)))

    def show_warning(self, message: str):
        """Display a warning."""
        self.console.print(f"  [yellow bold]WARNING:[/] {message}")

    def show_error(self, message: str):
        """Display an error."""
        self.console.print(f"  [red bold]ERROR:[/] {message}")

    def show_success(self, message: str):
        """Display success message."""
        self.console.print(f"  [green bold]OK:[/] {message}")

    def section(self, title: str):
        """Display a section header."""
        self.console.print(f"\n[bold cyan]--- {title} ---[/]")

    def show_command(self, command: str, explanations: list[tuple[str, str, str]]):
        """Display the final command with per-flag explanations.

        Args:
            command: The full command string
            explanations: List of (flag, value, explanation) tuples
        """
        self.console.print()
        self.console.print(Panel(
            f"[bold green]{command}[/]",
            title="[bold]Generated Command[/]",
            border_style="green",
            padding=(1, 2),
        ))

        if explanations:
            self.console.print()
            table = Table(
                title="Flag Explanations",
                show_header=True,
                header_style="bold",
                border_style="dim",
            )
            table.add_column("Flag", style="cyan", no_wrap=True)
            table.add_column("Value", style="white")
            table.add_column("Why", style="dim")

            for flag, value, explanation in explanations:
                table.add_row(flag, str(value), explanation)

            self.console.print(table)

    def show_conflicts(self, conflicts: list[tuple[str, str, str]]):
        """Display detected conflicts.

        Args:
            conflicts: List of (severity, description, resolution) tuples
        """
        if not conflicts:
            return

        self.console.print()
        for severity, desc, resolution in conflicts:
            if severity == "error":
                self.console.print(f"  [red bold]ERROR:[/] {desc}")
                self.console.print(f"         [dim]Fix: {resolution}[/]")
            elif severity == "warning":
                self.console.print(f"  [yellow bold]WARNING:[/] {desc}")
                self.console.print(f"           [dim]{resolution}[/]")
            else:
                self.console.print(f"  [blue]INFO:[/] {desc}")

    def show_stage_table(self):
        """Display the curriculum stage overview."""
        table = Table(title="Curriculum Stages", border_style="dim")
        table.add_column("Stage", style="cyan", width=8)
        table.add_column("Name", style="white")
        table.add_column("Focus", style="dim")

        stages = [
            ("0", "Two-Digit Addition", "Baseline arithmetic"),
            ("1", "Format Only", "Learn <S>...</S> <A>...</A> structure"),
            ("2", "Arithmetic", "All ops, scaling, PEMDAS (22 substages)"),
            ("3", "Fractions", "Simplify, add, sub, mul, div (20+ substages)"),
            ("4", "Decimals", "Place value, conversions, operations"),
            ("5", "Pre-Algebra", "Variables, simple equations"),
            ("6", "Algebra", "Linear, quadratic, systems"),
            ("7", "Number Theory", "Divisibility, primes, GCD/LCM, modular"),
            ("8", "Combinatorics", "Counting, permutations, combinations"),
            ("9", "Geometry", "Shapes, area, coordinates"),
            ("10", "Advanced Math", "Functions, sequences, series"),
            ("11", "Competition (AMC)", "Word problems (60%)"),
            ("12", "Competition (AIME)", "Full difficulty"),
        ]

        for stage_id, name, focus in stages:
            table.add_row(stage_id, name, focus)

        self.console.print()
        self.console.print(table)
