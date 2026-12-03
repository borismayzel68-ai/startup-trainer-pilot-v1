import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from checksum import luhn_valid  # noqa: E402


def test_valid_11_digits():
    assert luhn_valid("79927398713") is True


def test_invalid_11_digits():
    assert luhn_valid("79927398710") is False


def test_empty():
    assert luhn_valid("") is False


def test_spaces_ignored():
    assert luhn_valid("4111 1111 1111 1111") is True


def test_non_digit():
    assert luhn_valid("12a4") is False


def test_single_zero():
    assert luhn_valid("0") is True
