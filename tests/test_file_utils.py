"""Tests for file utilities."""


from utils.file_utils import read_json_file, read_text_file, timestamp_slug, write_json_file


class TestFileUtils:
    def test_read_write_json(self, tmp_path):
        path = tmp_path / "data.json"
        write_json_file(path, {"key": "value"})
        data = read_json_file(path)
        assert data["key"] == "value"

    def test_read_json_missing_file(self, tmp_path):
        assert read_json_file(tmp_path / "missing.json") == []

    def test_read_text_file(self, tmp_path):
        path = tmp_path / "file.txt"
        path.write_text("hello", encoding="utf-8")
        assert read_text_file(path) == "hello"

    def test_timestamp_slug_format(self):
        slug = timestamp_slug()
        assert len(slug) == 15
        assert "_" in slug
