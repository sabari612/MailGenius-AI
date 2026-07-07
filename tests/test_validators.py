"""Tests for input validators."""

from utils.validators import is_valid_email, sanitize_filename, validate_required_text


class TestEmailValidation:
    def test_valid_email(self):
        assert is_valid_email("user@example.com") is True

    def test_invalid_email(self):
        assert is_valid_email("not-an-email") is False
        assert is_valid_email("") is False


class TestRequiredText:
    def test_valid_text(self):
        assert validate_required_text("hello", "Field") is None

    def test_empty_text(self):
        assert validate_required_text("", "Field") == "Field is required."

    def test_min_length(self):
        assert validate_required_text("a", "Field", min_length=3) == "Field must be at least 3 characters."


class TestSanitizeFilename:
    def test_removes_unsafe_chars(self):
        assert sanitize_filename('report<>:".pdf') == "report____.pdf"

    def test_empty_returns_untitled(self):
        assert sanitize_filename("") == "untitled"
