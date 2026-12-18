import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "99_Meta" / "scripts"))
PACK = ROOT / "05_Book_Ideas" / "First Serious Synthesis Pack.md"
BUILD_MARKER = "Transcript status mix: **"


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args],
                          capture_output=True, text=True).stdout


def tracked_changes() -> list[str]:
    return [ln[3:] for ln in git("status", "--porcelain").splitlines()
            if ln and not ln.startswith("??")]


def main() -> int:
    if tracked_changes() and "--allow-dirty" not in sys.argv:
        print("SKIP: working tree is dirty; this test rewrites generated files.")
        print("      Commit or stash first, then re-run, or pass --allow-dirty.")
        return 0

    import ingest_ai_engineer_videos as ingest

    overview = (ROOT / "99_Meta" / "Channel Overview.md").read_text()
    m = re.search(r"^- Latest completed batch: `([^`]+)`", overview, re.M)
    if not m:
        print("FAIL: could not read the batch name off Channel Overview.md")
        return 1
    batch = m.group(1)

    subprocess.run([str(ROOT / "99_Meta/scripts/build_book_synthesis.py")],
                   check=True, capture_output=True)
    checks = [("build_book_synthesis writes the pack", BUILD_MARKER in PACK.read_text())]

    ingest.rebuild_corpus_artifacts([], batch)
    checks.append(("ingest rebuild leaves it standing", BUILD_MARKER in PACK.read_text()))

    others = [c for c in tracked_changes()
              if "Synthesis Pack" not in c and not c.endswith(".py")]
    checks.append(("ingest rewrites its own artifacts byte-identically", not others))
    if others:
        print(f"  unexpected diffs: {others}")

    for label, ok in checks:
        print(f"  {'ok ' if ok else 'BAD'} {label}")
    passed = all(ok for _, ok in checks)
    print("\n  ALL CORRECT:", passed)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
