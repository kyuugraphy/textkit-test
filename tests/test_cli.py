import sys

import pytest

from textkit.cli import format_output, main


def test_format_output_lists_words_longest_and_palindromes():
    output = format_output(
        word_counts=[("cat", 2), ("dog", 1)],
        longest=["extraordinary"],
        palindromes=["level", "noon"],
        score=65.3,
    )
    assert "Word Frequency (top 10):" in output
    assert "  cat: 2" in output
    assert "  dog: 1" in output
    assert "Longest word(s) (13 letters): extraordinary" in output
    assert "Palindromes: level, noon" in output
    assert "Reading level (Flesch Reading Ease): 65.3" in output


def test_format_output_handles_empty_results_gracefully():
    output = format_output(word_counts=[], longest=[], palindromes=[], score=0.0)
    assert "(no words found)" in output
    assert "Longest word(s): (no words found)" in output
    assert "Palindromes: (none found)" in output


def test_main_reads_file_and_prints_all_four_sections(tmp_path, capsys, monkeypatch):
    sample = tmp_path / "sample.txt"
    sample.write_text("Level cat noon. Extraordinary word here!")
    monkeypatch.setattr(sys, "argv", ["textkit", str(sample)])

    main()

    captured = capsys.readouterr()
    assert "Word Frequency (top 10):" in captured.out
    assert "Palindromes: level, noon" in captured.out
    assert "extraordinary" in captured.out.lower()


def test_main_missing_file_prints_error_and_exits_1(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["textkit", "/no/such/file.txt"])

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "Error" in captured.err


def test_main_invalid_utf8_prints_error_and_exits_1(tmp_path, capsys, monkeypatch):
    sample = tmp_path / "invalid.txt"
    sample.write_bytes(b"\xff\xfe\x00\x01")
    monkeypatch.setattr(sys, "argv", ["textkit", str(sample)])

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "Error" in captured.err
