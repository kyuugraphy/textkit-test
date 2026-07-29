# textkit

A small command-line tool that analyzes a text file and reports word frequency, the longest word(s), palindromic words, and a reading-level estimate.

## Overview

Point textkit at any plain text file and it prints four things:

- **Word frequency** — the top 10 most common words
- **Longest word(s)** — every word tied for the longest length
- **Palindromes** — distinct words (3+ letters) that read the same forwards and backwards
- **Reading level** — a simplified Flesch Reading Ease score

It's a single Python package with no third-party dependencies — everything runs from the standard library.

## Built as a superpowers pilot

This project was built to try out the [obra/superpowers](https://github.com/obra/superpowers) Claude Code skillset end-to-end: `brainstorming` → `writing-plans` → `using-git-worktrees` → `subagent-driven-development` (a fresh implementer subagent per task, with `test-driven-development` and task-level code review after each) → a final whole-branch review → `finishing-a-development-branch`. The design spec at [`docs/superpowers/specs/2026-07-29-textkit-design.md`](docs/superpowers/specs/2026-07-29-textkit-design.md) and plan at [`docs/superpowers/plans/2026-07-29-textkit-implementation.md`](docs/superpowers/plans/2026-07-29-textkit-implementation.md) document that process in detail.

## Requirements

- Python 3.10+
- No dependencies to run the tool itself (standard library only)
- [pytest](https://pytest.org) ≥7.0 if you want to run the test suite

## Setup

```bash
git clone https://github.com/kyuugraphy/textkit-test.git
cd textkit-test
```

That's it for running the CLI — no `pip install` needed. If you want to run the tests, create a virtual environment first:

```bash
python -m venv .venv
.venv/Scripts/activate   # Windows
# source .venv/bin/activate   # macOS/Linux
pip install pytest
```

## Usage

```bash
python -m textkit.cli <path-to-file>
```

textkit always runs all four analyses and prints them to stdout. There are no flags or subcommands — point it at a file and read the report.

### Example

Given a file containing:

```
The level cat sat on the mat and watched the noon sun. The cat was
extraordinary. Never odd or even, said the cat, before falling asleep
again on the warm level mat.
```

Running `python -m textkit.cli sample.txt` prints:

```
Word Frequency (top 10):
  the: 6
  cat: 3
  level: 2
  mat: 2
  on: 2
  again: 1
  and: 1
  asleep: 1
  before: 1
  even: 1

Longest word(s) (13 letters): extraordinary

Palindromes: level, noon

Reading level (Flesch Reading Ease): 74.4
```

### Errors

A missing or unreadable file prints a one-line error to stderr and exits with status 1 — no stack trace:

```
$ python -m textkit.cli does-not-exist.txt
Error: could not read file 'does-not-exist.txt': [Errno 2] No such file or directory: 'does-not-exist.txt'
```

An empty file doesn't crash — each section reports gracefully (e.g. `(no words found)`, `(none found)`).

## Running tests

```bash
python -m pytest -v
```

24 tests across 6 files, one per module — no mocks anywhere; everything is tested against real input and hand-derived expected output.

## Known limitations

- **ASCII punctuation only.** Word matching strips `string.punctuation` (ASCII), so curly quotes/smart apostrophes (`'` `'` `"` `"`) from word processors or web pages aren't stripped the same way plain ASCII punctuation is — a word wrapped in smart quotes won't tokenize identically to its ASCII-punctuated form. Documented in the design spec as an accepted limitation for this project's scope.
- No JSON output, no configurable top-N, no stdin input — see the design spec's "Out of Scope" section for the full YAGNI list.

## Project structure

```
textkit/
  __init__.py
  tokenize.py      # shared word-splitting: lowercase + strip punctuation
  word_freq.py     # top_words() — top 10 word frequency count
  longest_word.py  # longest_words() — all words tied for longest
  palindromes.py   # find_palindromes() — palindromic words, 3+ letters
  readability.py   # reading_score() — simplified Flesch Reading Ease
  cli.py           # main() — file I/O, wiring, printing (the only I/O module)

tests/
  test_tokenize.py
  test_word_freq.py
  test_longest_word.py
  test_palindromes.py
  test_readability.py
  test_cli.py

docs/superpowers/
  specs/2026-07-29-textkit-design.md        # design spec
  plans/2026-07-29-textkit-implementation.md # implementation plan
```
