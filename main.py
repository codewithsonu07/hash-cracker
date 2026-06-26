from hash_utils import compare_hash
from attacks.dictionary import dictionary_attack
from attacks.brute_force import brute_force_attack
from attacks.rules import rule_attack
from utils.logger import setup_logger

from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.progress import (
    Progress, SpinnerColumn, TextColumn, BarColumn,
    TimeElapsedColumn, TimeRemainingColumn, MofNCompleteColumn,
)
from rich import box
from rich.text import Text
from rich.align import Align
from time import time
from datetime import datetime
import os

console = Console(emoji=False)

# Use ASCII-only box styles for legacy Windows compatibility
PANEL_BOX = box.ASCII2
TABLE_BOX = box.ASCII2
logger = setup_logger()

BANNER_ART = r"""
   ___  ___  ___  ___ _   _ ___ ___   _   _ ___ ___ ___ ___
  / __|/ _ \| _ \ __| | | / __| __| /_\ | _ \ __| _ \_ _/ _ \
  \__ \ (_) |   / _|| |_| \__ \ _| / _ \|   / _||   /| | (_) |
  |___/\___/|_|_\___|\___/|___/___/_/ \_\_|_\___|_|_\___\__\_\_

"""


def make_gradient_text(text, colors):
    result = Text()
    n = len(text)
    for i, ch in enumerate(text):
        idx = int(i / n * len(colors))
        if idx >= len(colors):
            idx = len(colors) - 1
        result.append(ch, style=colors[idx])
    return result


def show_banner():
    gradient = make_gradient_text(
        BANNER_ART,
        ["cyan", "bright_cyan", "light_cyan3", "light_steel_blue", "steel_blue", "cyan"]
    )

    subtitle = Text("Cybersecurity Educational Tool - Hash Recovery Suite", style="italic yellow")
    features = Text("  Dictionary Attack  |  Brute Force  |  Rule-Based Attack", style="dim white")

    content = Group(
        Align.center(gradient),
        Align.center(subtitle),
        Text(),
        Align.center(features),
    )

    panel = Panel(
        content,
        box=PANEL_BOX,
        border_style="bright_blue",
        padding=(1, 3),
        title="[bold bright_cyan] >> HASH RECOVERY TOOL [/bold bright_cyan]",
        subtitle=f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M')}[/dim]",
    )
    console.print()
    console.print(panel)
    console.print()


def show_hash_info(target, algo):
    algo_colors = {"MD5": "green", "SHA1": "yellow", "SHA256": "cyan", "SHA512": "magenta"}
    algo_color = algo_colors.get(algo, "white")

    info = Table.grid(padding=(0, 2))
    info.add_column(style="bold", justify="right")
    info.add_column()

    hash_len = len(target)
    expected_map = {"MD5": 32, "SHA1": 40, "SHA256": 64, "SHA512": 128}
    expected = expected_map.get(algo, "?")
    status = "[+]" if hash_len == expected else "[!]"
    status_style = "green" if hash_len == expected else "yellow"

    info.add_row("Hash:", Text(target, style="bold bright_yellow"))
    info.add_row("", "")
    info.add_row("Algorithm:", Text(f" {algo}", style=f"bold {algo_color}"))
    info.add_row("Length:", f"{hash_len} chars  [{status_style}]{status} expected {expected}[/{status_style}]")

    panel = Panel(
        Align.left(info),
        box=PANEL_BOX,
        border_style="steel_blue",
        title="[bold steel_blue] >> Target Hash Info [/bold steel_blue]",
        padding=(1, 2),
    )
    console.print(panel)


def show_menu() -> str:
    console.print()
    console.print(Text(">> ATTACK SELECTION <<", style="bold white"), justify="center")
    console.print()

    table = Table(
        box=TABLE_BOX,
        border_style="bright_blue",
        show_header=True,
        header_style="bold bright_cyan",
        pad_edge=False,
    )
    table.add_column("Option", style="bold", width=8, justify="center")
    table.add_column("Attack", style="bold white", width=22)
    table.add_column("Description", style="dim white")
    table.add_column("Performance", style="", width=12, justify="center")

    table.add_row(" [1]", "Dictionary Attack", "rockyou.txt wordlist", "[green]Fast[/green]")
    table.add_row(" [2]", "Brute Force Attack", "Exhaustive character combos", "[yellow]Slow[/yellow]")
    table.add_row(" [3]", "Rule-Based Attack", "Wordlist + mutations", "[bright_cyan]Medium[/bright_cyan]")
    table.add_row("", "", "", "")
    table.add_row(" [0]", "[bold red]Exit[/bold red]", "Quit the tool", "---", end_section=True)

    console.print(table)
    console.print()

    choice = Prompt.ask(
        "[bold bright_green] >> Choose attack",
        choices=["0", "1", "2", "3"],
        default="1",
        show_choices=False,
    )
    return choice


def save_result(password, target, algo, attack):
    os.makedirs("results", exist_ok=True)
    with open("results/recovered.txt", "a") as f:
        f.write(f"\n{'=' * 60}")
        f.write(f"\nDate:      {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        f.write(f"\nHash:      {target}")
        f.write(f"\nAlgorithm: {algo}")
        f.write(f"\nPassword:  {password}")
        f.write(f"\nAttack:    {attack}")
        f.write(f"\n{'=' * 60}\n")


def make_progress(style, spinner="dots"):
    bright = f"bright_{style}" if style in ["cyan", "magenta", "yellow"] else style
    return Progress(
        SpinnerColumn(spinner_name=spinner, style=style),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40, style=style, pulse_style=bright),
        MofNCompleteColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        console=console,
        transient=True,
    )


def fmt_count(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def run_attack(choice: str, target: str, algo: str):
    attack_name = ""
    result = None
    start_time = time()

    if choice == "1":
        attack_name = "Dictionary"
        words_count = sum(1 for _ in open("data/rockyou.txt", encoding="latin-1", errors="ignore"))
        with make_progress("cyan") as progress:
            desc = f"[bold cyan] Dictionary Attack - {fmt_count(words_count)} words"
            task = progress.add_task(desc, total=words_count)
            result = dictionary_attack(target, algo, progress, task)

    elif choice == "2":
        attack_name = "Brute Force"
        min_len = int(Prompt.ask("[bold yellow] Minimum length", default="1"))
        max_len = int(Prompt.ask("[bold yellow] Maximum length", default="4"))
        with Progress(
            SpinnerColumn(spinner_name="point", style="yellow"),
            TextColumn("[progress.description]{task.description}"),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("[bold yellow] Brute Force - trying combinations...", total=None)
            result = brute_force_attack(target, algo, min_len, max_len, progress, task)

    elif choice == "3":
        attack_name = "Rules"
        words_count = sum(1 for _ in open("data/wordlist.txt", encoding="latin-1", errors="ignore"))
        total_variations = words_count * 9
        with make_progress("magenta") as progress:
            desc = f"[bold magenta] Rule-Based Attack - {fmt_count(total_variations)} variations"
            task = progress.add_task(desc, total=total_variations)
            result = rule_attack(target, algo, progress, task)

    elapsed = time() - start_time
    return result, attack_name, elapsed


def show_result(result, target, algo, attack_name, elapsed):
    console.print()
    if result:
        detail = Table.grid(padding=(0, 2))
        detail.add_column(style="bold white", justify="right")
        detail.add_column()

        detail.add_row("Password:", Text(result, style="bold bright_yellow"))
        detail.add_row("Hash:", Text(target, style="dim"))
        detail.add_row("Algorithm:", Text(f" {algo}", style="cyan"))
        detail.add_row("Attack:", Text(f" {attack_name}", style="magenta"))
        detail.add_row("Time:", Text(f" {elapsed:.2f}s", style="green"))

        content = Group(
            Align.center(Text(" PASSWORD RECOVERED ", style="bold bright_green")),
            Text(),
            Align.center(detail),
        )
        panel = Panel(
            content,
            box=PANEL_BOX,
            border_style="bright_green",
            title="[bold bright_green] SUCCESS [/bold bright_green]",
            padding=(1, 3),
        )
        console.print(panel)
        save_result(result, target, algo, attack_name)
        console.print(Align.center(Text(f"Saved to results/recovered.txt", style="dim italic")))

    else:
        detail = Table.grid(padding=(0, 2))
        detail.add_column(style="bold white", justify="right")
        detail.add_column()

        detail.add_row("Hash:", Text(target, style="dim"))
        detail.add_row("Algorithm:", Text(f" {algo}", style="cyan"))
        detail.add_row("Attack:", Text(f" {attack_name}", style="magenta"))
        detail.add_row("Time:", Text(f" {elapsed:.2f}s", style="yellow"))

        content = Group(
            Align.center(Text(" PASSWORD NOT FOUND ", style="bold red")),
            Text(),
            Align.center(detail),
            Text(),
            Align.center(Text("Try a different attack method or expand your wordlist", style="italic dim")),
        )
        panel = Panel(
            content,
            box=PANEL_BOX,
            border_style="bright_red",
            title="[bold bright_red] FAILED [/bold bright_red]",
            padding=(1, 3),
        )
        console.print(panel)

    console.print()


def show_exit():
    msg = Text()
    msg.append("Thanks for using ", style="dim")
    msg.append("Hash Recovery Tool", style="bold cyan")
    msg.append(" - stay secure!", style="dim")
    console.print()
    console.print(Text("-" * 60, style="steel_blue"))
    console.print(Align.center(msg))
    console.print()


def main():
    try:
        console.clear()
        show_banner()

        target = Prompt.ask("[bold bright_cyan] Enter target hash").strip()
        algo = Prompt.ask(
            "[bold bright_cyan] Algorithm",
            choices=["MD5", "SHA1", "SHA256", "SHA512"],
            default="MD5",
        )

        console.print()
        show_hash_info(target, algo)
        console.print()

        choice = show_menu()

        if choice == "0":
            show_exit()
            return

        logger.info("Attack selected: %s", choice)

        console.print()
        console.print(Text("-" * 60, style="steel_blue"))
        console.print()

        result, attack_name, elapsed = run_attack(choice, target, algo)
        show_result(result, target, algo, attack_name, elapsed)

        again = Prompt.ask(
            "[bold] Run again?",
            choices=["y", "n"],
            default="n",
        )
        if again == "y":
            main()
        else:
            show_exit()

    except KeyboardInterrupt:
        console.print()
        console.print(Align.center(Text(" Interrupted. Exiting...", style="dim italic")))
    except Exception as e:
        logger.error(e)
        console.print()
        panel = Panel(
            Align.center(Text(f" {e}", style="bold red")),
            border_style="bright_red",
            title="[bold red] ERROR [/bold red]",
            padding=(1, 3),
        )
        console.print(panel)


if __name__ == "__main__":
    main()
