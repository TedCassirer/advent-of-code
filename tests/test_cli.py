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


def test_init_preserves_existing_solution_and_fixture(checkout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    runner = CliRunner()
    command = ["init-challenge", "-y", "2026", "-d", "2"]
    result = runner.invoke(main, [*command, "--offline"])
    solution = checkout / "aoc_cas" / "aoc2026" / "day2.py"
    fixture = checkout / "tests" / "fixtures" / "2026" / "2.txt"
    assert result.exit_code == 0, result.output
    assert "solve_with_example_input(year=2026, day=2)" in solution.read_text(encoding="utf-8")
    assert not fixture.exists()

    solution.write_text("# My solution\n", encoding="utf-8")
    fixture.parent.mkdir(parents=True)
    fixture.write_text("saved data\n9\n-", encoding="utf-8")
    result = runner.invoke(main, command)
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == "saved data\n9\n-"

    monkeypatch.setattr("aoc_cas.cli.Puzzle", lambda *_: SimpleNamespace(examples=[Example("new data", "0")]))
    result = runner.invoke(main, [*command, "--refresh-examples"])
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == "new data\n0\n-"
    assert solution.read_text(encoding="utf-8") == "# My solution\n"

    monkeypatch.setattr("aoc_cas.cli.Puzzle", lambda *_: SimpleNamespace(examples=[]))
    result = runner.invoke(main, [*command, "--refresh-examples"])
    assert result.exit_code == 0, result.output
    assert fixture.read_text(encoding="utf-8") == "new data\n0\n-"
