import string


def tokenize(text: str) -> list[str]:
    lowered = text.lower()
    stripped = lowered.translate(str.maketrans("", "", string.punctuation))
    return stripped.split()
