#!/usr/bin/env python3
import argparse
import glob as _glob
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_quote_speakers import credited_names  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

CLEARED: dict[str, str] = {
    "the first open source model to catch up and surpass GPT-4":
        "wJwTlvb_TSo (Eugene Cheah) — in tape as 'surpass gpd 4'; ASR error, "
        "book is correct. Read 2026-09-18.",
    "you do not need a billion dollars to compete with the big labs":
        "wJwTlvb_TSo (Eugene Cheah) — in tape as 'compete with the big laps'; "
        "ASR error, book is correct. Read 2026-09-18.",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default="public/drafting/Chapter *.md")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 if any credited span is unmatched and not cleared")
    a = ap.parse_args()

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        spans_path = tf.name
    proc = subprocess.run(
        [sys.executable, str(HERE / "verify_prose_quotes.py"),
         "--glob", a.glob, "--json", spans_path],
        cwd=REPO, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout[-2000:])
        print(proc.stderr[-2000:])
        print("verify_prose_quotes.py failed; cannot judge attribution without "
              "its span set")
        return 1

    spans = json.loads(Path(spans_path).read_text())
    files = {Path(p).name: Path(p).read_text(encoding="utf-8")
             for p in _glob.glob(str(REPO / a.glob))}

    flagged, cleared, unlocatable = [], 0, 0
    for sp in spans:
        text = files.get(sp["file"], "")
        i = text.find(sp["quote"][:60])
        if i < 0:
            unlocatable += 1
            continue
        lead = text[max(0, i - 220):i]
        tail = text[i + len(sp["quote"]):i + len(sp["quote"]) + 130]
        names = credited_names(lead, tail)
        if not names:
            continue
        reason = next((r for k, r in CLEARED.items() if sp["quote"].startswith(k)), None)
        if reason:
            cleared += 1
            continue
        flagged.append((sp["file"], names[-2:], sp["quote"]))

    for f, names, q in flagged:
        print(f"  {f}\n    credited to : {names}\n    quote       : {q[:150]}\n"
              f"    and appears in NO transcript\n")

    print(f"{len(spans)} unmatched span(s) · {len(flagged)} credited and uncleared "
          f"· {cleared} cleared by name · {unlocatable} unlocatable")
    if unlocatable:
        print("WARNING: some spans could not be relocated in their file, so their "
              "attribution was never checked.")
    return 1 if ((flagged or unlocatable) and a.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
