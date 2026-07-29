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
