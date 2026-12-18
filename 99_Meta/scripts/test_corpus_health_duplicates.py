import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "corpus_health.py"

NOTE = """---
video_id: "{vid}"
transcript_status: auto_en_orig
summary: "A real summary, so the boilerplate counter stays quiet."
---
# {vid}
"""


class CorpusHealthCase(unittest.TestCase):
    def build(self, names: list[str]) -> Path:
        root = Path(self.tmp.name)
        (root / "01_Videos").mkdir(parents=True)
        (root / "99_Meta" / "transcripts" / "plain").mkdir(parents=True)
        desc = []
        for name in names:
            vid = name.split("-", 2)[1]
            (root / "01_Videos" / name).write_text(NOTE.format(vid=vid))
            (root / "99_Meta" / "transcripts" / "plain" / f"{vid}.txt").write_text("words")
            desc.append('{"id": "%s"}' % vid)
        (root / "99_Meta" / "video-descriptions.jsonl").write_text("\n".join(desc))
        scripts = root / "99_Meta" / "scripts"
        scripts.mkdir(parents=True, exist_ok=True)
        copy = scripts / "corpus_health.py"
        copy.write_text(SCRIPT.read_text())
        return copy

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_health(self, names: list[str], *args: str) -> subprocess.CompletedProcess:
        copy = self.build(names)
        return subprocess.run([sys.executable, "-I", str(copy), *args],
                              capture_output=True, text=True)

    def test_clean_corpus_passes(self):
        r = self.run_health([
            "001-aaaaaaaaaaa-first-talk.md",
            "002-bbbbbbbbbbb-second-talk.md",
        ])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("duplicate video ids:     0", r.stdout)

    def test_duplicate_id_fails(self):
        r = self.run_health([
            "001-aaaaaaaaaaa-first-talk.md",
            "007-aaaaaaaaaaa-first-talk.md",
        ])
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("duplicate video ids:     1", r.stdout)
        self.assertIn("aaaaaaaaaaa", r.stdout)
        self.assertIn("001-aaaaaaaaaaa-first-talk.md", r.stdout)
        self.assertIn("007-aaaaaaaaaaa-first-talk.md", r.stdout)

    def test_duplicate_fails_without_strict(self):
        r = self.run_health([
            "001-aaaaaaaaaaa-first-talk.md",
            "007-aaaaaaaaaaa-first-talk.md",
        ])
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)

    def test_backfill_debt_alone_does_not_fail(self):
        root = Path(self.tmp.name)
        copy = self.build(["001-aaaaaaaaaaa-first-talk.md"])
        (root / "99_Meta" / "transcripts" / "plain" / "aaaaaaaaaaa.txt").unlink()
        loose = subprocess.run([sys.executable, "-I", str(copy)],
                               capture_output=True, text=True)
        strict = subprocess.run([sys.executable, "-I", str(copy), "--strict"],
                                capture_output=True, text=True)
        self.assertEqual(loose.returncode, 0, loose.stdout)
        self.assertEqual(strict.returncode, 1, strict.stdout)


if __name__ == "__main__":
    unittest.main()
