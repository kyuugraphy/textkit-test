from textkit.palindromes import find_palindromes


def test_find_palindromes_returns_palindromic_words_sorted():
    assert find_palindromes(["level", "cat", "noon"]) == ["level", "noon"]


def test_find_palindromes_excludes_words_under_three_letters():
    assert find_palindromes(["a", "bb", "xyz"]) == []


def test_find_palindromes_deduplicates_repeated_palindrome():
    assert find_palindromes(["level", "level", "noon"]) == ["level", "noon"]


def test_find_palindromes_empty_list_returns_empty_list():
    assert find_palindromes([]) == []
