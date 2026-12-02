import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest
from aocd.examples import Example
from click.testing import CliRunner

from aoc_cas.cli import main


@pytest.fixture
def checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    template = Path(__file__).resolve().parents[1] / "challenge_template.txt"
    (tmp_path / template.name).write_bytes(template.read_bytes())
    (tmp_path / "aoc_cas").mkdir()
    monkeypatch.chdir(tmp_path / "aoc_cas")
    monkeypatch.setattr("aoc_cas.cli.Puzzle", lambda *_: pytest.fail("The command tried to contact Advent of Code"))
    return tmp_path


@pytest.mark.parametrize(("expected", "exit_code"), [("2", 0), ("3", 1)])
def test_solve_checks_saved_examples_offline(checkout: Path, expected: str, exit_code: int) -> None:
    fixture = checkout / "tests" / "fixtures" / "2015" / "1.txt"
    fixture.parent.mkdir(parents=True)
    fixture.write_text(f"((\n{expected}\n-", encoding="utf-8")

    result = CliRunner().invoke(main, ["solve", "-y", "2015", "-d", "1", "--example"])

    assert result.exit_code == exit_code, result.output
    assert f"[Part A] Actual: 2 - Expected: {expected}" in result.output
    assert "[Part B]" not in result.output


def test_example_mode_rejects_submission(checkout: Path) -> None:
    result = CliRunner().invoke(main, ["solve", "--example", "--submit"])

    assert result.exit_code == 2
    assert "Choose either --example or --submit" in result.output


def test_solve_uses_puzzle_example_settings(checkout: Path) -> None:
    fixture = Path(__file__).parent / "fixtures" / "2020" / "9.txt"
    saved_fixture = checkout / "tests" / "fixtures" / "2020" / fixture.name
    saved_fixture.parent.mkdir(parents=True)
    saved_fixture.write_bytes(fixture.read_bytes())

    result = CliRunner().invoke(main, ["solve", "-y", "2020", "-d", "9", "--example"])

    assert result.exit_code == 0, result.output
    assert "[Part A] Actual: 127 - Expected: 127" in result.output
    assert "[Part B] Actual: 62 - Expected: 62" in result.output


@pytest.mark.parametrize("expected", ["5", "4", None])
def test_generated_puzzle_runs_saved_examples_and_personal_input(
    checkout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], expected: str | None
) -> None:
    result = CliRunner().invoke(main, ["init-challenge", "-y", "2026", "-d", "3", "--offline"])
    assert result.exit_code == 0, result.output

    fixture = checkout / "tests" / "fixtures" / "2026" / "3.txt"
    if expected is not None:
        fixture.parent.mkdir(parents=True)
        fixture.write_text(f"saved\n{expected}\nSAVED", encoding="utf-8")

    monkeypatch.setattr("aoc_cas.util.load_module", lambda *_: SimpleNamespace(part_a=len, part_b=str.upper))

    def puzzle(year: int, day: int) -> SimpleNamespace:
        assert (year, day) == (2026, 3)
        return SimpleNamespace(input_data="personal")

    monkeypatch.setattr("aoc_cas.util.Puzzle", puzzle)
    monkeypatch.chdir(checkout.parent)
    runpy.run_path(str(checkout / "aoc_cas" / "aoc2026" / "day3.py"), run_name="__main__")

    examples, real_input = capsys.readouterr().out.split("Real data input")
    if expected is None:
        assert "No saved examples for 2026 Day 3." in examples
    else:
        assert f"{'✅' if expected == '5' else '❌'} [Part A] Actual: 5 - Expected: {expected}" in examples
        assert "✅ [Part B] Actual: SAVED - Expected: SAVED" in examples
    assert "[Part A] 8" in real_input
    assert "[Part B] PERSONAL" in real_input


def test_init_preserves_existing_solution_and_fixture(checkout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    runner = CliRunner()
    command = ["init-challenge", "-y", "2026", "-d", "2"]
    result = runner.invoke(main, [*command, "--offline"])
    solution = checkout / "aoc_cas" / "aoc2026" / "day2.py"
    fixture = checkout / "tests" / "fixtures" / "2026" / "2.txt"
    assert result.exit_code == 0, result.output
    assert solution.is_file()
    assert not fixture.exists()

    examples = [Example("new data", "0")]
    expected_fixture = "new data\n0\n-"
    with monkeypatch.context() as patch:
        patch.setattr("aoc_cas.cli.Puzzle", lambda *_: SimpleNamespace(examples=examples))
        result = runner.invoke(main, command)
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == expected_fixture

    solution.write_text("# My solution\n", encoding="utf-8")
    saved_fixture = "saved data\n9\n-"
    fixture.write_text(saved_fixture, encoding="utf-8")
    result = runner.invoke(main, command)
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == saved_fixture

    monkeypatch.setattr("aoc_cas.cli.Puzzle", lambda *_: SimpleNamespace(examples=examples))
    result = runner.invoke(main, [*command, "--refresh-examples"])
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == expected_fixture
    assert solution.read_text(encoding="utf-8") == "# My solution\n"

    monkeypatch.setattr("aoc_cas.cli.Puzzle", lambda *_: SimpleNamespace(examples=[]))
    result = runner.invoke(main, [*command, "--refresh-examples"])
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == expected_fixture
