from textkit.tokenize import tokenize


def test_tokenize_lowercases_and_strips_punctuation():
    assert tokenize("Hello, World!") == ["hello", "world"]


def test_tokenize_strips_apostrophes_without_splitting_the_word():
    assert tokenize("Don't stop") == ["dont", "stop"]


def test_tokenize_empty_string_returns_empty_list():
    assert tokenize("") == []
