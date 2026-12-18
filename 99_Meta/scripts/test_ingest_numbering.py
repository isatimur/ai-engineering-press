"""Does a new note get the next free number, not one reserved for a skipped talk?

The channel inventory numbers every missing talk up front. Under a caption
rate limit most fetches are skipped, and the talk that gets through used to
keep a number about 73 past the end. These cases need no network: they build a
note folder in a temp dir and check the numbering rule alone.

Run:  cd 99_Meta/scripts && python3 test_ingest_numbering.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_ai_engineer_videos import Video, next_note_number, number_at_write_time  # noqa: E402


def video(index):
    return Video(id="abcdefghijk", title="t", url="u", description="", duration_string="",
                 duration_seconds=None, playlist_index=index, view_count=None)


class Numbering(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        for name in ("001-aaaaaaaaaaa-a.md", "002-bbbbbbbbbbb-b.md", "1750-ccccccccccc-c.md"):
            (self.dir / name).write_text("note\n")

    def test_next_number_is_one_past_the_highest(self):
        self.assertEqual(next_note_number(self.dir), 1751)

    def test_number_reserved_past_the_end_moves_down(self):
        # The case from 2026-12-08: inventory said 1824, disk ends at 1750.
        self.assertEqual(number_at_write_time(video(1824), self.dir).playlist_index, 1751)

    def test_number_already_next_is_kept(self):
        # A full bulk run where every fetch succeeds keeps its numbers.
        self.assertEqual(number_at_write_time(video(1751), self.dir).playlist_index, 1751)

    def test_lower_number_is_never_moved(self):
        # Re-ingesting an old talk must not renumber it upward.
        self.assertEqual(number_at_write_time(video(2), self.dir).playlist_index, 2)

    def test_empty_folder_starts_at_one(self):
        self.assertEqual(next_note_number(Path(tempfile.mkdtemp())), 1)

    def test_files_without_a_number_are_ignored(self):
        (self.dir / "README.md").write_text("x\n")
        self.assertEqual(next_note_number(self.dir), 1751)


if __name__ == "__main__":
    unittest.main()
