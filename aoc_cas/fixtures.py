from collections.abc import Iterable
from pathlib import Path

from aocd.examples import Example

EXAMPLE_SEPARATOR = "\n===\n"


def fixture_path(root: Path, year: int, day: int) -> Path:
    return root / "tests" / "fixtures" / str(year) / f"{day}.txt"


def read_examples(path: Path) -> list[Example]:
    examples = []
    for index, group in enumerate(path.read_text(encoding="utf-8").split(EXAMPLE_SEPARATOR), start=1):
        lines = group.splitlines()
        if len(lines) < 3:
            raise ValueError(f"{path}: example {index} needs input followed by two answer lines")
        *input_lines, answer_a, answer_b = lines
        examples.append(
            Example(
                input_data="\n".join(input_lines),
                answer_a=None if answer_a == "-" else answer_a,
                answer_b=None if answer_b == "-" else answer_b,
            )
        )
    return examples


def format_examples(examples: Iterable[Example]) -> str:
    groups = []
    for example in examples:
        answer_a = "-" if example.answer_a is None else example.answer_a
        answer_b = "-" if example.answer_b is None else example.answer_b
        groups.append(f"{example.input_data}\n{answer_a}\n{answer_b}")
    return EXAMPLE_SEPARATOR.join(groups)
