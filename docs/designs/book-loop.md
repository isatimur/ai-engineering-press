# Book loop: unattended, evidence-gated work on AI Engineer Press Book 2

*   **Author:** isatimur
*   **Status:** Proposed
*   **Date:** 2026-11-30

--------------------------------------------------------------------------------

## Overview

The book loop is a scheduled job on the author's laptop. Once a night it runs `claude -p` on the Claude subscription, fixes one deficit in Book 2 of AI Engineer Press (aiepress.com), and commits the fix to `main` of the book lab repo (`knowledge-bases/ai-engineer-book`). A deficit is one concrete, checkable gap: a Claim without a Source Anchor that resolves, a quote that does not match its transcript, a section that rests on prose alone, or a talk note that `retry_ingest.py` wrote but nobody committed.

No person approves a change. Instead, three things stand between the loop and readers:

1. **Fail-closed gates.** A change lands on `main` only if every deterministic check passes. A check that cannot run counts as a failure.
2. **A write fence.** The loop can write only Book 2 paths and the corpus notes. Book 1, Book 3, the gates, the workflows, and the gate ceilings are out of reach.
3. **An embargo.** The public site builds Book 2 from a `published-2` ref, not from `main`. That ref moves forward only after a commit stays green on `main` for 72 hours and passes the gates again.

The model's role is narrow: it proposes a span, a Claim, or a revision. Transcripts, the Claims Ledger, and one-way metrics decide whether the proposal stays.

## The Problem

Work on the books stalls, and it stalls for four reasons at once:

*   **No time.** Every step needs the author to open a session, set a task, and check the result.
*   **No clear next step.** Nothing ranks the open gaps, so each session starts by deciding what to do.
*   **No money for the judge panel.** The canonical six-judge panel needs OpenRouter credits. The author works inside the Claude subscription only.
*   **CI breakage.** Gates break or go quiet, and nobody notices.

An unattended loop answers the first two. But the brainstorm review found that the obvious version, "let an agent write and merge anything that passes CI", would publish unread text under the author's name while CI shows green:

*   **For a Book 2 change, no current check can fail.** `evidence-gates.yml` skips 11 steps without `CORPUS_TOKEN` and still reports success. `check_spans.py` always exits 0. `check_book_consistency.py` covers Book 1 only. Eight checks run in no workflow at all.
*   **Merging is publishing.** `website-deploy.yml` deploys on push to `main` without waiting for CI, and the regen workflows dispatch deploys too.
*   **The only free judge grades its own work.** `scripts/mash_agent` runs inside the same session that writes the text, and it is hardcoded to Book 1's config.

So the problem has two parts. The loop must keep Book 2 moving without the author, and it must do so with no independent reader of the prose. The design answers the second part with one rule: the loop is trusted only where a script can prove it right or wrong.

## Goals

*   **G1. Book 2 moves every night without the author.** On at least 25 of 30 nights, the run ledger shows a completed run: a merged fix, a parked branch with a reason, or an honest "nothing to do".
*   **G2. More finished Book 2 chapters.** "Finished" is computed by a script on every build (decision D1 in the brief). Baseline: the count on day 0, expected to be 0 of 8.
*   **G3. More Claims with a Source Anchor.** These are Claims used in a Book 2 chapter that have Support level `moderate` or `strong` and an anchor that `verify_ledger.py` resolves (D2). Baseline: the count on day 0, out of 43 Claims in `claims-2/Claims Ledger.md`.
*   **G4. Every gate fails closed.** Each gate in the local runner has failed once on purpose and is recorded as failing. A skipped gate fails the run (D4).
*   **G5. No unread change reaches readers within 72 hours of merge.** The public Book 2 text comes only from `published-2` (D3).
*   **G6. Silence is detectable.** If no run-ledger line lands for 48 hours, an issue opens (D9).
*   **G7. Zero API billing.** No run bills the Anthropic API or OpenRouter. Each run checks that `ANTHROPIC_API_KEY` is unset before it starts (D8).
*   **G8. One honest test of the factory bet.** Run three `mechanism` Claims through the Stage 3 slice by hand, with frozen tests and a mutation gate. Record whether 2 of 3 pass honestly.

## Non-Goals

*   **Judging prose quality.** The rules measure grounding, not style. A chapter can be `Finished` and still dull. Quality stays the author's judgment.
*   **Any write to Book 1 or Book 3.** That covers the Book 1 manuscript, `public/drafting/`, `claims/`, and all Book 3 paths (D5).
*   **New Book 2 chapters.** All 8 chapters exist. The loop deepens chapters 1–8 and does not add chapters 9 or 10.
*   **Writes to `judge-scores.json`.** `mash_agent` only ranks work. Its scores go to the run ledger (D11).
*   **OpenRouter or any paid API call.**
*   **A second YouTube ingester.** `retry_ingest.py` stays the only writer (D7).
*   **Loop edits to gates or CI.** No changes to `.github/`, `scripts/check_*`, `99_Meta/scripts/anchor/`, gate ceilings such as `BOOK2_MAX_UNMATCHED`, or diagrams.
*   **Examples as evidence.** A passing example test never counts toward G3 and never raises a Support level (D12).
*   **Examples or lessons on the public site** in the 30-day window. Lessons wait for the slice result (D15).
*   **Running model-written code on the laptop.** Examples run only in a CI job that has no secrets (D14).
*   **Changes to `practical/`** (D16).

## Open Questions

*   **Subscription terms.** Nobody has checked whether an unattended nightly `claude -p` run fits the subscription's terms of use. Check before Stage 1 goes live.

The word band, mutation tool, `--allowedTools` list, `CORPUS_TOKEN` scope, and wake policy are settled at the top of the Detailed Implementation Plan.

## Critical User Journeys (CUJs)

### CUJ 1: A quiet night fixes one Claim

*   **Given**: The laptop is awake at 01:00. `STOP` and `HOLD` do not exist. `ANTHROPIC_API_KEY` is unset. The deficit queue ranks Claim `B2-C014` first, because its Source Anchor does not resolve.
*   **When**: launchd starts the run wrapper. The wrapper takes the lock, creates a worktree, links the transcripts into it, and starts `claude -p` with the deficit and the allowed tools.
*   **Then**: The agent finds the right timestamp in the transcript and fixes the anchor. `verify_ledger.py` resolves it, and every local gate passes. The wrapper squashes the work into one commit with a `Book-Loop-Run` trailer, rebases, re-runs the gates, and pushes to `main`. The run ledger gets one line. The public site does not change yet.

### CUJ 2: A change reaches readers after the embargo

*   **Given**: A loop commit has been on `main` for 72 hours, and every scheduled gate run since then has been green.
*   **When**: The promotion script runs.
*   **Then**: It runs the gates again on that commit. They pass, so it moves `published-2` to the commit. The next site build reads `public/drafting-2/` from `published-2`, and readers see the change. The author's daily digest has listed the change since day 1.

### CUJ 3: The author vetoes a change

*   **Given**: The daily digest lists a loop commit that rewrites a section the author dislikes.
*   **When**: The author creates `HOLD` or runs the revert script with the run id.
*   **Then**: Promotion stops, or the commit is reverted on `main` before it ever reaches `published-2`. The author did no review work on any other night.

### CUJ 4: The loop fails, and the author learns about it

*   **Given**: The OAuth token has expired.
*   **When**: The 01:00 run starts and `claude -p` fails to authenticate.
*   **Then**: The wrapper writes a ledger line with outcome `failed: auth`, opens or updates one GitHub issue, and stops without touching `main`. If the laptop was off instead and no line lands for 48 hours, the dead-man check opens an issue.

### CUJ 5: A gate cannot run

*   **Given**: The worktree has no transcripts, because the link broke.
*   **When**: The local runner starts `check_claims_integrity.py --book 2 --strict`, which finds an empty input set.
*   **Then**: The runner records the gate as failed, not skipped. The run parks its branch, and nothing merges.

## Technical Plan (Architecture)

The design has three layers. **Stage 0** makes the existing gates able to fail. **Stage 1–2** adds the nightly loop around those gates. **Stage 3** is a hand-run slice that tests whether Claim examples can be judged honestly. Each layer is useful on its own. Stage 0 helps even if the loop never ships.

### Data flow

```text
                     01:00 launchd (laptop, user session)
                                  │
                                  ▼
┌──────────────────────── run wrapper ─────────────────────────┐
│ 1 preflight: STOP absent? ANTHROPIC_API_KEY unset? lock free? │
│              claude auth ok? transcripts present?             │
│ 2 promote:   embargo check → move published-2 (see 3.6)       │
│ 3 pick:      deficit queue → one deficit                      │
│ 4 work:      worktree + transcript link → claude -p           │
│              (allowedTools, turn cap, deficit prompt)         │
│ 5 judge:     fence check → gate runner → ratchet compare      │
│ 6 land:      squash → rebase → gates again → push main        │
│              (≤3 tries) or park branch loop/<run-id>          │
│ 7 record:    run-ledger line; issue on failure                │
└───────────────────────────────────────────────────────────────┘
          │ push                                   │ ledger line
          ▼                                        ▼
   main (book lab) ──72 h green──▶ published-2 ──▶ site build ──▶ aiepress.com
          │                                                   ▲
          └── scheduled CI gates (CORPUS_TOKEN) ──────────────┘
   dead-man workflow: no ledger line in 48 h → GitHub issue
```

### 3.1 Stage 0: gates that can fail

The loop is only as safe as its gates, so Stage 0 comes first and does not depend on the loop.

*   **One local gate runner** (`scripts/book2_gates.py`). It runs every Book 2 gate in a fixed order and prints one line per gate: `pass`, `fail`, or `skip`. It returns one exit code, and **`skip` counts as `fail`**. A gate that finds an empty input set (no transcripts, no chapters, no Claims) reports `skip`. The runner covers:
    *   `check_claims_integrity.py --book 2 --strict`
    *   `verify_ledger.py` over `claims-2/Claims Ledger.md`
    *   the quote checks in `99_Meta/scripts/anchor/` over `public/drafting-2/*.md`, across all quoted spans, not only the spans a judge flagged
    *   `check_book_consistency.py` for Book 2 (new mode)
    *   the eight orphan checks listed in `docs/GATES.md` that apply to Book 2
    *   a `content-2` sync check: `website/src/content-2/` matches `public/drafting-2/`
*   **Gates that exit 0 on failure are fixed.** `check_spans.py` gets a gating mode that exits non-zero on unbacked spans. `book-consistency.yml` fails on any non-zero exit, not only on the word `DRIFT`. `sync-second-book.mjs` fails when `public/drafting-2/` is missing, instead of skipping.
*   **Each gate fails once on purpose.** For each gate, a small fixture under `scripts/fixtures/book2_gates/` must make it fail. A test runs every fixture and expects a failure. This proves that no gate can quietly pass empty.
*   **CI gates become real.** The author creates `CORPUS_TOKEN`, a read-only token for the transcripts mirror, so the 11 dormant steps in `evidence-gates.yml` run. `evidence-gates.yml` also fails when the token is missing, instead of skipping.
*   **Deploy waits for CI.** `website-deploy.yml` runs after `website-ci.yml` succeeds on the same commit (`workflow_run`), not on a raw push.

### 3.2 Deficit queue

The queue answers "what next?" without a model. `scripts/book_loop/queue.py` collects deficits from deterministic sources, ranks them, and prints the top one as JSON. Deficit kinds, in priority order:

1.  `uncommitted-note`: a talk note in `01_Videos/` that `retry_ingest.py` wrote but nobody committed.
2.  `unmatched-quote`: a quoted span in a Book 2 chapter that does not match its transcript.
3.  `unresolved-anchor`: a Claim whose Source Anchor `verify_ledger.py` cannot resolve.
4.  `tentative-claim-in-use`: a Claim used in a chapter with Support level `tentative`.
5.  `bare-section`: an H3 section that uses no Claim with a Source Anchor.
6.  `stale-claim`: a Claim flagged by `check_claim_staleness.py`.
7.  `judge-low`: the lowest `mash_agent` dimension score for a chapter. This kind is used only when kinds 1–6 are empty.

Ties break by chapter order. A deficit that failed twice in a row is skipped for 7 days, so the loop does not burn every night on one hard case.

### 3.3 Run wrapper

`scripts/book_loop/run.py` runs the seven steps in the diagram. Steps 1, 2, 3, 5, 6, and 7 are plain code. Only step 4 calls the model.

*   **Preflight.** The run exits early, but still writes a ledger line, if `STOP` exists, if `ANTHROPIC_API_KEY` is set, if the lock is held, if `claude` cannot authenticate, or if the transcripts directory is missing or empty.
*   **Isolation.** The run creates a worktree under `.worktrees/loop-<run-id>` and symlinks `99_Meta/transcripts/` into it, so the gates see real transcripts. The lock is a file with the PID and start time. The run removes a stale lock older than 6 hours.
*   **Model call.** `claude -p` gets the deficit JSON, a fixed task prompt for that deficit kind, an explicit `--allowedTools` list, a turn cap, `--max-budget-usd` as a stop signal, and `--no-session-persistence`. It never gets `--dangerously-skip-permissions`. The prompt names the files it may touch.
*   **Rate limit.** If the model call hits a usage limit, the run parks the worktree as branch `loop/<run-id>` and stops. It never resumes a run halfway.

### 3.4 Write fence and ratchet

After the model call, before any gate, plain code checks the diff.

*   **Fence.** `scripts/book_loop/fence.py` compares every changed path against an allowlist: `01_Videos/`, `claims-2/`, `evidence-2/`, `public/drafting-2/Chapter N — *.md`, and `website/src/content-2/`. Any other path fails the run. The fence also rejects new files in `public/drafting-2/`, so no phantom chapters appear, and rejects edits to the status file (3.5).
*   **Ratchet.** `scripts/book_loop/metrics.py` computes the same numbers before and after the change:
    *   unmatched quotes in Book 2
    *   quotes credited to a speaker but unmatched
    *   Claims with a Source Anchor, used in a chapter (G3)
    *   H3 sections with no anchored Claim
    *   anchors that existed before and still resolve
    
    The change passes only if no number gets worse and at least one gets better. A `mash_agent` score never admits a change.

### 3.5 Computed chapter status

`scripts/book2_status.py` computes each chapter's status from the D1 rules and writes `website/src/data/book2-status.json`. `ChapterStatus` gains `'Finished'`. `bookChaptersTwo.ts` reads the status from the JSON instead of hardcoding `'Drafting'`. Only the run wrapper writes the JSON, after the gates pass. The fence forbids the model from touching it. If a later change breaks a rule, the next run writes `Drafting` again.

### 3.6 Embargo and promotion

`published-2` is a git ref in the book lab. The promotion step moves it forward. It runs at the start of each nightly run on the laptop, because the laptop has the transcripts. It picks the newest commit on `main` that meets three conditions: it is at least 72 hours old, every scheduled `evidence-gates` run since then has been green, and the local gate runner passes on it now. `HOLD` blocks promotion. The daily digest lists the commits waiting to promote.

**The site build reads Book 2 from the ref.** (See Alternatives G and H for the two other options.)

*   `website/scripts/sync-second-book.mjs` reads each chapter with `git show published-2:public/drafting-2/<file>`, not from the working tree. The ref decides the chapter set. `website/src/content-2/` becomes pure build output and is no longer committed.
*   `website-deploy.yml` and `website-ci.yml` fetch `published-2` explicitly after checkout.
*   **Fail closed in production.** If `published-2` is missing, the production build fails, and the site keeps serving the last deploy.
*   **Local dev.** `npm run dev` reads the working tree only when `BOOK2_SOURCE=worktree` is set. Without it, dev also reads the ref. The deploy workflow never sets the variable. A gate test checks that it is absent from every workflow file.
*   Book 1, diagrams, and the rest of the site still deploy from `main` with no delay.

Trade-off accepted: the build now depends on a git ref, which a shallow checkout or a deleted ref breaks. Failing loudly is the intended behaviour under D4.

### 3.7 Run ledger, alerts, and kill switches

*   **Run ledger.** `99_Meta/book-loop/runs.jsonl` gets one JSON line per run: run id, start and end time, deficit, gate results, ratchet numbers, `mash_agent` scores if any, and outcome (`merged`, `parked: <reason>`, `nothing-to-do`, `failed: <reason>`). The ledger line lands on `main` with the run's commit, or alone if nothing merged.
*   **Failure issue.** On `failed`, the wrapper opens or updates one GitHub issue labelled `book-loop` through `gh`, following the pattern in `ingest-channel.yml`.
*   **Dead-man.** `.github/workflows/book-loop-deadman.yml` runs every 6 hours. It opens an issue if the newest ledger line on `main` is older than 48 hours.
*   **Daily digest.** The same nightly run writes `99_Meta/book-loop/digest.md`: what merged, what waits for promotion, what parked.
*   **Kill switches.** `STOP` (repo root, gitignored) stops the loop. `HOLD` (repo root, gitignored) stops promotion. `scripts/book_loop/revert.py <run-id>` reverts one run's squash commit.

### 3.8 Ingest

`retry_ingest.py` and its LaunchAgent stay as they are. `ingest-channel.yml` becomes detect-only: it opens an issue that lists new talks and writes no notes. The queue's `uncommitted-note` deficit commits the notes `retry_ingest.py` wrote. Parked `loop/*` branches older than 7 days are deleted at preflight, so `notes_in_other_refs` cannot block talks forever.

### 3.9 Judge

`scripts/mash_agent/cli.py` gets a `--config` option, with `book-mash.toml` as the default, so it can score Book 2 through `book-mash-2.toml`. `show_unit.py` and `check_claim_staleness.py` pass the option through. Scores feed only the `judge-low` deficit and the run ledger.

### 3.10 Stage 3 slice (hand-run)

*   **Claim IDs and types.** In one attended session, every Claim in `claims-2/Claims Ledger.md` gets a permanent ID (`B2-C001`…) and a type tag (`empirical`, `mechanism`, `procedure`). After that, the fence forbids the loop from changing either.
*   **Layout.** Each example lives in `examples-2/B2-Cnnn/`: `example.py`, `test_example.py`, `SOURCE.md` (provenance: `linked-repo@sha` or `model-written`, plus the Claim ID and a hash of the Claim text), and `tests.sha256`.
*   **Frozen tests.** A separate session sees only the Claim and its anchor. It writes `test_example.py`, which must fail against an empty stub. The author commits it with its hash. The code-writing session cannot edit it.
*   **CI only.** `.github/workflows/examples-2.yml` runs the examples with stdlib Python, no network, and no secrets. It checks that `tests.sha256` matches, then runs the tests three times with fixed seeds, then runs `mutmut` and fails below the kill rate.
*   **Result.** The slice records, per Claim: pass or fail, whether the tests changed, and whether the code shows the Claim. The bet holds if 2 of 3 pass honestly.

### What stays unchanged

Book 1 and Book 3 content, `judge-scores.json`, the canonical panel, `practical/`, the regen workflows (`stats-regen.yml`, `evidence-regen.yml`), and `commit_regenerated.sh`, which the loop never calls.

## Alternatives Considered

### Alternative A: Human approval at each step

*   **Pros**: A person reads every change before readers do. Quality judgment stays with the author.
*   **Cons**: It brings back the main stall cause, no time. Each step waits for the author again.
*   **Reason for Rejection**: Rejected by author: the point of the loop is that the author has no time to review. The design replaces approval with fail-closed gates, a write fence, a 72-hour embargo, and a veto (`HOLD`, `revert.py`).

### Alternative B: Canonical six-judge panel as the quality gate

*   **Pros**: Six independent judges from several model families. This is the existing, calibrated instrument, and its results feed `judge-scores.json`.
*   **Cons**: Every run needs OpenRouter credits. Nightly runs multiply that cost.
*   **Reason for Rejection**: Rejected by author: the author works inside the Claude subscription only, with no OpenRouter spend.

### Alternative C: Run the loop in the cloud (GitHub Actions or cloud tasks)

*   **Pros**: No dependency on the laptop being awake or logged in. Secrets live in the CI vault, not on the author's machine.
*   **Cons**: YouTube blocks caption fetches from Actions and still reports success. The transcripts live in a gitignored clone on the laptop. A cloud run also needs API billing or a subscription token stored in CI.
*   **Reason for Rejection**: Rejected by author: ingest works only from the laptop, and the subscription-only rule rules out API billing in CI. The Stage 3 example runner is the exception. It runs in CI because it needs no transcripts and must not run near the laptop's secrets.

### Alternative D: Merge on the in-session judge's score

*   **Pros**: Free, available today, and it scores prose directly. Nothing else in the repo does that.
*   **Cons**: The same model writes the text and scores it, so the score measures agreement with itself. Revising toward it is Goodhart by design. The scores have no fixed baseline, and `cli.py` reads Book 1's config.
*   **Reason for Rejection**: Rejected by author: the score measures self-agreement. In this design, the judge only ranks work (`judge-low` deficit) and never admits a change.

### Alternative E: Merge anything that passes today's CI

*   **Pros**: No new code. It uses the existing workflows.
*   **Cons**: For a Book 2 change, no current check can fail: `evidence-gates.yml` skips without `CORPUS_TOKEN`, `check_spans.py` always exits 0, and `check_book_consistency.py` covers Book 1 only. `website-deploy.yml` deploys without waiting for CI.
*   **Reason for Rejection**: It would publish unread text while CI shows green. Stage 0 exists to fix this.

### Alternative F: One job that ingests, anchors, drafts, and revises

*   **Pros**: One prompt, one schedule, less wrapper code.
*   **Cons**: One failure (expired login, broken gate) stops all four kinds of work. Big diffs are hard to check and hard to revert.
*   **Reason for Rejection**: One failure would recreate the stall the loop is meant to end. The design does one deficit per run, with one squash commit per run.

### Alternative G: Publication commits a snapshot of Book 2 into `main`

*   **Pros**: The build barely changes, and the published text is visible in the tree as `website/src/content-2/`.
*   **Cons**: Each promotion adds a commit to `main` that races the regen bots. The repo holds two copies of the Book 2 text that can drift apart, for example after a hand edit to `content-2/`.
*   **Reason for Rejection**: Two copies and an extra racing writer cost more than the build change. The design reads Book 2 from the `published-2` ref at build time instead (3.6).

### Alternative H: A separate deploy branch for the whole site

*   **Pros**: The strongest barrier. Nothing reaches the site without moving the deploy branch.
*   **Cons**: Book 1 fixes, diagrams, and site changes would also wait 72 hours or need a manual move. That changes the author's current workflow for content that has no embargo need.
*   **Reason for Rejection**: It delays far more than Book 2. The ref-read design limits the embargo to the content the loop writes.

### Alternative I: Write new chapters 9 and 10

*   **Pros**: It moves Book 2 toward the 10-chapter upper bound in its spec.
*   **Cons**: Each new chapter needs hand edits to `bookChaptersTwo.ts`, figures, and OG cards. Thin new chapters would raise the chapter count without raising quality.
*   **Reason for Rejection**: All 8 chapters already exist. The metric moves fastest by bringing chapters 1–8 to `Finished`. New chapters stay manual work.

### Alternative J: Example tests as the outside judge for Claims and prose

*   **Pros**: A test passes or fails no matter what the model believes, and it needs no API spend.
*   **Cons**: A test judges code. It cannot judge an industry Claim such as "reasoning and agency are the same training problem", and it says nothing about prose. If the loop writes both the code and the test, a pass comes easily.
*   **Reason for Rejection**: Rejected by author: a test cannot judge an empirical Claim. Examples only illustrate (D12), and their tests are frozen before the code exists.

### Alternative K: One practical example per Claim, harvested from talks and articles

*   **Pros**: Wide coverage, and readers get code from real practitioners.
*   **Cons**: Most Book 2 Claims are empirical and have no code form. Linked repos exist for under 4% of talks. Reading code from video frames needs a downloader and OCR and breaks the "never burst YouTube" rule. Copying third-party code brings license risk. Articles have no corpus.
*   **Reason for Rejection**: It would push the loop toward off-topic toy code, mostly model-written and labelled as harvested. The design limits examples to `mechanism` Claims, with a provenance label.

### Alternative L: Lessons stored as separate content

*   **Pros**: Lesson text can be written freely, apart from the example.
*   **Cons**: Lessons drift from the chapter and the example. If the loop writes the exercise, the solution, and the checker, the check proves only self-agreement.
*   **Reason for Rejection**: Lessons wait for the slice result. When they come, they are built from the example and its frozen tests (D15).

### Alternative M: Host examples in `practical/`

*   **Pros**: An existing repo with an offline verify suite.
*   **Cons**: It is one voice-agent product, mapped to Book 1. Its live suites need paid vendor keys, and its `.env` holds keys that are due for rotation.
*   **Reason for Rejection**: Wrong book, wrong product, and secrets nearby. `practical/` stays as it is (D16).

--------------------------------------------------------------------------------

## Non-Functional Requirements

*   **Security.**
    *   The loop runs as the author's user. That user can read `~/.ssh`, the `claude` OAuth token, and `practical/.env`. The loop never runs code that the model wrote; only CI runs examples, in a job with no secrets.
    *   Rotate the keys in `practical/.env` before Stage 3.
    *   The plist starts the wrapper with a clean environment. The wrapper refuses to run if `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` is set.
*   **Cost.** Zero API spend. A nightly run uses subscription quota only, inside 01:00–06:00, so the author's daytime 5-hour windows stay free. The turn cap and `--max-budget-usd` are stop signals, not bills.
*   **Rollout.**
    *   Stage 0 ships first and changes no content.
    *   Stage 1 starts in dry-run mode for 3 nights: it runs every step but parks instead of pushing.
    *   Stage 2 turns on prose deficits (`bare-section`, `judge-low`) only after 7 nights of Stage 1 with no `failed` outcome.
*   **Rollback.**
    *   `revert.py <run-id>` undoes one run.
    *   `STOP` halts the loop, and `HOLD` freezes the public text.
    *   Deleting the plist removes the loop entirely, and `main` stays valid at every step.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

All paths are relative to `knowledge-bases/ai-engineer-book/` unless they start with `~` or `../`.

Decisions fixed here so that implementation needs none:

*   **Word band for D1: 1,500–4,000 words.** Today's chapters run from 1,540 to 2,912 words, so the band never forces padding. The minimum blocks stubs, and the maximum blocks bloat.
*   **Mutation gate:** `mutmut`, kill rate at least 70%.
*   **`--allowedTools`:** `Read`, `Grep`, `Glob`, `Edit`, and `Write`. `Bash` is limited to `python3 99_Meta/scripts/anchor/*`, `python3 scripts/show_unit.py*`, `git diff*`, and `git status*`. No other Bash and no network tools.
*   **Wake:** the author runs `sudo pmset repeat wakeorpoweron MTWRFSU 00:55:00` once. A night the laptop misses is recorded by the dead-man check and is not retried.
*   **`corpus_health.py` stays out of the runner.** It always fails on duplicate video ids, and it measures ingest debt, not Book 2.

### Stage 0: gates that can fail

#### 1. `scripts/book2_gates.py` (Create)

*   **Type / Scope**: Python CLI, stdlib only.
*   **Proposed Changes**: It runs, in order:
    1.  `check_claims_integrity.py --book 2 --strict`
    2.  `99_Meta/scripts/anchor/verify_ledger.py` on `claims-2/Claims Ledger.md`
    3.  `verify_prose_quotes.py`, `check_quote_speakers.py`, `check_title_quotes.py`, `check_credited_unmatched.py`, `check_dropped_quotes_in_prose.py`, `check_agenda_quotes.py`, `check_label_quotes.py`, `check_questioner_quotes.py`, `check_support_levels.py`, `check_time_bound_evidence.py`, and `check_truncated_negation.py`, each with `--glob 'public/drafting-2/*.md'`
    4.  `check_spans.py --gate`
    5.  `check_book_consistency.py --book 2`
    6.  a `content-2` freshness check against `published-2`

    Interface: `book2_gates.py [--root PATH] [--json]`. Each gate yields `{name, status: pass|fail|skip, detail}`. Exit code is 0 only when every status is `pass`. A gate whose input set is empty reports `skip`. `--json` prints the list for the run ledger.

#### 2. `scripts/test_book2_gates.py` and `scripts/fixtures/book2_gates/` (Create)

*   **Type / Scope**: Unit test plus fixtures.
*   **Proposed Changes**: There is one fixture directory per gate, holding a minimal chapter, ledger, and transcript that must make that gate fail. The test asserts that each gate fails on its fixture, that an empty transcripts directory makes the runner exit non-zero, and that `skip` makes it exit non-zero. `script-tests.yml` already runs `scripts/test_*.py`.

#### 3. `scripts/check_spans.py` (Modify)

*   **Type / Scope**: Python CLI.
*   **Proposed Changes**: Add `--gate`, which exits 1 on any unbacked span and on an empty flagged set. Default behaviour stays a report, so existing callers keep working.

#### 4. `scripts/check_book_consistency.py` (Modify)

*   **Type / Scope**: Python CLI.
*   **Proposed Changes**: Add `--book {1,2}` (default 1). With `--book 2`, it reads `public/drafting-2/` and takes the chapter count from the files, not from the hardcoded `N_CHAPTERS = 10`.

#### 5. `scripts/check_claims_integrity.py` (Modify)

*   **Type / Scope**: Python CLI.
*   **Proposed Changes**: No behaviour change. Make it exit 1 when the transcripts directory is missing or empty, instead of passing vacuously.

#### 6. `.github/workflows/book-consistency.yml` (Modify)

*   **Proposed Changes**: Watch `public/drafting-2/**` too, and run both books. Fail on any non-zero exit, not only when the output contains `DRIFT`.

#### 7. `.github/workflows/evidence-gates.yml` (Modify)

*   **Proposed Changes**: When `CORPUS_TOKEN` is absent, fail the job instead of skipping the 11 steps. Add a Book 2 step that runs `scripts/book2_gates.py`.

#### 8. `.github/workflows/script-tests.yml` (Modify)

*   **Proposed Changes**: Add `claims-2/**`, `public/drafting-2/**`, `scripts/book_loop/**`, and `scripts/book2_*.py` to the path filter.

#### 9. `.github/workflows/website-deploy.yml` (Modify)

*   **Proposed Changes**: Trigger on `workflow_run` of `website-ci` with `conclusion == success` on `main`, plus `workflow_dispatch`. Remove the raw `push` trigger. After checkout, run `git fetch origin published-2:published-2`.

#### 10. `.github/workflows/website-ci.yml` (Modify)

*   **Proposed Changes**: After checkout, fetch `published-2`. Add a step that fails if any file under `.github/workflows/` contains `BOOK2_SOURCE`.

#### 11. GitHub secret `CORPUS_TOKEN` (Create; author action)

*   **Proposed Changes**: A fine-grained, read-only token for the transcripts mirror repo. Done when the 11 evidence-gates steps show as run, not skipped, on the next scheduled run.

#### 12. `docs/GATES.md` (Modify)

*   **Proposed Changes**: Mark each check now covered by `book2_gates.py`. Record that `skip` counts as `fail`. List the fixture for each gate.

### Stage 1: the loop

#### 13. `scripts/book_loop/__init__.py`, `scripts/book_loop/run.py` (Create)

*   **Type / Scope**: Python package, stdlib only, plus `git`, `gh`, and `claude` as subprocesses.
*   **Proposed Changes**: `run.py [--dry-run]` runs the seven steps from 3.3.
    *   **Preflight checks**, each of which ends the run with a ledger line: `STOP` exists; `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` is set; the lock at `.book-loop.lock` is held and less than 6 hours old; `claude auth status` fails; `99_Meta/transcripts/` is empty.
    *   **Preflight cleanup**: delete `loop/*` branches older than 7 days.
    *   **Run id**: `YYYYMMDD-HHMM-<6 hex>`.
    *   **Model call**: `claude -p "<prompt>" --allowedTools <list> --max-turns 40 --max-budget-usd 5 --no-session-persistence --output-format json`.
    *   **Land step**: `git fetch`, `git rebase origin/main`, re-run the gates, then `git push origin HEAD:main`. On a rejected push, repeat at most 3 times, then push `loop/<run-id>` and record `parked: push-race`.
    *   **`--dry-run`** always parks.

#### 14. `scripts/book_loop/queue.py` (Create)

*   **Type / Scope**: Python module and CLI.
*   **Proposed Changes**: `next_deficit(root) -> dict | None`. It collects the 7 kinds from 3.2 by calling the existing scripts and parsing their output.
    *   Skip memory: a deficit that failed twice in a row is skipped for 7 days. The memory lives in `99_Meta/book-loop/skips.json`.
    *   In Stage 1, kinds 5 and 7 (`bare-section`, `judge-low`) are disabled by a constant `PROSE_ENABLED = False`.

#### 15. `scripts/book_loop/prompts/` (Create)

*   **Type / Scope**: One Markdown prompt per deficit kind.
*   **Proposed Changes**: Each prompt states the deficit JSON shape, the files the model may touch, the success condition (the gate or metric that must improve), and the rule "if you cannot fix it from the transcripts, change nothing and say why".

#### 16. `scripts/book_loop/fence.py` (Create)

*   **Proposed Changes**: `check(diff_paths, added_paths) -> list[str]` returns the violations. The allowlist is in 3.4. It rejects new files in `public/drafting-2/`. It rejects any change to `website/src/data/book2-status.json`, to `99_Meta/book-loop/`, and to the ID and type lines of Claims once Stage 3 tags exist. It also rejects a new Claim heading in `claims-2/Claims Ledger.md` unless that Claim has a Source Anchor that `verify_ledger.py` resolves (D2 guard), so the loop cannot pad the ledger with weak Claims.

#### 17. `scripts/book_loop/metrics.py` (Create)

*   **Proposed Changes**: `measure(root) -> dict` returns the five ratchet numbers from 3.4. `compare(before, after) -> (ok: bool, reasons: list[str])`. `ok` holds when nothing got worse and at least one number got better.

#### 18. `scripts/book_loop/ledger.py`, `99_Meta/book-loop/runs.jsonl`, `99_Meta/book-loop/digest.md` (Create)

*   **Proposed Changes**: `append(run)` writes one JSON line per run. `digest()` rewrites `digest.md` with what merged in the last 24 hours, what is waiting for promotion and its age, and what parked.

#### 19. `scripts/book_loop/notify.py` (Create)

*   **Proposed Changes**: `on_failure(run)` opens or updates one issue labelled `book-loop` with `gh issue`. It copies the title and dedupe pattern from `ingest-channel.yml`.

#### 20. `scripts/book_loop/revert.py` (Create)

*   **Proposed Changes**: `revert.py <run-id>` finds the commit with the trailer `Book-Loop-Run: <run-id>` and runs `git revert --no-edit` on it. The author pushes the result.

#### 21. `scripts/book_loop/test_*.py` (Create)

*   **Type / Scope**: Unit tests.
*   **Proposed Changes**: The tests cover:
    *   fence: allowed paths, blocked paths, a new chapter file, the status file
    *   ratchet: worse, equal, and better cases
    *   queue order and skip memory
    *   each preflight refusal
    *   lock staleness
    *   push retry, with a fake remote that rejects twice
    *   the `--dry-run` path

    The model is replaced by a stub script on `PATH` named `claude`.

#### 22. `~/Library/LaunchAgents/com.user.book-loop.plist` and `scripts/book_loop/com.user.book-loop.plist` (Create)

*   **Type / Scope**: launchd config. The repo holds the template, and the author installs it by hand.
*   **Proposed Changes**:
    *   `StartCalendarInterval` at 01:00.
    *   `ProgramArguments` runs `/usr/bin/env -i HOME=... PATH=<poetry, node 22, gh, claude paths> python3 scripts/book_loop/run.py`.
    *   Logs go to `~/Library/Logs/book-loop/`, not `/tmp`.

#### 23. `.github/workflows/book-loop-deadman.yml` (Create)

*   **Proposed Changes**: Runs on a 6-hour cron. It reads the last line of `99_Meta/book-loop/runs.jsonl` on `main`. If that line is older than 48 hours, it opens or updates the `book-loop` issue.

#### 24. `.github/workflows/ingest-channel.yml` (Modify)

*   **Proposed Changes**: Detect-only. Remove the note-writing and commit steps. Keep detection and open an issue that lists new talk ids.

#### 25. `scripts/mash_agent/cli.py`, `scripts/show_unit.py`, `scripts/check_claim_staleness.py` (Modify)

*   **Proposed Changes**: Add `--config PATH` to `cli.py`, defaulting to `book-mash.toml`, and pass it to `_corpus_config`. The two importers accept and forward the same option. Add `scripts/mash_agent/test_cli_config.py` to check that `--config book-mash-2.toml` resolves to `public/drafting-2/`.

#### 26. `.gitignore` (Modify)

*   **Proposed Changes**: Add `STOP`, `HOLD`, `.book-loop.lock`, and `website/src/content-2/`. Remove the committed `content-2/` files in the same commit as item 28.

### Stage 2: computed status and the embargo

#### 27. `scripts/book2_status.py` and `website/src/data/book2-status.json` (Create)

*   **Proposed Changes**: `book2_status.py` applies the five D1 rules per chapter, with the band set to 1,500–4,000 words, and writes `{ "chapter-01": {"status": "Finished"|"Drafting", "failing": [rule, ...]}, ... }`. Only `run.py` calls it, after the gates pass.

#### 27a. `docs/superpowers/specs/2026-07-27-second-book-design.md` (Modify)

*   **Proposed Changes**: Record the chapter word band, 1,500–4,000 words, so D1 reads its band from the spec, as the brief requires. `book2_status.py` reads the band from one constant whose comment points at this spec line.

#### 28. `website/scripts/sync-second-book.mjs` (Modify)

*   **Proposed Changes**:
    *   Read the chapter list and contents with `git ls-tree` and `git show published-2:public/drafting-2/<file>`.
    *   Read the working tree only when `BOOK2_SOURCE=worktree` is set.
    *   Exit 1 when `published-2` is missing or holds no chapters. Remove the skip-safe path and the parent-directory walk.

#### 29. `website/package.json` (Modify)

*   **Proposed Changes**: Add `"predev": "node scripts/sync-second-book.mjs"`, so `npm run dev` builds `content-2/` from the ref. Add `"dev:worktree": "BOOK2_SOURCE=worktree npm run dev"`.

#### 30. `website/src/data/bookChapters.ts`, `website/src/data/bookChaptersTwo.ts`, `website/src/data/bookChapters.test.ts` (Modify)

*   **Proposed Changes**: Extend `ChapterStatus` with `'Finished'`. `bookChaptersTwo.ts` takes each chapter's status from `book2-status.json` and falls back to `'Drafting'` when the key is missing. The test checks that only the JSON can produce `'Finished'` and that a missing JSON yields `'Drafting'` for all chapters.

#### 31. `scripts/book_loop/promote.py` (Create)

*   **Proposed Changes**: `promote(root) -> str | None`. It picks the newest `main` commit that meets three conditions: it is at least 72 hours old, every scheduled `evidence-gates` run since then is green (checked with `gh run list`), and `book2_gates.py` passes on a worktree at that commit.
    *   If `HOLD` exists, it does nothing.
    *   Otherwise it runs `git push origin <sha>:refs/heads/published-2` and records the promotion in the ledger.
    *   `run.py` calls it at step 2.
    *   The first run creates `published-2` at the current `main`, so the site keeps today's text.

#### 32. `scripts/book_loop/test_promote.py` (Create)

*   **Proposed Changes**: Tests for age below 72 hours, a red run inside the window, `HOLD`, gates failing at promotion time, and first-run creation.

### Stage 3: hand-run slice (after the 30-day window)

#### 33. `claims-2/Claims Ledger.md` and `claims-2/README.md` (Modify; attended session)

*   **Proposed Changes**: Add an `**ID:** B2-Cnnn` line and a `**Type:** empirical|mechanism|procedure` line under each Claim heading, in today's order. The README documents both fields. `check_claims_integrity.py` learns to parse them and fails on duplicate or missing IDs.

#### 34. `examples-2/README.md` and `examples-2/B2-Cnnn/` for 3 Claims (Create)

*   **Proposed Changes**: Each Claim directory holds `example.py`, `test_example.py`, `SOURCE.md` (provenance, Claim ID, sha256 of the Claim text), and `tests.sha256`.

#### 35. `.github/workflows/examples-2.yml` (Create)

*   **Proposed Changes**:
    *   Trigger on `examples-2/**`. The job has no secrets and `permissions: contents: read`.
    *   It checks `tests.sha256`, runs the tests 3 times with `PYTHONHASHSEED=0` and network disabled, then runs `mutmut` and fails below 70% kill rate.
    *   It also fails on `skip`, `xfail`, or any import outside the standard library.

#### 36. `examples-2/RESULTS.md` (Create)

*   **Proposed Changes**: One row per Claim: passed, tests changed, and whether the code shows the Claim (author's judgment). It ends with the 2-of-3 verdict.

### Not touched

`public/drafting/`, the Book 1 manuscript, `claims/`, Book 3 paths, `judge-scores.json`, `stats-regen.yml`, `evidence-regen.yml`, `commit_regenerated.sh`, `99_Meta/scripts/retry_ingest.py` and its plist, and `../../practical/`.

### Verification Plan

*   **Unit tests**: `python3 -m pytest scripts/test_book2_gates.py scripts/book_loop scripts/mash_agent/test_cli_config.py` passes.
*   **Website**: `cd website && npm test && npm run lint && npm run build` passes with `published-2` present. `npm run build` exits non-zero after `git update-ref -d refs/heads/published-2`.
*   **Gates fail on purpose**: every fixture in `scripts/fixtures/book2_gates/` makes its gate fail. `book2_gates.py --root <empty tmp dir>` exits non-zero.
*   **CI is real**: after `CORPUS_TOKEN` is created, the next scheduled `evidence-gates` run shows all 11 steps as run, not skipped. Read the log, not the badge.
*   **Deploy waits**: `website-deploy.yml` has no `push` trigger, and its only automatic trigger is `workflow_run` with `conclusion == success`. After the change, each `website-deploy` run in `gh run list` points to a green `website-ci` run on the same SHA. Do not break `main` on purpose to test this.
*   **Dry run**: 3 nights of `run.py --dry-run`. Each night writes one ledger line and parks one branch. `main` gets no loop commits.
*   **Live run**: after the dry run, the ledger shows a completed run on at least 25 of the next 30 nights (G1). `book2_status.py` and the G3 count are recorded on day 0 and on day 30.
*   **Dead-man**: stop the plist for 49 hours, and confirm that the `book-loop` issue opens.
*   **Billing**: the Anthropic console shows no API usage from the laptop over the 30 days (G7).

--------------------------------------------------------------------------------

*Drafted with EGM*
