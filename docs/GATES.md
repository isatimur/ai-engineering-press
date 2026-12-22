# Gates

Every standing check in The Lab, what it catches, and — the part that was
missing — **where it actually runs**. Eight checks exist that no workflow and
no runner invokes. Eleven CI gate steps have never executed, eight of them
labelled "(blocking)".

Verified 2026-11-14 by reading the workflow files and one live run of each.

## The headline: CI was green and checked nothing, until 2026-12-14

`evidence-gates.yml` carries every anchor gate. Each step is conditioned on
`steps.guard.outputs.enabled == 'true'`, which requires a `CORPUS_SSH_KEY`
secret with read access to the private transcripts mirror.

**Armed 2026-12-14.** The secret is the private half of a read-only deploy key
on `isatimur/ai-engineer-corpus-transcripts`, titled "evidence-gates CI". It
reads that one repo and nothing else. The plan had been a personal access token
named `CORPUS_TOKEN`; a deploy key gives CI less power and does not depend on a
person's account. To rotate it, add a new read-only deploy key on the mirror
and replace the secret.

The history below is why the rule "treat green as not run" exists. Before that
date, on every push the job skipped all eleven gate steps — eight "(blocking)", two
"(ceiling)", one "(advisory)" — and reports **success**. The latest run shows
`Is the transcript corpus reachable? -> success`, then 16 `-> skipped` (the
eleven gates plus checkout, corpus checkout, the corpus-present assertion,
setup-python and the failure-issue step), then `gates: success`.

This is not neglect — it is documented in ROADMAP under 2026-09-17, because the
gates resolve quotes against a 26 MB gitignored corpus a runner cannot see. The
problem is that a dormant gate and a passing gate look identical on a pull
request. **If `CORPUS_SSH_KEY` is ever removed, treat a green check as "not
run" again.** The guard step prints a notice when it skips.

## Where each check runs

| Check | Catches | Runs in |
|---|---|---|
| `verify_ledger.py` | a ledger quote that is not word for word on the tape near its time, or an anchor that cannot be read | evidence-gates *(dormant)* · integrity runner |
| `verify_prose_quotes.py` | a chapter quote in no transcript | evidence-gates *(dormant)* · integrity runner |
| `check_quote_speakers.py` | a quote credited to the wrong person | evidence-gates *(dormant)* |
| `check_title_quotes.py` | a talk title printed as speech | evidence-gates *(dormant)* |
| `check_credited_unmatched.py` | a named credit matching no tape | evidence-gates *(dormant)* |
| `check_dropped_quotes_in_prose.py` | a quote the ledger dropped, still in prose | evidence-gates *(dormant)* |
| `check_agenda_quotes.py` | a quote that announces a talk instead of arguing | **nothing** |
| `check_label_quotes.py` | a quoted phrase in entry prose that misattributes | **nothing** |
| `check_questioner_quotes.py` | words spoken by the questioner, not the speaker | **nothing** |
| `check_support_levels.py` | a support level the evidence does not carry | **nothing** |
| `check_time_bound_evidence.py` | evidence true when spoken, maybe not now | **nothing** |
| `check_truncated_negation.py` | a quote that lost a "not" at its left edge | **nothing** |
| `check_claim_staleness.py` | claims resting only on older talks | **nothing** |
| `check_spans.py` | judge-flagged spans absent from the corpus | **nothing** |
| `check_book_consistency.py` | cross-chapter contradictions | book-consistency.yml |
| `corpus_health.py` | backfill debt; **duplicate video ids (always fails)** | ingest-channel.yml |
| `check_note_frontmatter.py` | malformed note frontmatter | ingest-channel.yml |
| `check_diagram_sync.py` | a figure whose source moved past its render | diagrams-check.yml |
| `commit_regenerated.sh` | a regen job republishing a stale derived value | stats-regen.yml · evidence-regen.yml |
| `check_prose_slop.py` | a published paragraph that reads as AI slop | prose-gate.yml · script-tests.yml |
| `check_no_comments.py` | a comment or docstring in tracked source (Python, TS/JS, shell, YAML, CSS) | no-comments.yml |
| `test_site_copies_match_drafts.py` | a Book 2 or Book 3 chapter edited without re-syncing its site copy, which lets website tests pass on old text | script-tests.yml |
| `scripts/test_*.py`, `99_Meta/scripts/test_*.py`, `99_Meta/scripts/anchor/test_*.py` | the controls above, actually executed | script-tests.yml |

`scripts/check_claims_integrity.py` describes itself as "one command for every
quote-fidelity check". Without flags it runs two of them. For Book 2,
`--gates` runs thirteen (next section).

## Book 2: tiered gates

Added 2026-12-02 for the book loop (`docs/designs/book-loop.md`, Stage 0). One
command runs every Book 2 gate, the same way on the laptop and in CI:

```bash
python3 scripts/check_claims_integrity.py --book 2 --gates
```

Each gate has a tier:

* **invariant** must pass: exit 0 is a pass, exit 1 a fail.
* **count** prints `COUNT=<n>` as its last line, and `n` must not exceed its
  ceiling in `scripts/book2_baseline.json`.
* **advisory** is recorded only.

**A gate that does not run is a failed gate, in every tier.** That covers a
traceback, an unexpected exit code, a glob that matches no chapter, a ledger
with no Claims, a missing `COUNT=` line, and a count gate with no ceiling.

| Gate | Script | Tier | Day 0 (2026-12-02) |
|---|---|---|---|
| ledger anchors | `verify_ledger.py` | invariant | 88/88 resolve |
| artifact anchors | `verify_artifact_anchors.py` | invariant | none in Book 2 |
| prose quotes verbatim | `verify_prose_quotes.py` | count | 10 |
| quote speakers | `check_quote_speakers.py` | invariant | 0 |
| title as speech | `check_title_quotes.py` | invariant | 0 |
| credited but unmatched | `check_credited_unmatched.py` | invariant | 0 |
| agenda quotes | `check_agenda_quotes.py` | count | 1 |
| label quotes | `check_label_quotes.py` | count | 0 |
| questioner quotes | `check_questioner_quotes.py` | count | 1 |
| time-bound evidence | `check_time_bound_evidence.py` | count | 0 |
| truncated negation | `check_truncated_negation.py` | count | 2 |
| support levels | `check_support_levels.py` | advisory | 12 |
| dropped quotes | `check_dropped_quotes_in_prose.py` | advisory | 0 |

The day-0 run found one real gate defect. `check_quote_speakers.py` flagged two
correct Christopher Lovejoy quotes, because his talk's slug carries no speaker
and the transcript spells his name "ljy". The check now also reads the opening
of the note's Summary, which names the presenter.

**2026-12-07: the prose cap is 0.** None of the ten unmatched quotes was
invented. Six were real speech that ASR spelled differently ("surpass GPD 4",
"big laps", "KH Academy"); the prose now quotes only the words the tape holds.
Four were checker defects in `verify_prose_quotes.py`, now fixed and tested:

* A length floor inside the span regex skipped a short quote ("root node")
  and paired its closing mark with the next opening mark, so the author's own
  words were checked as speech. The same shift hid a real, drifted Patel quote.
* A talk title the prose labels as one ("the talk's own title, …") was checked
  as speech. It is now set aside, but only if it matches a real talk title.
  Book 1's one labelled title moved from "matched" to "title".

The other count gates were read against the tape the same day. The agenda
quote (claim 9) was real: its anchor now holds the argument, not the
announcement, and that cap is 0. The three flags left are false alarms, so
their caps stay at their counts:

* questioner, claim 41: the `>>` turn after the quote is the live demo's DJ
  voice, not an audience question.
* truncated negation, claims 37 and 40: the "not" ends the sentence before
  the quote ("I'm sorry I can't answer that question. Call 911…").

**Ceilings.** `--measure --write-baseline PATH` runs every gate with no ceiling
and writes a draft baseline; it still fails if any gate does not run. A human
reads the draft and commits it. Ceilings never move by themselves.

**Exempt sections.** `exempt_sections` in the baseline lists framing and
synthesis headings per chapter. They never count as bare. Only a human commit
edits the list, and `--measure` carries it over.

**In CI** the gates run as the `book-2-gates` job in `evidence-gates.yml`.
Unlike the Book 1 job, it is not dormant without `CORPUS_SSH_KEY`: it fails. The
controls are `scripts/test_book_loop_gates.py`: one test per failure mode with
a faked gate, plus end-to-end runs of the real scripts in a copied tree.

## Book 3: blocking gates

Added 2026-12-22. The `book-3-gates` job runs six checks on `claims-3/` and
`public/drafting-3/`, and all six block: Source Anchors, Artifact anchors,
prose quotes (ceiling 0), quote speakers, titles as speech, and credited but
unmatched. Like Book 2, it fails without `CORPUS_SSH_KEY`.

## The gate on how the prose reads

Every other check above asks whether a sentence is **true**: that the quote is
on the tape, that the claim carries its support, that the figure's numbers
match the corpus. A chapter can pass all of them and still read as if a model
wrote it, and until 2026-12-07 nothing looked.

`check_prose_slop.py` scores every paragraph of the three book sources and the
docs with a vendored copy of the de-slop detector and fails on the `weak` and
`fail` bands. The ceiling in `99_Meta/prose-slop.json` is **0**, which is what
the prose measured the day it was set: 49 files, 73,896 words, 311 surface
tells, no weak paragraph. A zero ceiling costs nothing today and blocks the
first one.

Three deliberate limits, each the reason a gate survives:

- **The `moderate` band is not gated.** Its worst cases are em dashes inside a
  speaker's quotation — "it gets incredibly overwhelming" — and quoted text is
  never edited. A gate nobody can satisfy is a gate everyone turns off.
- **The ceiling is a count, not a share**, the same ratchet
  `corpus_health.py` uses for enrichment. A new chapter is free; a new weak
  paragraph is not.
- **It cannot see hollowness.** The detector measures surface tells. A
  paragraph with no tell at all can still have no point to make. No gate
  catches that; a reader does.

The detector is vendored at `99_Meta/vendor/de_slop/`, pinned by sha256 in the
config, and the gate fails when the two disagree — a rule change moves every
band, so a refresh has to be acknowledged rather than silently absorbed. See
`99_Meta/vendor/de_slop/PROVENANCE.md`.

It was made to fail on purpose before being trusted: a slop paragraph dropped
into a gated surface took the run to exit 1 naming `file:line`, and removing
it took it back to 0.

## Running them by hand

The anchor gates need the transcript mirror present at
`99_Meta/transcripts/`, so they only work on a machine that has it.

```bash
# the two the integrity runner covers, both books
python3 scripts/check_claims_integrity.py

# every Book 2 gate, tiered, against scripts/book2_baseline.json
python3 scripts/check_claims_integrity.py --book 2 --gates

# any single gate; --ledger claims-2 for book 2, --strict to exit 1
python3 99_Meta/scripts/anchor/check_truncated_negation.py
python3 99_Meta/scripts/anchor/check_time_bound_evidence.py --max-age-days 90

# corpus integrity — duplicates fail with or without --strict
python3 99_Meta/scripts/corpus_health.py

# how the prose reads; --json for the per-paragraph report
python3 99_Meta/scripts/check_prose_slop.py
```

## Two gates that fail differently, on purpose

`corpus_health.py` reports backfill debt but exits 0 unless `--strict`, because
debt is expected: YouTube blocks CI runners, so nightly notes land without
transcripts. A **duplicate video id** exits 1 regardless, because two notes for
one talk is never expected, never self-heals, and double-counts that talk in
every theme tally and in the synthesis pack.

`check_truncated_negation.py` is deliberately loose. It fires when a quote
carries no negation and one sits in the six words before it, which flags
innocent cases — a previous sentence ending in "not". A gate narrow enough to
fire only on certainty would not have fired on the inversion that prompted it.

## The rule these all serve

A gate that cannot fail is worse than no gate, because it looks like
verification. Four instances so far:

- `evidence-gates.yml`, green and skipping every step, above.
- `ingest-channel.yml` set `missing_count` from a `jq` parse that had been
  failing since 2026-09-19. The empty value matched neither `== '0'` nor
  `!= '0'`, so the steps that update and close the tracking issue both skipped
  while the job passed. Issue #67 froze for two months. Fixed in PR #77.
- `diagrams-check.yml` called `stat -f %m`, which is BSD. GNU coreutils reads
  `-f` as *file system*, so every call errored on `ubuntu-latest` — inside an
  `elif`, where `errexit` does not apply, so the error was swallowed and the
  counter stayed 0. It printed "0 stale, 0 missing-source" daily while a
  withdrawn speaker's name stayed on a published figure for 57 days.
- `stats-regen.yml` had a working gate and a broken writer. Two runs raced; the
  loser rebased a stale computation onto the winner's tree, the rebase applied
  cleanly because the competing commit touched inputs and not the derived
  file, and the site published 1455 videos against a 1458-note corpus. The run
  holding the right answer was the one that went red.

The last two share a cause worth naming: **the tests that catch them were
written, and nothing ran them.** `script-tests.yml` exists so that stops being
true, and fails rather than passes when it finds no tests to run.

When adding a check, make it fail once on purpose before trusting it.
