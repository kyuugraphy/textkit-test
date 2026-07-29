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
    except (OSError, UnicodeDecodeError) as e:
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
