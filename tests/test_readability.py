import pytest

from textkit.readability import reading_score


def test_reading_score_empty_text_returns_zero():
    assert reading_score("") == 0.0


def test_reading_score_two_one_syllable_words_one_sentence():
    # words=["cat","sat"], sentence_count=1, syllables: cat=1, sat=1 -> total=2
    # 206.835 - 1.015*(2/1) - 84.6*(2/2) = 206.835 - 2.03 - 84.6 = 120.205
    assert reading_score("Cat sat.") == pytest.approx(120.205)


def test_reading_score_single_word_no_terminal_punctuation():
    # words=["hi"], sentence_count=1 (no . ! ? in text, whole text is one sentence)
    # syllables: hi -> vowel group "i" -> 1
    # 206.835 - 1.015*(1/1) - 84.6*(1/1) = 206.835 - 1.015 - 84.6 = 121.22
    assert reading_score("Hi") == pytest.approx(121.22)
