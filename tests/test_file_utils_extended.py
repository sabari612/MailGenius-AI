"""Extended file utils tests."""

from utils.file_utils import list_text_files


class TestFileUtilsExtended:
    def test_list_text_files(self, tmp_path):
        (tmp_path / "a.txt").write_text("a", encoding="utf-8")
        (tmp_path / "b.txt").write_text("b", encoding="utf-8")
        (tmp_path / "c.pdf").write_text("c", encoding="utf-8")
        files = list_text_files(tmp_path)
        assert len(files) == 2

    def test_list_text_files_missing_dir(self, tmp_path):
        assert list_text_files(tmp_path / "missing") == []
