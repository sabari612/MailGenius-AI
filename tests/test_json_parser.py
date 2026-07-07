"""Tests for JSON parsing utilities."""

from utils.json_parser import extract_json, safe_get_score


class TestExtractJson:
    def test_parses_raw_json(self):
        result = extract_json('{"score": 90}')
        assert result == {"score": 90}

    def test_parses_code_block(self):
        text = 'Here is the result:\n```json\n{"score": 85}\n```'
        result = extract_json(text)
        assert result["score"] == 85

    def test_parses_embedded_json(self):
        text = 'Analysis complete. {"risk_level": "Low"} End.'
        result = extract_json(text)
        assert result["risk_level"] == "Low"

    def test_returns_none_for_invalid(self):
        assert extract_json("not json at all") is None


class TestSafeGetScore:
    def test_from_dict(self):
        assert safe_get_score({"clarity": {"score": 88}}, "clarity") == 88

    def test_from_int(self):
        assert safe_get_score({"grammar": 95}, "grammar") == 95

    def test_default(self):
        assert safe_get_score({}, "missing", default=50) == 50
