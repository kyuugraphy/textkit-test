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


def test_top_words_default_n_is_10():
    words = [str(i) for i in range(20)]
    assert len(top_words(words)) == 10
