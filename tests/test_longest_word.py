from textkit.longest_word import longest_words


def test_longest_words_returns_single_longest_word():
    assert longest_words(["cat", "dog", "apple"]) == ["apple"]


def test_longest_words_returns_all_ties_sorted_alphabetically():
    assert longest_words(["cat", "dogs", "frog"]) == ["dogs", "frog"]


def test_longest_words_deduplicates_repeated_longest_word():
    assert longest_words(["wow", "wow", "hi"]) == ["wow"]


def test_longest_words_empty_list_returns_empty_list():
    assert longest_words([]) == []
