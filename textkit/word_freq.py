from collections import Counter


def top_words(words: list[str], n: int = 10) -> list[tuple[str, int]]:
    counts = Counter(words)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:n]
