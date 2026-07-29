def find_palindromes(words: list[str]) -> list[str]:
    return sorted({word for word in words if len(word) >= 3 and word == word[::-1]})
