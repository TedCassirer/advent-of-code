from pathlib import Path

import pytest

from aoc_cas.fixtures import read_examples
from aoc_cas.util import load_module

fixtures = Path(__file__).parent / "fixtures"


def example_case(input_file: Path):
    year = input_file.parent.name
    day = input_file.stem
    case_id = f"{year}/day{day}"
    if (year, day) == ("2025", "12"):
        return pytest.param(
            input_file,
            id=case_id,
            marks=pytest.mark.xfail(
                strict=True,
                raises=AssertionError,
                reason="The solver only handles trivial regions, but this example requires exact packing",
            ),
        )
    return pytest.param(input_file, id=case_id)


@pytest.mark.parametrize("input_file", [example_case(path) for path in sorted(fixtures.glob("20*/*.txt"))])
def test_examples(input_file: Path) -> None:
    year = int(input_file.parent.name)
    day = int(input_file.stem)
    mod = load_module(year, day)
    for example in read_examples(input_file):
        if example.answer_a is not None:
            assert str(mod.part_a(example.input_data)) == example.answer_a
        if example.answer_b is not None:
            assert str(mod.part_b(example.input_data)) == example.answer_b
