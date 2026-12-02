import importlib
from collections.abc import Iterable
from itertools import zip_longest
from pathlib import Path
from types import ModuleType
from typing import Literal

from aocd.examples import Example
from aocd.models import Puzzle

from .fixtures import fixture_path, read_examples


def load_module(year: int, day: int):
    module_name = f"aoc_cas.aoc{year}.day{day}"
    return importlib.import_module(module_name)


def solve_with_real_input_data(year: int, day: int) -> None:
    puzzle = Puzzle(year, day)
    mod = load_module(year, day)
    input_data = puzzle.input_data
    part_a_result = str(mod.part_a(input_data))
    part_b_result = str(mod.part_b(input_data))

    print("\nReal data input\n")
    print(f"[Part A] {part_a_result}")
    print(f"[Part B] {part_b_result}")


def check_example_answers(year: int, day: int, examples: Iterable[Example]) -> bool:
    all_match = True
    for index, example in enumerate(examples, start=1):
        print(f"Example {index}")
        if example.answer_a is None and example.answer_b is None:
            print("No expected answers recorded.")
            continue
        all_match &= solve_with_input(
            year, day, example.input_data, answer_a=example.answer_a, answer_b=example.answer_b, show_input=False
        )
    return all_match


def run_puzzle(year: int, day: int, *, root: Path) -> None:
    try:
        examples = read_examples(fixture_path(root, year, day))
    except FileNotFoundError:
        print(f"No saved examples for {year} Day {day}.")
    else:
        check_example_answers(year, day, examples)
    solve_with_real_input_data(year, day)


def solve_with_example_input(
    year: int,
    day: int,
    *,
    answers_a: Iterable[object] | None = None,
    answers_b: Iterable[object] | None = None,
) -> None:
    puzzle = Puzzle(year, day)
    print("Testing example data")

    puzzle.prose0_path.unlink(missing_ok=True)
    for example, ans_a, ans_b in zip_longest(puzzle.examples, answers_a or (), answers_b or ()):
        solve_with_input(
            year,
            day,
            example.input_data,
            answer_a=ans_a or example.answer_a,
            answer_b=ans_b or example.answer_b,
        )


def example_answer_text(answer: object, expected: object) -> str:
    if isinstance(answer, bool) and str(expected) in ("0", "1"):
        return str(int(answer))
    return str(answer)


def solve_example_part(mod: ModuleType, part: Literal["a", "b"], input_data: str, expected: object) -> str:
    solver = getattr(mod, f"example_part_{part}", None)
    if solver is None:
        solver = getattr(mod, f"part_{part}")
    return example_answer_text(solver(input_data), expected)


def solve_with_input(
    year: int,
    day: int,
    input_data: str,
    *,
    answer_a: object,
    answer_b: object = None,
    show_input: bool = True,
) -> bool:
    mod = load_module(year, day)
    if show_input:
        print(f"\n{input_data}\n")
    matches = True
    if answer_a is not None:
        part_a_result = solve_example_part(mod, "a", input_data, answer_a)
        correct = part_a_result == str(answer_a)
        matches &= correct
        print(f"{'❌✅'[correct]} [Part A] Actual: {part_a_result} - Expected: {answer_a}")
    if answer_b is not None:
        part_b_result = solve_example_part(mod, "b", input_data, answer_b)
        correct = part_b_result == str(answer_b)
        matches &= correct
        print(f"{'❌✅'[correct]} [Part B] Actual: {part_b_result} - Expected: {answer_b}\n")
    return matches
