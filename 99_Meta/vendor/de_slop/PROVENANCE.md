# Vendored: de-slop surface-tell detector

`flag_slop.py` is a verbatim copy. Do not edit it here — edit it upstream and
re-vendor, or the next refresh silently reverts the change.

| | |
|---|---|
| Upstream | https://github.com/isatimur/de-slop |
| File | `scripts/flag_slop.py` |
| Version | 0.7.3, plus the unreleased curly-quote fix |
| Commit | `2cb3e73338cdec816a2342669f10b34cfed2fd2a` |
| sha256 | `2a3f835d9a372d862a325d13f8af420f849ab3a292f630affce4baac59befe2d` |

`99_Meta/prose-slop.json` carries the same sha256, and
`check_prose_slop.py` compares the two on every run. A refresh that changes
the detector's rules therefore has to be acknowledged in the config file, in
the same commit, rather than moving every band under a gate nobody re-read.

## Why vendored rather than installed

The detector imports only the standard library, so a copy costs one file and
no resolver. de-slop is not on PyPI, so the alternative is fetching a raw URL
at gate time — a network call and a supply-chain surface inside a check whose
whole job is to be trustworthy offline.

## Refreshing it

```bash
cd /path/to/de-slop && git pull
cp scripts/flag_slop.py <lab>/99_Meta/vendor/de_slop/flag_slop.py
shasum -a 256 <lab>/99_Meta/vendor/de_slop/flag_slop.py   # paste into prose-slop.json
python3 99_Meta/scripts/check_prose_slop.py               # read what moved before committing
```

Expect bands to move. The detector's rule set grows, so a refresh is a prose
review, not a dependency bump.

## State of this copy

Re-vendored 2026-12-18 from upstream `main` at `2cb3e73`. The copy before it
was `05bd7da`, the head of upstream PR #23, taken ahead of the merge so the
gate would not fail on a markdown table. #23 has landed (v0.7.1), and `main`
has since added curly-quote handling: the detector reads ‘ ’ “ ” as straight
marks, and a quoted word no longer hides a less-like/more-like reframe.

Bands before and after the refresh are identical on the gated prose: 49 files,
1,362 paragraphs, 312 surface tells, 0 weak or fail.
