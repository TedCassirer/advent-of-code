from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from aocd.examples import Example

from aoc_cas.fixtures import read_examples
from aoc_cas.util import load_module, solve_example_part

fixtures = Path(__file__).resolve().parent


def pytest_collect_file(file_path: Path, parent: pytest.Collector) -> pytest.File | None:
    year = file_path.parent.name
    if (
        file_path.parent.parent == fixtures
        and len(year) == 4
        and year.startswith("20")
        and year.isdecimal()
        and file_path.suffix == ".txt"
        and file_path.stem.isdecimal()
    ):
        return PuzzleFile.from_parent(parent, path=file_path)
    return None


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    puzzles = sorted((item for item in items if isinstance(item, PuzzleExample)), key=lambda item: item.order)
    ordered = iter(puzzles)
    items[:] = [next(ordered) if isinstance(item, PuzzleExample) else item for item in items]


class PuzzleFile(pytest.File):
    def collect(self) -> Iterator[pytest.Item]:
        slow_part_b = self.path.parent.name == "2020" and self.path.stem in {"15", "23"}
        for index, example in enumerate(read_examples(self.path), start=1):
            name = f"example_{index}"
            if slow_part_b and example.answer_b is not None:
                if example.answer_a is not None:
                    yield PuzzleExample.from_parent(
                        self, name=name, index=index, example=example._replace(answer_b=None)
                    )
                part_b = PuzzleExample.from_parent(
                    self, name=f"{name}_part_b", index=index, example=example._replace(answer_a=None)
                )
                part_b.add_marker(pytest.mark.slow)
                yield part_b
            else:
                yield PuzzleExample.from_parent(self, name=name, index=index, example=example)


class PuzzleExample(pytest.Item):
    def __init__(self, *, example: Example, index: int, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.example = example
        self.index = index

    @property
    def order(self) -> tuple[int, int, int]:
        return int(self.path.parent.name), int(self.path.stem), self.index

    def runtest(self) -> None:
        year, day, index = self.order
        mod = load_module(year, day)
        example = self.example
        if example.answer_a is not None:
            actual = solve_example_part(mod, "a", example.input_data, example.answer_a)
            assert actual == example.answer_a, f"Example {index}, Part A"
        if example.answer_b is not None:
            actual = solve_example_part(mod, "b", example.input_data, example.answer_b)
            assert actual == example.answer_b, f"Example {index}, Part B"

    def reportinfo(self) -> tuple[Path, int, str]:
        return self.path, 0, self.name
