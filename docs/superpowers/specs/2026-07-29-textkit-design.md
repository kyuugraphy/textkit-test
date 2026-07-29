# textkit Design

**Goal:** A small CLI text-analysis tool, built as a pilot project to exercise
the full `superpowers` skillset (writing-plans, executing-plans /
subagent-driven-development, TDD, systematic-debugging,
dispatching-parallel-agents, code review, finishing-a-development-branch).

**Purpose:** Given a text file, report four independent analyses: word
frequency, longest word(s), palindromic words, and a reading-level estimate.

## Architecture

A small Python package, `textkit/`, with one module per feature plus a
shared tokenizer and a thin CLI entry point. No external dependencies —
stdlib only (`argparse` for the CLI, `re` for tokenization).

## CLI

```
textkit <path-to-file>
```

- Takes exactly one argument: a path to a text file.
- Reads the whole file, runs all four analyses, prints labeled
  human-readable results to stdout.
- File not found / unreadable: print a one-line error to stderr, exit code 1
  (no stack trace).
- Empty file: each analysis reports its own "nothing found" case gracefully
  (no crash, no division by zero).

## Shared Tokenization Rule

Words are lowercased and stripped of punctuation before frequency,
longest-word, and palindrome analysis (e.g. `"Don't"` → `dont`,
`"word,"` → `word`). This is case-insensitive and punctuation-insensitive
throughout.

**Known limitation:** punctuation stripping uses `string.punctuation`
(ASCII only). Non-ASCII punctuation — curly quotes/smart apostrophes
(`'` `'` `"` `"`), em/en dashes, etc. — is not stripped, so a word wrapped
in smart quotes or using a curly apostrophe won't tokenize the same as its
ASCII-punctuated form. Accepted as out of scope for this pilot; textkit
targets ASCII-punctuated plain text.

## Components

### `textkit/tokenize.py`
`tokenize(text: str) -> list[str]`
Lowercases, strips punctuation, splits on whitespace. Shared by word-freq,
longest-word, and palindrome modules.

### `textkit/word_freq.py`
`top_words(words: list[str], n: int = 10) -> list[tuple[str, int]]`
Counts word occurrences. Returns the top 10, sorted by count descending,
then alphabetically for ties.

### `textkit/longest_word.py`
`longest_words(words: list[str]) -> list[str]`
Returns *all* words tied for longest length, sorted alphabetically. (No
information is discarded on ties.)

### `textkit/palindromes.py`
`find_palindromes(words: list[str]) -> list[str]`
Returns the unique set of words, minimum 3 letters, that read the same
forwards and backwards, sorted alphabetically. Each distinct palindrome is
listed once regardless of how many times it appears in the text.

### `textkit/readability.py`
`reading_score(text: str) -> float`
Computes a simplified Flesch Reading Ease score:

```
206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
```

- Sentences are split on `.`, `!`, `?`.
- Syllables are counted with a naive vowel-cluster heuristic (count
  contiguous vowel groups in a word, minimum 1 per word).
- This module works from the raw text directly, not the tokenized word
  list, because it needs sentence boundaries that tokenizing into words
  would destroy.

### `textkit/cli.py`
`main()`
- Parses the file path argument.
- Reads the file (handles not-found / unreadable errors).
- Calls all four analyses and prints labeled output.
- The only module that touches the filesystem or does I/O.

## Data Flow

`cli.py` reads the file once → raw text. Text is tokenized once via
`tokenize()`, producing a word list reused by word-freq, longest-word, and
palindromes. `readability.py` operates on the raw text directly. Every
analysis function is pure (data in, data out) — no shared mutable state, no
I/O inside analysis modules.

## Error Handling

- File not found / unreadable: caught in `cli.py`, one-line message to
  stderr, exit code 1.
- Empty input: each analysis function returns an empty/neutral result
  rather than crashing; `cli.py` prints "No words found" style messages
  for empty sections.

## Testing

Every module gets its own test file with hand-derived expected values (per
`test-driven-development` and `writing-good-tests`) — no mocks needed
anywhere, since everything is pure string/list processing except `cli.py`.
`cli.py` gets a thin integration test using a fixture text file.

```
tests/
  test_tokenize.py
  test_word_freq.py
  test_longest_word.py
  test_palindromes.py
  test_readability.py
  test_cli.py
```

## Out of Scope (YAGNI)

- No JSON output, no output format flags.
- No subcommands or feature-selection flags — always runs all four analyses.
- No configurable top-N, minimum palindrome length, etc. — values are fixed
  per this spec.
- No stdin input support — file path argument only.
