#!/usr/bin/env python3
from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]
_BOOKS = {
    2: ("public/drafting-2", "website/src/content-2", "sync-second-book.mjs"),
    3: ("public/drafting-3", "website/src/content-3", "sync-third-book.mjs"),
}
_CHAPTER = re.compile(r"^chapter\s+(\d+)", re.IGNORECASE)


def drafts_by_number(folder: Path) -> dict[int, Path]:
    return {int(m.group(1)): p for p in folder.glob("*.md") if (m := _CHAPTER.match(p.name))}


def stale_chapters(drafts: Path, copies: Path) -> list[int]:
    stale = []
    for number, draft in sorted(drafts_by_number(drafts).items()):
        copy = copies / f"chapter-{number:02d}.md"
        if not copy.exists() or copy.read_bytes() != draft.read_bytes():
            stale.append(number)
    return stale


class SiteCopiesMatchDrafts(unittest.TestCase):
    def test_committed_copies_are_current(self):
        for book, (drafts, copies, sync) in _BOOKS.items():
            with self.subTest(book=book):
                self.assertTrue(drafts_by_number(_REPO / drafts), f"no chapters in {drafts}")
                stale = stale_chapters(_REPO / drafts, _REPO / copies)
                self.assertEqual(
                    stale, [], f"book {book}: stale site copies. Run node website/scripts/{sync}")

    def test_changed_and_missing_copies_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            drafts, copies = Path(tmp) / "drafts", Path(tmp) / "copies"
            drafts.mkdir()
            copies.mkdir()
            for number in (1, 2, 3):
                (drafts / f"Chapter {number} — Title.md").write_text(f"text {number}")
            (copies / "chapter-01.md").write_text("text 1")
            (copies / "chapter-02.md").write_text("older text")
            self.assertEqual(stale_chapters(drafts, copies), [2, 3])


if __name__ == "__main__":
    unittest.main()
