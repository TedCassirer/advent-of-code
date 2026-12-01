from datetime import datetime
from pathlib import Path

import click
from aocd.models import Puzzle
from aocd.utils import AOC_TZ, atomic_write_file

from . import plugin
from .fixtures import format_examples, read_examples
from .util import solve_with_input


@click.group()
def main() -> None:
    """Create and run Advent of Code solutions."""


def checkout_root() -> Path:
    cwd = Path.cwd()
    for path in (cwd, *cwd.parents):
        if (path / "challenge_template.txt").is_file() and (path / "aoc_cas").is_dir():
            return path
    raise click.ClickException("Run this command inside the Advent of Code checkout.")


def fixture_path(root: Path, year: int, day: int) -> Path:
    return root / "tests" / "fixtures" / str(year) / f"{day}.txt"


def check_saved_examples(year: int, day: int) -> None:
    path = fixture_path(checkout_root(), year, day)
    try:
        examples = read_examples(path)
    except FileNotFoundError:
        raise click.ClickException(
            f"No saved examples for {year} Day {day}. Run `uv run aoccas init-challenge -y {year} -d {day}` to fetch them."
        ) from None
    except (OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    all_match = True
    for index, example in enumerate(examples, start=1):
        click.echo(f"Example {index}")
        if example.answer_a is None and example.answer_b is None:
            click.echo("No expected answers recorded.")
            continue
        all_match &= solve_with_input(
            year, day, example.input_data, answer_a=example.answer_a, answer_b=example.answer_b, show_input=False
        )
    if not all_match:
        raise click.ClickException("Some example answers did not match.")


@main.command()
@click.option(
    "--year", "-y", type=int, default=lambda: datetime.now(tz=AOC_TZ).year, help="Puzzle year. Defaults to this year."
)
@click.option(
    "--day",
    "-d",
    type=int,
    default=lambda: datetime.now(tz=AOC_TZ).day,
    help="Puzzle day. Defaults to today in New York.",
)
@click.option("--example", "-e", is_flag=True, help="Check saved examples offline.")
@click.option("--submit", "-s", is_flag=True, help="Submit answers for your personal input.")
def solve(year: int, day: int, example: bool, submit: bool) -> None:
    """Run a puzzle against your personal input or saved examples."""
    if example and submit:
        raise click.UsageError("Choose either --example or --submit.")
    if example:
        check_saved_examples(year, day)
        return

    puzzle = Puzzle(year, day)
    print(f"--- {year} Day {day}: {puzzle.title} ---")
    part_a_result, part_b_result = plugin(year=year, day=day, data=puzzle.input_data)
    print(f"PartA: {part_a_result}")
    print(f"PartB: {part_b_result}")
    if submit:
        if part_a_result is not None:
            puzzle.answer_a = part_a_result
        if part_b_result is not None:
            puzzle.answer_b = part_b_result


@main.command()
@click.option(
    "--year", "-y", type=int, default=lambda: datetime.now(tz=AOC_TZ).year, help="Puzzle year. Defaults to this year."
)
@click.option(
    "--day",
    "-d",
    type=int,
    default=lambda: datetime.now(tz=AOC_TZ).day,
    help="Puzzle day. Defaults to today in New York.",
)
@click.option("--offline", is_flag=True, help="Create the solution file without fetching examples.")
@click.option("--refresh-examples", is_flag=True, help="Replace the saved fixture with examples from Advent of Code.")
def init_challenge(year: int, day: int, offline: bool, refresh_examples: bool) -> None:
    """Create a solution file and fetch its examples."""
    if offline and refresh_examples:
        raise click.UsageError("Choose either --offline or --refresh-examples.")

    root = checkout_root()
    year_folder = root / "aoc_cas" / f"aoc{year}"
    year_folder.mkdir(exist_ok=True)
    init_file = year_folder / "__init__.py"
    if not init_file.exists():
        init_file.touch()
    python_file = year_folder / f"day{day}.py"
    template = (root / "challenge_template.txt").read_text(encoding="utf-8")
    source = template.format(day=day, year=year)
    try:
        with python_file.open("x", encoding="utf-8") as solution:
            solution.write(source)
        click.echo(f"Created {python_file.relative_to(root)}")
    except FileExistsError:
        click.echo(f"Kept {python_file.relative_to(root)}")

    if offline:
        return

    path = fixture_path(root, year, day)
    relative_path = path.relative_to(root)
    if path.exists() and not refresh_examples:
        click.echo(f"Kept {relative_path}. Use --refresh-examples to replace it.")
        return
    examples = Puzzle(year, day).examples
    if not examples:
        click.echo("No examples were available to save.")
        return

    contents = format_examples(examples)
    path.parent.mkdir(parents=True, exist_ok=True)
    if refresh_examples:
        atomic_write_file(path, contents)
    else:
        try:
            with path.open("x", encoding="utf-8") as fixture:
                fixture.write(contents)
        except FileExistsError:
            click.echo(f"Kept {relative_path}. Use --refresh-examples to replace it.")
            return
    click.echo(f"Saved examples to {relative_path}")
