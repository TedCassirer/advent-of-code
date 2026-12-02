# Advent of Code

My Python solutions for [Advent of Code](https://adventofcode.com/), with a CLI to start new puzzles, check examples, and submit answers.

## Quick start

Install uv 0.13.10 or later. The project requires Python 3.15 or newer, and uv uses Python 3.15 by default. [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/)

Run these commands from the repository root.

```sh
uv sync --locked
uv run aoccas solve -y 2025 -d 1 --example
```

The second command checks both saved answers for 2025 Day 1. Once dependencies are installed, it runs offline and needs no Advent of Code session.

## Solve a puzzle

For commands that fetch data from Advent of Code, set `AOC_SESSION` to the value of your `session` cookie. If the session expires, replace the value and open a fresh terminal. [Session setup guide](https://github.com/wimglenn/advent-of-code-data#quickstart)

1. Create the day's solution and save any available examples.

   ```sh
   uv run aoccas init-challenge
   ```

   Add `--offline` to create just the solution file. Rerunning `init-challenge` keeps existing files. Use `--refresh-examples` when you want to replace the saved fixture with the examples currently available on Advent of Code.

2. Implement `part_a(input)` and `part_b(input)` in `aoc_cas/aoc<year>/day<day>.py`, then check them against the saved examples.

   ```sh
   uv run aoccas solve --example
   ```

3. Run both parts on your personal input. Add `--submit` when you're ready to send the answers.

   ```sh
   uv run aoccas solve
   ```

These commands default to today's date in New York. Pass `-y YEAR -d DAY` to choose a different puzzle.

### Edit a saved example

Each example in `tests/fixtures/<year>/<day>.txt` contains the input followed by two lines for the expected answers to Parts A and B. Use `-` to skip checking a part. Separate multiple examples with a line containing `===`. See the [2025 Day 1 fixture](tests/fixtures/2025/1.txt).

If a puzzle's examples use different settings, define `example_part_a(input)` or `example_part_b(input)` in the solution module. Pytest and `aoccas solve --example` use these functions when available.

### Run from VS Code

Open the repository folder and use **Python: Select Interpreter** to pick `.venv`. Open a newly generated solution and choose **Run Python File**. It checks the saved examples first, then runs both parts on your personal input, even if an example answer differs. If there are no saved examples, it goes straight to personal input. To run from a terminal, use the generated module's year and day.

```sh
uv run python -m aoc_cas.aoc2026.day3
```

### Use the `aoc` plugin

With `AOC_SESSION` set, run your input through the `cas` plugin. Keep `--no-submit` to preview the results.

```sh
uv run aoc -y 2025 -d 1 --plugins cas --no-submit
```

## Run the checks

The test suite uses local fixtures. CI runs the checks on Python 3.15.

```sh
uv run --locked pytest
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked pyright
```

Pytest prints one line per puzzle file, with one result symbol per example. Use `-v` to see example names and `--collect-only` to see the year, day, and example hierarchy.

```sh
uv run pytest tests/fixtures/2026
uv run pytest tests/fixtures/2026/1.txt
uv run pytest tests/fixtures/2026/2.txt::example_3
```

The 2020 Day 15 and Day 23 Part B examples are excluded from the default pytest run because they take longer. Run them with `uv run pytest -m slow`.
