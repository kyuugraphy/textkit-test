# textkit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build textkit, a stdlib-only Python CLI that reads a text file and reports word frequency, longest word(s), palindromes, and a reading-level estimate.

**Architecture:** A small Python package (`textkit/`) with one pure, dependency-free module per feature (`tokenize`, `word_freq`, `longest_word`, `palindromes`, `readability`) plus a thin `cli.py` that is the only module doing file I/O or printing. Every module is independently testable with hand-derived expected values — no mocks.

**Tech Stack:** Python 3.10+, stdlib only (`argparse`, `re`, `string`, `collections.Counter`), pytest ≥7.0 (for the `pythonpath` ini option), no packaging/install step required for local testing.

## Global Constraints

- No external dependencies — stdlib only, in both the package and the tests.
- Package layout: flat `textkit/` package + `tests/` directory (no `src/` layer).
- Tokenization: lowercase, then strip punctuation via `str.translate` + `string.punctuation` (not regex-splitting on non-alphanumerics) — `"Don't"` → `dont`, `"word,"` → `word`. This exact function is shared by word-freq, longest-word, and palindromes.
- Word frequency: top 10, sorted by count descending, ties broken alphabetically ascending.
- Longest word: return **all** words tied for the max length, deduplicated, sorted alphabetically.
- Palindromes: unique words, minimum 3 letters, that equal their own reverse, sorted alphabetically.
- Readability: simplified Flesch Reading Ease — `206.835 - 1.015*(word_count/sentence_count) - 84.6*(syllable_count/word_count)`. Sentences split on `.`, `!`, `?`. Syllables counted via a vowel-cluster heuristic (`[aeiouy]+` groups), minimum 1 per word. Operates on raw text, not the tokenized word list, because it needs sentence boundaries.
- CLI: `python -m textkit.cli <path>` — exactly one positional argument, always runs all four analyses, human-readable output to stdout.
- Error handling: file not found / unreadable → one-line message to stderr, exit code 1, no stack trace. Empty input → each analysis returns an empty/neutral result; `cli.py` prints a graceful "nothing found" message rather than crashing.
- Every function is pure (data in, data out) except `cli.py`, which is the only place touching the filesystem, `sys.argv`, or `print`.

---

### Task 1: Project scaffolding + tokenize module

**Files:**
- Create: `pyproject.toml`
- Create: `textkit/__init__.py`
- Create: `textkit/tokenize.py`
- Test: `tests/test_tokenize.py`

**Interfaces:**
- Produces: `tokenize(text: str) -> list[str]` in `textkit/tokenize.py` — lowercases, strips punctuation, splits on whitespace. Used by Tasks 2, 3, 4, and 6.

- [ ] **Step 1: Project scaffolding**

Create `pyproject.toml`:

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
```

Create `textkit/__init__.py` (empty file).

Create `tests/__init__.py`? — **No**, do not create this file. Leaving `tests/` without an `__init__.py` lets pytest's rootdir-insertion mechanism work correctly alongside the `pythonpath` ini option.

- [ ] **Step 2: Write the failing test**

Create `tests/test_tokenize.py`:

```python
from textkit.tokenize import tokenize


def test_tokenize_lowercases_and_strips_punctuation():
    assert tokenize("Hello, World!") == ["hello", "world"]


def test_tokenize_strips_apostrophes_without_splitting_the_word():
    assert tokenize("Don't stop") == ["dont", "stop"]


def test_tokenize_empty_string_returns_empty_list():
    assert tokenize("") == []
```

- [ ] **Step 3: Run test to verify it fails**

Run: `pytest tests/test_tokenize.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textkit.tokenize'` (or `ImportError`) — `textkit/tokenize.py` does not exist yet.

- [ ] **Step 4: Write minimal implementation**

Create `textkit/tokenize.py`:

```python
import string


def tokenize(text: str) -> list[str]:
    lowered = text.lower()
    stripped = lowered.translate(str.maketrans("", "", string.punctuation))
    return stripped.split()
```

- [ ] **Step 5: Run test to verify it passes**

Run: `pytest tests/test_tokenize.py -v`
Expected: PASS (3/3 passing)

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml textkit/__init__.py textkit/tokenize.py tests/test_tokenize.py
git commit -m "feat: add project scaffolding and tokenize module"
```

---

### Task 2: Word frequency

**Files:**
- Create: `textkit/word_freq.py`
- Test: `tests/test_word_freq.py`

**Interfaces:**
- Consumes: nothing from other modules (takes a plain `list[str]` of already-tokenized words).
- Produces: `top_words(words: list[str], n: int = 10) -> list[tuple[str, int]]` in `textkit/word_freq.py`. Used by Task 6 (`cli.py`).

- [ ] **Step 1: Write the failing test**

Create `tests/test_word_freq.py`:

```python
from textkit.word_freq import top_words


def test_top_words_counts_and_sorts_by_frequency_descending():
    words = ["a", "b", "a"]
    assert top_words(words, n=10) == [("a", 2), ("b", 1)]


def test_top_words_breaks_ties_alphabetically():
    words = ["b", "a"]
    assert top_words(words, n=10) == [("a", 1), ("b", 1)]


def test_top_words_respects_n_limit_after_sorting():
    words = ["c", "b", "a"]
    assert top_words(words, n=2) == [("a", 1), ("b", 1)]


def test_top_words_empty_list_returns_empty_list():
    assert top_words([], n=10) == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_word_freq.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textkit.word_freq'`

- [ ] **Step 3: Write minimal implementation**

Create `textkit/word_freq.py`:

```python
from collections import Counter


def top_words(words: list[str], n: int = 10) -> list[tuple[str, int]]:
    counts = Counter(words)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:n]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_word_freq.py -v`
Expected: PASS (4/4 passing)

- [ ] **Step 5: Commit**

```bash
git add textkit/word_freq.py tests/test_word_freq.py
git commit -m "feat: add word frequency analysis"
```

---

### Task 3: Longest word

**Files:**
- Create: `textkit/longest_word.py`
- Test: `tests/test_longest_word.py`

**Interfaces:**
- Consumes: nothing from other modules (takes a plain `list[str]` of already-tokenized words).
- Produces: `longest_words(words: list[str]) -> list[str]` in `textkit/longest_word.py`. Used by Task 6 (`cli.py`).

- [ ] **Step 1: Write the failing test**

Create `tests/test_longest_word.py`:

```python
from textkit.longest_word import longest_words


def test_longest_words_returns_single_longest_word():
    assert longest_words(["cat", "dog", "apple"]) == ["apple"]


def test_longest_words_returns_all_ties_sorted_alphabetically():
    assert longest_words(["cat", "dogs", "frog"]) == ["dogs", "frog"]


def test_longest_words_deduplicates_repeated_longest_word():
    assert longest_words(["wow", "wow", "cat"]) == ["wow"]


def test_longest_words_empty_list_returns_empty_list():
    assert longest_words([]) == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_longest_word.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textkit.longest_word'`

- [ ] **Step 3: Write minimal implementation**

Create `textkit/longest_word.py`:

```python
def longest_words(words: list[str]) -> list[str]:
    if not words:
        return []
    max_len = max(len(word) for word in words)
    return sorted({word for word in words if len(word) == max_len})
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_longest_word.py -v`
Expected: PASS (4/4 passing)

- [ ] **Step 5: Commit**

```bash
git add textkit/longest_word.py tests/test_longest_word.py
git commit -m "feat: add longest word analysis"
```

---

### Task 4: Palindromes

**Files:**
- Create: `textkit/palindromes.py`
- Test: `tests/test_palindromes.py`

**Interfaces:**
- Consumes: nothing from other modules (takes a plain `list[str]` of already-tokenized words).
- Produces: `find_palindromes(words: list[str]) -> list[str]` in `textkit/palindromes.py`. Used by Task 6 (`cli.py`).

- [ ] **Step 1: Write the failing test**

Create `tests/test_palindromes.py`:

```python
from textkit.palindromes import find_palindromes


def test_find_palindromes_returns_palindromic_words_sorted():
    assert find_palindromes(["level", "cat", "noon"]) == ["level", "noon"]


def test_find_palindromes_excludes_words_under_three_letters():
    assert find_palindromes(["a", "bb", "xyz"]) == []


def test_find_palindromes_deduplicates_repeated_palindrome():
    assert find_palindromes(["level", "level", "noon"]) == ["level", "noon"]


def test_find_palindromes_empty_list_returns_empty_list():
    assert find_palindromes([]) == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_palindromes.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textkit.palindromes'`

- [ ] **Step 3: Write minimal implementation**

Create `textkit/palindromes.py`:

```python
def find_palindromes(words: list[str]) -> list[str]:
    return sorted({word for word in words if len(word) >= 3 and word == word[::-1]})
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_palindromes.py -v`
Expected: PASS (4/4 passing)

- [ ] **Step 5: Commit**

```bash
git add textkit/palindromes.py tests/test_palindromes.py
git commit -m "feat: add palindrome detection"
```

---

### Task 5: Readability score

**Files:**
- Create: `textkit/readability.py`
- Test: `tests/test_readability.py`

**Interfaces:**
- Consumes: `tokenize(text: str) -> list[str]` from `textkit/tokenize.py` (Task 1).
- Produces: `reading_score(text: str) -> float` in `textkit/readability.py`. Used by Task 6 (`cli.py`).

- [ ] **Step 1: Write the failing test**

Create `tests/test_readability.py`:

```python
import pytest

from textkit.readability import reading_score


def test_reading_score_empty_text_returns_zero():
    assert reading_score("") == 0.0


def test_reading_score_two_one_syllable_words_one_sentence():
    # words=["cat","sat"], sentence_count=1, syllables: cat=1, sat=1 -> total=2
    # 206.835 - 1.015*(2/1) - 84.6*(2/2) = 206.835 - 2.03 - 84.6 = 120.205
    assert reading_score("Cat sat.") == pytest.approx(120.205)


def test_reading_score_single_word_no_terminal_punctuation():
    # words=["hi"], sentence_count=1 (no . ! ? in text, whole text is one sentence)
    # syllables: hi -> vowel group "i" -> 1
    # 206.835 - 1.015*(1/1) - 84.6*(1/1) = 206.835 - 1.015 - 84.6 = 121.22
    assert reading_score("Hi") == pytest.approx(121.22)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_readability.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textkit.readability'`

- [ ] **Step 3: Write minimal implementation**

Create `textkit/readability.py`:

```python
import re

from textkit.tokenize import tokenize

_VOWEL_GROUP_RE = re.compile(r"[aeiouy]+")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+")


def _count_syllables(word: str) -> int:
    groups = _VOWEL_GROUP_RE.findall(word)
    return max(1, len(groups))


def _count_sentences(text: str) -> int:
    return len([chunk for chunk in _SENTENCE_SPLIT_RE.split(text) if chunk.strip()])


def reading_score(text: str) -> float:
    words = tokenize(text)
    if not words:
        return 0.0

    word_count = len(words)
    sentence_count = _count_sentences(text)
    syllable_count = sum(_count_syllables(word) for word in words)

    return (
        206.835
        - 1.015 * (word_count / sentence_count)
        - 84.6 * (syllable_count / word_count)
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_readability.py -v`
Expected: PASS (3/3 passing)

- [ ] **Step 5: Commit**

```bash
git add textkit/readability.py tests/test_readability.py
git commit -m "feat: add reading-level score"
```

---

### Task 6: CLI wiring

**Files:**
- Create: `textkit/cli.py`
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes:
  - `tokenize(text: str) -> list[str]` from `textkit/tokenize.py` (Task 1)
  - `top_words(words: list[str], n: int = 10) -> list[tuple[str, int]]` from `textkit/word_freq.py` (Task 2)
  - `longest_words(words: list[str]) -> list[str]` from `textkit/longest_word.py` (Task 3)
  - `find_palindromes(words: list[str]) -> list[str]` from `textkit/palindromes.py` (Task 4)
  - `reading_score(text: str) -> float` from `textkit/readability.py` (Task 5)
- Produces:
  - `format_output(word_counts: list[tuple[str, int]], longest: list[str], palindromes: list[str], score: float) -> str` in `textkit/cli.py` — pure formatting function, no I/O.
  - `main() -> None` in `textkit/cli.py` — reads `sys.argv`, does file I/O, prints, exits.

- [ ] **Step 1: Write the failing test**

Create `tests/test_cli.py`:

```python
import sys

import pytest

from textkit.cli import format_output, main


def test_format_output_lists_words_longest_and_palindromes():
    output = format_output(
        word_counts=[("cat", 2), ("dog", 1)],
        longest=["extraordinary"],
        palindromes=["level", "noon"],
        score=65.3,
    )
    assert "Word Frequency (top 10):" in output
    assert "  cat: 2" in output
    assert "  dog: 1" in output
    assert "Longest word(s) (13 letters): extraordinary" in output
    assert "Palindromes: level, noon" in output
    assert "Reading level (Flesch Reading Ease): 65.3" in output


def test_format_output_handles_empty_results_gracefully():
    output = format_output(word_counts=[], longest=[], palindromes=[], score=0.0)
    assert "(no words found)" in output
    assert "Longest word(s): (no words found)" in output
    assert "Palindromes: (none found)" in output


def test_main_reads_file_and_prints_all_four_sections(tmp_path, capsys, monkeypatch):
    sample = tmp_path / "sample.txt"
    sample.write_text("Level cat noon. Extraordinary word here!")
    monkeypatch.setattr(sys, "argv", ["textkit", str(sample)])

    main()

    captured = capsys.readouterr()
    assert "Word Frequency (top 10):" in captured.out
    assert "Palindromes: level, noon" in captured.out
    assert "extraordinary" in captured.out.lower()


def test_main_missing_file_prints_error_and_exits_1(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["textkit", "/no/such/file.txt"])

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "Error" in captured.err
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'textkit.cli'`

- [ ] **Step 3: Write minimal implementation**

Create `textkit/cli.py`:

```python
import argparse
import sys

from textkit.longest_word import longest_words
from textkit.palindromes import find_palindromes
from textkit.readability import reading_score
from textkit.tokenize import tokenize
from textkit.word_freq import top_words


def format_output(
    word_counts: list[tuple[str, int]],
    longest: list[str],
    palindromes: list[str],
    score: float,
) -> str:
    lines = ["Word Frequency (top 10):"]
    if word_counts:
        for word, count in word_counts:
            lines.append(f"  {word}: {count}")
    else:
        lines.append("  (no words found)")

    lines.append("")
    if longest:
        length = len(longest[0])
        lines.append(f"Longest word(s) ({length} letters): {', '.join(longest)}")
    else:
        lines.append("Longest word(s): (no words found)")

    lines.append("")
    if palindromes:
        lines.append(f"Palindromes: {', '.join(palindromes)}")
    else:
        lines.append("Palindromes: (none found)")

    lines.append("")
    lines.append(f"Reading level (Flesch Reading Ease): {score:.1f}")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(prog="textkit", description="Analyze a text file.")
    parser.add_argument("path", help="Path to the text file to analyze")
    args = parser.parse_args()

    try:
        with open(args.path, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"Error: could not read file '{args.path}': {e}", file=sys.stderr)
        sys.exit(1)

    words = tokenize(text)
    output = format_output(
        word_counts=top_words(words),
        longest=longest_words(words),
        palindromes=find_palindromes(words),
        score=reading_score(text),
    )
    print(output)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli.py -v`
Expected: PASS (4/4 passing)

- [ ] **Step 5: Run the full suite**

Run: `pytest -v`
Expected: PASS (22/22 passing across all 6 test files)

- [ ] **Step 6: Commit**

```bash
git add textkit/cli.py tests/test_cli.py
git commit -m "feat: wire up CLI entry point"
```

---

## Manual Smoke Test (optional, after Task 6)

```bash
printf "The level cat sat on the noon mat. The extraordinary cat sat again!" > /tmp/sample.txt
python -m textkit.cli /tmp/sample.txt
```

Expected: all four sections print with no errors, `level` and `noon` appear under Palindromes, `extraordinary` appears under Longest word(s).
