# Advent of Code

My Python solutions for [Advent of Code](https://adventofcode.com/), with a CLI to start new puzzles, check examples, and submit answers.

## Quick start

Install uv 0.13.10 or later. The project defaults to Python 3.15. [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/)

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

Each example in `tests/fixtures/<year>/<day>.txt` contains the input followed by two lines for the expected answers to parts A and B. Use `-` to skip checking a part. Separate multiple examples with a line containing `===`. See the [2025 Day 1 fixture](tests/fixtures/2025/1.txt).

### Run from VS Code

Open the repository folder and use **Python: Select Interpreter** to pick `.venv`. Open a solution with a `__main__` block and choose **Run Python File**. The block determines what runs, and it may fetch data from Advent of Code. You can run the same block from a terminal.

```sh
uv run python -m aoc_cas.aoc2025.day1
```

### Use the `aoc` plugin

With `AOC_SESSION` set, run your input through the `cas` plugin. Keep `--no-submit` to preview the results.

```sh
uv run aoc -y 2025 -d 1 --plugins cas --no-submit
```

## Run the checks

The test suite uses local fixtures. CI runs the checks on Python 3.13, 3.14, and 3.15.

```sh
uv run --locked pytest
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked pyright
```
