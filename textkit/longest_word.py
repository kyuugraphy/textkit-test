def longest_words(words: list[str]) -> list[str]:
    if not words:
        return []
    max_len = max(len(word) for word in words)
    return sorted({word for word in words if len(word) == max_len})
