#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[3]
_PLAIN = _REPO / "99_Meta" / "transcripts" / "plain"


_NEGATIONS = {"not", "no", "never", "nor", "none", "nobody", "nothing", "neither", "without",
              "cannot", "hardly"}


def is_negation(token: str) -> bool:
    return token in _NEGATIONS or token.endswith("n't")


def subseq_match(quote_tokens: list[str], body_tokens: list[str], max_gap: int = 3) -> bool:
    if not quote_tokens:
        return False
    first = quote_tokens[0]
    starts = [i for i, w in enumerate(body_tokens) if w == first]
    for st in starts:
        qi, bi, ok = 0, st, True
        while qi < len(quote_tokens):
            gap = 0
            while bi < len(body_tokens) and body_tokens[bi] != quote_tokens[qi]:
                gap += 1
                drops_negation = is_negation(body_tokens[bi])
                bi += 1
                if gap > max_gap or drops_negation:
                    ok = False
                    break
            if not ok or bi >= len(body_tokens):
                ok = False
                break
            qi += 1
            bi += 1
        if ok:
            return True
    return False


def norm(t: str) -> str:
    t = (t.replace("’", "'").replace("‘", "'")
          .replace("“", '"').replace("”", '"')
          .replace("—", " ").replace("–", " ").replace("-", " "))
    return re.sub(r"[^a-z0-9' ]+", " ", re.sub(r"\s+", " ", t).lower()).strip()


_TITLE_LABEL = re.compile(r"\btitles?\b|\bsubtitle\b|\btitled\b")


def quoted_spans(text: str, min_words: int) -> list[tuple[str, int, int]]:
    out = []
    for m in re.finditer(r'[“"]([^”"]{1,300})[”"]', text):
        q = m.group(1)
        if (len(q) >= 20 and len(q.split()) >= min_words
                and "\n\n" not in q and "\n#" not in q):
            out.append((q, text.count("\n", 0, m.start()) + 1, m.start()))
    return out


def load_titles(videos: Path) -> list[list[str]]:
    out = []
    for p in videos.glob("*.md"):
        m = re.match(r"^\d+-[A-Za-z0-9_-]{11}-(.+)$", p.stem)
        if m:
            out.append(norm(m.group(1).replace("-", " ")).split())
    return out


def labelled_title(text: str, offset: int, quote: str, titles: list[list[str]]) -> bool:
    if not _TITLE_LABEL.search(text[max(0, offset - 90):offset].lower()):
        return False
    toks = norm(quote).split()
    return any(subseq_match(toks, t, max_gap=2) for t in titles)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default="public/drafting/Chapter *.md")
    ap.add_argument("--min-words", type=int, default=4)
    ap.add_argument("--max-unmatched", type=int, default=None,
                    help="exit 1 if unmatched exceeds this ceiling (for CI). "
                         "Unmatched has a legitimate nonzero baseline — drifted, "
                         "external and self-quotation — so this catches a RISE, "
                         "not a nonzero count. Pass it per book; the ceilings "
                         "differ and a shared one lets one book absorb the "
                         "other's regressions silently.")
    ap.add_argument("--json", metavar="PATH",
                    help="also write the unmatched spans (full text, not the "
                         "truncated console form) to PATH as JSON, so another "
                         "check can run over exactly THIS span set instead of "
                         "re-deriving its own and silently diverging.")
    ap.add_argument("--report", metavar="PATH",
                    help="write EVERY checked span as JSON: file, line, quote, "
                         "matched, and the video ids of the transcripts it "
                         "matched. The book loop reads this to tell which "
                         "sections are anchored.")
    ap.add_argument("--count", action="store_true",
                    help="print COUNT=<unmatched> as the last line, for the "
                         "tiered gate runner")
    args = ap.parse_args()
    chapters = sorted(_REPO.glob(args.glob))
    if not chapters:
        ap.error(f"no chapter matches {args.glob!r}, so there is nothing to check")

    print("[prose] loading transcripts…", flush=True)
    corpus = {p.stem: norm(p.read_text(errors="ignore")) for p in _PLAIN.iterdir() if p.is_file()}
    corpus_tokens = {k: v.split() for k, v in corpus.items()}
    print(f"[prose] {len(corpus)} transcripts loaded")

    hits = misses = 0
    unmatched: list[tuple[str, str]] = []
    skipped: list[tuple[str, str]] = []
    titled: list[tuple[str, str]] = []
    titles = load_titles(_REPO / "01_Videos")
    report: list[dict] = []
    for f in chapters:
        text = f.read_text()
        for q, line, offset in quoted_spans(text, args.min_words):
            if labelled_title(text, offset, q, titles):
                titled.append((f.name, q))
                continue
            frags = [x.strip() for x in re.split(r"\s*(?:\.\.\.|…)\s*", q)]
            frags = [x for x in frags if len(x.split()) >= 4]
            if not frags:
                skipped.append((f.name, q))
                continue
            nfr = [norm(x) for x in frags]
            ids = sorted(k for k, body in corpus.items() if all(fr in body for fr in nfr))
            if not ids:
                toks = [fr.split() for fr in nfr]
                ids = sorted(
                    k for k, btoks in corpus_tokens.items()
                    if all(subseq_match(t, btoks) for t in toks)
                )
            if ids:
                hits += 1
            else:
                misses += 1
                unmatched.append((f.name, q))
            report.append({"file": f.name, "line": line, "quote": q,
                           "matched": bool(ids), "video_ids": ids})

    if args.json:
        import json as _json
        Path(args.json).write_text(_json.dumps(
            [{"file": n, "quote": q} for n, q in unmatched], indent=2))
        print(f"[prose] wrote {len(unmatched)} unmatched span(s) to {args.json}")
    if args.report:
        import json as _json
        Path(args.report).write_text(_json.dumps(report, indent=2, ensure_ascii=False))
        print(f"[prose] wrote {len(report)} checked span(s) to {args.report}")

    print(f"[prose] verbatim in a transcript: {hits}/{hits+misses}")
    if skipped:
        print(f"[prose] {len(skipped)} span(s) too short after elision to check")
    if titled:
        print(f"[prose] {len(titled)} span(s) are labelled talk titles, not speech")
    if unmatched:
        print(f"\nUNMATCHED ({len(unmatched)}) — drifted, external, or self-quotation:")
        for name, q in unmatched:
            print(f"  {name[:34]:36} {q[:90]}")
    if args.max_unmatched is not None and len(unmatched) > args.max_unmatched:
        print(f"\nFAIL — {len(unmatched)} unmatched exceeds the ceiling of "
              f"{args.max_unmatched}. Either a new quote does not appear in any "
              f"transcript, or the ceiling needs a deliberate, reviewed raise.")
        rc = 1
    else:
        rc = 0
    if args.count:
        print(f"COUNT={len(unmatched)}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
