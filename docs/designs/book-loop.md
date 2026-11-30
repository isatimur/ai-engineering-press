# Book loop: unattended, evidence-gated work on AI Engineer Press Book 2

*   **Author:** isatimur
*   **Status:** Proposed
*   **Date:** 2026-11-30

--------------------------------------------------------------------------------

## Overview

The book loop is a scheduled job on the author's laptop. Once a night it runs `claude -p` on the Claude subscription, fixes one deficit in Book 2 of AI Engineer Press (aiepress.com), and commits the fix to `main` of the book lab repo (`knowledge-bases/ai-engineer-book`). A deficit is one concrete, checkable gap: a Claim whose Source Anchor does not resolve, a quote that does not match its transcript, a section that rests on prose alone, or a talk note that `retry_ingest.py` wrote but nobody committed.

No person approves a change. Instead, three things stand between the loop and readers:

1. **Fail-closed gates.** A change lands on `main` only if the Book 2 gates pass. A gate that cannot run counts as a failure. A gate that counts known problems must not count more than its recorded baseline.
2. **A write fence.** The model can write only two kinds of file: the existing Book 2 chapters and the Book 2 Claims Ledger. Book 1, Book 3, the transcripts, the gates, the workflows, and the baselines are out of reach.
3. **An embargo.** The public site builds all Book 2 content (chapters and evidence) from a `published-2` ref, not from `main`. That ref moves forward only after a commit stays on `main` for 72 hours and passes the gates again.

The model's role is narrow: it proposes a span, a Claim fix, or a revision. Transcripts, the Claims Ledger, and one-way metrics decide whether the proposal stays.

Runnable examples and lessons are out of scope here. They have their own design, [claim-examples.md](claim-examples.md).

## The Problem

Work on the books stalls, and it stalls for four reasons at once:

*   **No time.** Every step needs the author to open a session, set a task, and check the result.
*   **No clear next step.** Nothing ranks the open gaps, so each session starts by deciding what to do.
*   **No money for the judge panel.** The canonical six-judge panel needs OpenRouter credits. The author works inside the Claude subscription only.
*   **CI breakage.** Gates break or go quiet, and nobody notices.

An unattended loop answers the first two. But the brainstorm review found that the obvious version, "let an agent write and merge anything that passes CI", would publish unread text under the author's name while CI shows green:

*   **For a Book 2 change, few current checks can fail.** `evidence-gates.yml` skips 11 gate steps without `CORPUS_TOKEN` and still reports success. Most anchor scripts fail only with `--strict`, and some never fail. `check_book_consistency.py` checks Book 1 content sync, audiobook freshness, and `judge-scores.json` freshness; it says nothing about Book 2.
*   **Merging is publishing.** `website-deploy.yml` deploys on push to `main` without waiting for CI. Vercel's GitHub integration also deploys every push. `evidence-regen.yml` rebuilds `evidence-2.json` from the Claims Ledger and dispatches a deploy.
*   **Some gates are already red.** `BOOK2_MAX_UNMATCHED` is 10 today, not 0. A gate that demands zero would block every fix, because fixing one problem of ten still leaves it red.
*   **The only free judge grades its own work.** `scripts/mash_agent` runs inside the same session that writes the text, and it is hardcoded to Book 1's config.

So the problem has two parts. The loop must keep Book 2 moving without the author, and it must do so with no independent reader of the prose. The design answers the second part with one rule: the loop is trusted only where a script can prove it right or wrong.

## Goals

*   **G1. Book 2 moves every night without the author.** On at least 25 of 30 nights, the run ledger shows a completed run: `merged`, `parked:<reason>`, or `nothing-to-do`. At least 10 of those runs are `merged`.
*   **G2. More finished Book 2 chapters.** "Finished" is computed by a script on every build (D1). Baseline: the count on day 0, expected to be 0 of 8. Target: at least 2 of 8 chapters `Finished` on day 30.
*   **G3. More Claims with a Source Anchor in use.** The count of Claims that meet D2 and list at least one chapter under `**Candidate chapters:**`. Baseline: the count on day 0, out of 43 Claims in `claims-2/Claims Ledger.md`.
*   **G4. Every gate fails closed.** Each gate has a fixture that makes it fail, and a test proves it. A gate that does not run fails the run (D4).
*   **G5. No change reaches readers within 72 hours of merge.** Public Book 2 chapters, chapter status, and `evidence-2.json` come only from `published-2` (D3).
*   **G6. Silence is detectable.** If no run-ledger line lands for 48 hours, an issue opens (D9).
*   **G7. Zero API billing.** No run bills the Anthropic API or OpenRouter. Every ledger line records that `ANTHROPIC_API_KEY` and `OPENROUTER_API_KEY` were unset when the run started (D8).
*   **G8. The model's work is measured before it is trusted.** An eval set of real past deficits and negative controls runs before Stage 2 goes live, after every prompt change, and after every `claude` version change. The loop pushes to `main` only while the latest eval run passes its thresholds (3.10).

## Non-Goals

*   **Judging prose quality.** The rules measure grounding, not style. A chapter can be `Finished` and still dull. Quality stays the author's judgment.
*   **Any write to Book 1 or Book 3.** That covers the Book 1 manuscript, `public/drafting/`, `claims/`, and all Book 3 paths (D5).
*   **New Book 2 chapters.** All 8 chapters exist. The loop deepens chapters 1–8 and does not add chapters 9 or 10.
*   **Writes to `judge-scores.json`.** `mash_agent` only ranks work. Its scores go to the run ledger (D11).
*   **OpenRouter or any paid API call.**
*   **A second YouTube ingester.** `retry_ingest.py` stays the only writer of talk notes (D7).
*   **Loop edits to gates or CI.** The model never touches `.github/`, `scripts/`, `99_Meta/scripts/`, `scripts/book2_baseline.json`, `vercel.json`, diagrams, or figures.
*   **Runnable examples and lessons.** See [claim-examples.md](claim-examples.md).
*   **Changes to `practical/`.**

## Decisions

The brainstorm fixed these decisions. Each one is stated in full, so this doc does not depend on any other file.

| Id | Decision |
|---|---|
| D1 | **Finished is computed.** `scripts/book2_status.py` decides it at build time. A Book 2 chapter is `Finished` when all five rules hold: (1) every invariant gate passes for the chapter; (2) the chapter has zero unmatched quotes credited to a speaker; (3) every Claim that lists the chapter under `**Candidate chapters:**` meets D2; (4) every section of the chapter is anchored (see 3.4); (5) the word count is between 1,500 and 4,000 words. Otherwise the chapter is `Drafting`. If the transcripts are missing at build time, every chapter is `Drafting`. |
| D2 | **A Claim with a Source Anchor** is a Claim in `claims-2/Claims Ledger.md` whose Support level is `moderate` or `strong` and whose Source Anchor (video id + timestamp + quote) `verify_ledger.py` resolves. The Support level is the first word after `**Support level:**`. For example, `moderate — downgraded 2026-09-09 …` reads as `moderate`. |
| D3 | **Embargo.** The site reads Book 2 from `published-2`. Promotion rules are in 3.6. |
| D4 | **A gate that does not run is a failed gate.** This covers a crash, a missing input, an empty glob, and a missing token. It applies to every tier. |
| D5 | **Book 1 and Book 3 are out of scope.** The loop writes neither. |
| D6 | **Land by push from the laptop**, with at most 3 rebase-and-retry attempts. |
| D7 | **One ingest writer.** Only `retry_ingest.py` writes talk notes. |
| D8 | **Subscription quota only, inside 01:00–06:00.** The run refuses to start if an API key is set. |
| D9 | **Failures open one GitHub issue**, and a dead-man check catches silence. |
| D10 | **Tools are explicit.** The model gets `Read`, `Grep`, `Glob`, `Edit`, and `Write`, and nothing else. The run never uses `--dangerously-skip-permissions`. |
| D11 | **The judge only ranks work.** A `mash_agent` score never admits a change. |

## Open Questions

*   **Subscription terms.** Nobody has checked whether an unattended nightly `claude -p` run fits the subscription's terms of use. This is a hard gate: Stage 2 does not leave dry-run until the author has checked (see Risks).

## Critical User Journeys (CUJs)

### CUJ 1: A quiet night fixes one Claim

*   **Given**: The laptop is awake at 01:00. `STOP` does not exist. No API key is set. The deficit queue ranks Claim 14 (`## 14)` in the Claims Ledger) first, because `verify_ledger.py` cannot resolve its Source Anchor.
*   **When**: launchd starts the run wrapper. The wrapper takes the lock, creates a worktree, links the transcripts into it, hashes the transcripts, puts the `verify_ledger.py` output for Claim 14 into the prompt, and starts `claude -p`.
*   **Then**: The model finds the right timestamp in the transcript and fixes the anchor. The transcript hash is unchanged. The fence passes, every gate passes, and the ratchet shows one more resolving anchor. The wrapper squashes the work into one commit, rebases, re-runs fence, gates, and ratchet, and pushes to `main`. It appends one line to the run ledger on the `book-loop-ledger` branch. The public site does not change yet.

### CUJ 2: A change reaches readers after the embargo

*   **Given**: A loop commit has been on `main` for 72 hours. No later commit reverts it. The CI Book 2 gate job for that commit is green.
*   **When**: The next nightly run reaches its promotion step.
*   **Then**: The promotion step runs the gates on that commit in a worktree. They pass, so it pushes the commit to `published-2`. The push starts `website-ci`, which starts `website-deploy`. The build reads chapters and the Claims Ledger from `published-2`, and readers see the change. The daily digest has listed the change since day 1.

### CUJ 3: The author vetoes a change

*   **Given**: The daily digest lists a loop commit that rewrites a section the author dislikes.
*   **When**: The author creates `HOLD`, or runs `revert.py <run-id>` and pushes the revert.
*   **Then**: With `HOLD`, promotion stops. With a revert, promotion never moves past the parent of the reverted commit until the revert itself is 72 hours old (3.6). The author did no review work on any other night.

### CUJ 4: The loop fails, and the author learns about it

*   **Given**: The OAuth token has expired.
*   **When**: The 01:00 run starts and `claude auth status` fails.
*   **Then**: The wrapper appends a ledger line with outcome `failed:auth`, opens or updates one GitHub issue, and stops without touching `main`. If the laptop was off instead and no line lands for 48 hours, the dead-man workflow opens an issue.

### CUJ 5: A gate finds nothing to check

*   **Given**: A chapter rename leaves `public/drafting-2/*.md` matching zero files in the worktree.
*   **When**: The gate runner starts `verify_prose_quotes.py` over that glob.
*   **Then**: The runner records the gate as failed, not as passed with zero quotes. The run parks its branch with `parked:gate`, and nothing merges. The same rule applies when `99_Meta/transcripts/plain/` or `99_Meta/transcripts/raw/` holds fewer files than the preflight minimum.

## Technical Plan (Architecture)

The work ships in four stages. Each stage is useful on its own, and each one needs the stage before it.

*   **Stage 0: gates that can fail.** Tiered gates, a day-0 baseline, and one deploy path. No content changes.
*   **Stage 1: the embargo.** `published-2` exists, the build reads Book 2 from it, and promotion moves it. No loop yet.
*   **Stage 2: the loop.** Dry-run for 3 nights, then live, with the mechanical deficit kinds only.
*   **Stage 3: prose deficits.** `bare-section` and `judge-low`, after 7 live nights with no `failed` outcome.

### Data flow

```text
                     01:00 launchd (laptop, user session)
                                  │
                                  ▼
┌──────────────────────── run wrapper ──────────────────────────┐
│ 1 preflight: STOP? API keys unset? lock? claude auth?          │
│              transcripts ≥ minimum? mirror pushed?             │
│ 2 promote:   candidate rule (3.6) → push published-2           │
│ 3 pick:      deficit queue → one deficit                       │
│ 4 work:      worktree + transcript link + hash                 │
│              no-model kinds: wrapper copies notes in           │
│              model kinds:    claude -p (no Bash)               │
│ 5 judge:     hash check → fence → gates → ratchet              │
│ 6 land:      squash → rebase → fence, gates, ratchet again     │
│              → push main (≤3 tries) or keep local loop/<id>    │
│ 7 record:    ledger line → push book-loop-ledger; issue        │
└────────────────────────────────────────────────────────────────┘
      │ push main                 │ push published-2     │ push ledger
      ▼                           ▼                      ▼
  main ── website-ci ──┐    published-2 ── website-ci   book-loop-ledger
                       ▼                      │              │
              website-deploy (site code from main,           ▼
              Book 2 chapters + ledger from published-2)  dead-man workflow:
                       │                                  no line in 48 h
                       ▼                                  → GitHub issue
                  aiepress.com
```

### 3.1 Stage 0: tiered gates and a baseline

The loop is only as safe as its gates, so Stage 0 comes first. It does not depend on the loop.

**One runner, shared by CI and the laptop.** `scripts/check_claims_integrity.py` already runs per book, with a registry and crash detection. Stage 0 extends it instead of adding a new runner. With `--book 2 --gates`, it runs every Book 2 gate in the table below and prints one line per gate. With `--json PATH`, it writes the results for the run ledger.

**Three tiers.**

*   **invariant**: must pass. A crash, a non-zero exit, or an empty input fails it.
*   **count**: must report a number at or below its ceiling in `scripts/book2_baseline.json`. The ceiling starts at the day-0 count. A missing number fails the gate.
*   **advisory**: reported and recorded only.

D4 applies to every tier: a gate that crashes or finds no input fails, even when it is advisory.

**The Book 2 gates.** Paths are relative to the repo root. `A/` means `99_Meta/scripts/anchor/`. `G` means `'public/drafting-2/*.md'`.

| Gate | Exact argv | Tier | How it reports |
|---|---|---|---|
| ledger anchors | `A/verify_ledger.py --ledger "claims-2/Claims Ledger.md" --quiet` | invariant | exit code |
| artifact anchors | `scripts/verify_artifact_anchors.py --ledger "claims-2/Claims Ledger.md" --repo .` | invariant | exit code |
| prose quotes verbatim | `A/verify_prose_quotes.py --glob G --report PATH` | count | unmatched count from the report |
| quote speakers | `A/check_quote_speakers.py --glob G --strict` | invariant | exit code |
| title as speech | `A/check_title_quotes.py --glob G --strict` | invariant | exit code |
| credited but unmatched | `A/check_credited_unmatched.py --glob G` | count | hit lines in stdout |
| agenda quotes | `A/check_agenda_quotes.py --ledger claims-2` | count | hit lines in stdout |
| label quotes | `A/check_label_quotes.py --ledger claims-2` | count | fail lines in stdout |
| questioner quotes | `A/check_questioner_quotes.py --ledger claims-2` | count | hit lines in stdout |
| time-bound evidence | `A/check_time_bound_evidence.py --ledger claims-2` | count | hit lines in stdout |
| truncated negation | `A/check_truncated_negation.py --ledger claims-2` | count | hit lines in stdout |
| support levels | `A/check_support_levels.py --ledger claims-2` | advisory | report only; the script has no failing mode |
| dropped quotes | `A/check_dropped_quotes_in_prose.py --book 2 --since <published-2 sha>` | advisory | hit lines in stdout |

`quote speakers` and `title as speech` already run with `--strict` in `evidence-gates.yml` today, so they start as invariants. If the day-0 measurement shows either one red, it moves to the count tier with its day-0 count. The baseline file records the tier of every gate, so the table and the file cannot drift: the runner reads tiers only from the file.

Three scripts stay out of the runner. `check_spans.py` needs a judge run, and the judge never admits a change (D11); `verify_prose_quotes.py` already checks every quoted span. `check_book_consistency.py` checks Book 1 only. `corpus_health.py` measures ingest debt and always fails on duplicate video ids. `check_claim_staleness.py` is a deficit source (3.2), not a gate.

**Empty input fails.** `verify_prose_quotes.py` and the other glob-based checks pass when the glob matches nothing. The runner counts the files each glob matches before it calls the script, and fails the gate on zero.

**Fixtures prove each gate can fail.** `scripts/fixtures/book_loop_gates/<gate>/` holds a minimal chapter, ledger, and transcript that must make that gate fail. A test runs every fixture.

**CI uses the same runner.** `evidence-gates.yml` replaces its per-gate Book 2 steps with one step: `check_claims_integrity.py --book 2 --gates`. The `BOOK2_MAX_UNMATCHED` literal goes away; the ceiling lives in `book2_baseline.json`. When `CORPUS_TOKEN` is missing, the job fails instead of skipping. CI cannot ingest talks, but it can run the gates against the transcripts mirror (Alternative C).

**One deploy path.** Vercel's GitHub integration deploys every push to `main` today, outside any workflow. `vercel.json` sets `"git": {"deploymentEnabled": false}`, so `website-deploy.yml` is the only deploy path. `website-deploy.yml` stops deploying on a raw push and runs after a green `website-ci` instead (3.6).

### 3.2 Deficit queue

The queue answers "what next?" without a model. `scripts/book_loop/queue.py` collects deficits from deterministic sources, ranks them, and prints the top one as JSON.

**Deficit schema.** `{"id": str, "kind": str, "chapter": int | null, "claim": int | null, "detail": str}`. `claim` is the number in the ledger heading `## N)`. `id` is the first 12 hex characters of the sha256 of `kind|chapter|claim|detail`, so the same gap gets the same id every night.

**Kinds, in priority order, with their success condition:**

| # | Kind | Source | Model call | Success condition |
|---|---|---|---|---|
| 1 | `uncommitted-note` | untracked files under `01_Videos/` in the main checkout | no | the notes are committed, and no gate gets worse |
| 2 | `unmatched-quote` | `verify_prose_quotes.py --report` | yes | the unmatched-quote count falls |
| 3 | `unresolved-anchor` | `verify_ledger.py` failures | yes | the resolving-anchor count rises |
| 4 | `tentative-claim-in-use` | ledger parse: `tentative` and a non-empty `**Candidate chapters:**` | yes | the G3 count rises |
| 5 | `stale-claim` | `check_claim_staleness.py` | yes | that Claim leaves the staleness list |
| 6 | `bare-section` (Stage 3) | section report (3.4) | yes | the bare-section count falls |
| 7 | `judge-low` (Stage 3) | latest `mash_agent` scores | yes | no metric gets worse; the judge never decides |

For every kind, no ratchet number may get worse. Ties break by chapter order. A deficit that failed twice in a row is skipped for 7 days. Kinds 6 and 7 stay off until Stage 3.

**`uncommitted-note` needs no model.** `retry_ingest.py` writes notes into the main checkout, not the worktree. The wrapper copies the listed untracked `01_Videos/` files and the outputs of `build_book_synthesis.py` from the main checkout into the worktree, commits them, and runs the gates. Only this kind may add files under `01_Videos/`.

### 3.3 Run wrapper

`scripts/book_loop/run.py` runs the seven steps in the diagram. Only step 4 calls the model, and only for kinds 2–7.

*   **Preflight.** The run stops early, but still writes a ledger line, when any of these hold: `STOP` exists; `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` is set; the lock is held and less than 6 hours old; `claude auth status` fails; `99_Meta/transcripts/plain/` holds fewer than 500 `.txt` files (the threshold in `evidence-gates.yml`). The preflight also records the `claude --version` string and warns in the digest when it changed since the last run.
*   **Transcript mirror.** When the laptop's transcripts are ahead of the mirror CI reads, the preflight pushes the mirror. If that push fails, the run stops with `failed:preflight`, because CI would judge the commit against older transcripts.
*   **Isolation.** The run creates a worktree under `.worktrees/loop-<run-id>` and symlinks `99_Meta/transcripts/` into it. Before the model call, it hashes every file under `99_Meta/transcripts/raw/` and `99_Meta/transcripts/plain/`. After the call, it hashes them again. Any difference fails the run with `parked:fence`, and the wrapper restores the mirror copy.
*   **Model call.** The wrapper puts the deficit JSON and the output of the anchor lookups the task needs into the prompt. The model has no Bash, so it cannot run any script. The exact call is in item 17.
*   **Rate limit.** The wrapper reads `is_error` and `subtype` from the JSON result. A usage-limit result ends the run with `parked:rate-limit`. The run never resumes halfway.
*   **Land.** The wrapper squashes the run into one commit, rebases on `origin/main`, and runs fence, gates, and ratchet again against the new base. Then it pushes. On a rejected push it repeats, at most 3 times, then records `parked:push-race`.
*   **Parked branches stay local.** A parked run is kept as local branch `loop/<run-id>` and is never pushed. Preflight deletes local `loop/*` branches older than 7 days, deletes any remote `loop/*` branch, and runs `git fetch --prune`, so `notes_in_other_refs()` in `retry_ingest.py` cannot block a talk forever.

### 3.4 Write fence and ratchet

After the model call, before any gate, plain code checks the diff.

**Fence.** `scripts/book_loop/fence.py` checks three things.

*   **Paths, from `git status --porcelain --ignored --untracked-files=all`.** The model may modify only existing `public/drafting-2/*.md` files and `claims-2/Claims Ledger.md`. Any other path fails, tracked or ignored. New files fail. For `uncommitted-note`, the allowlist is `01_Videos/` plus the synthesis outputs, and the model is not called.
*   **Support levels.** A changed `**Support level:**` line fails unless the same diff adds a Source Anchor to that Claim, and that anchor resolves.
*   **New Claims.** A new `## N)` heading fails unless that Claim meets D2 in the same diff.

**Ratchet.** `scripts/book_loop/metrics.py` computes the same numbers before and after the change:

| Metric | Source |
|---|---|
| unmatched quotes | `verify_prose_quotes.py --report`, unmatched entries |
| credited but unmatched quotes | `check_credited_unmatched.py`, hit lines |
| G3: Claims with a Source Anchor in use | ledger parse plus `verify_ledger.py` output |
| bare sections | section report, below |
| resolving anchors | `verify_ledger.py` output |
| quote count per chapter | `verify_prose_quotes.py --report`, all entries |
| word count per chapter | whitespace split of each chapter |

The change passes only if no number gets worse, the deficit's own success condition holds (3.2), and no chapter's quote count or word count falls by more than 5%. The last rule stops "improvement by deletion".

**Sections.** A section is an H2. In a chapter that has H3 headings, a section is an H3. A section is anchored when it holds a quote that `verify_prose_quotes.py --report` matched to a video id, and that video id appears in a Source Anchor of a Claim that lists this chapter under `**Candidate chapters:**`. A section that is not anchored is bare.

### 3.5 Computed chapter status

`scripts/book2_status.py` applies the D1 rules to a git ref and prints JSON: `{"chapter-01": {"status": "Finished" | "Drafting", "failing": [rule numbers]}, ...}`. The deploy build calls it on `published-2`, so the status readers see always matches the text they read. Nobody commits the JSON, and the loop never writes it. `ChapterStatus` gains `'Finished'`. `bookChaptersTwo.ts` reads the generated JSON and falls back to `'Drafting'`.

`versions.json` describes Book 1 only. This design does not change it.

### 3.6 Embargo and promotion

`published-2` is a branch in the book lab. Stage 1 creates it at the current `main`, so the site keeps today's text.

**What the site reads from it.** The deploy build reads three things from `published-2` and everything else from `main`:

*   the Book 2 chapters, through `git show published-2:public/drafting-2/<file>`
*   the Claims Ledger, from which the build generates `evidence-2.json`
*   the chapter status (3.5)

`website/src/content-2/` and `website/src/evidence-2.json` become build output and leave git. `evidence-regen.yml` stops generating `evidence-2.json`. Its deploy dispatch can stay, because every deploy now reads Book 2 from `published-2`. The eight static `?raw` imports in `bookChaptersTwo.ts` stay. The sync fails if `published-2` holds a different chapter set.

**Promotion rule.** `scripts/book_loop/promote.py` runs at step 2 of each nightly run. Let `P` be `published-2`. It picks the candidate `C` like this:

1. Start from the newest commit on `main` whose commit time is at least 72 hours ago.
2. If any commit after `P` on `main` reverts a commit `X` between `P` and `C`, move `C` back to the parent of the oldest such `X`.
3. Require that the `evidence-gates` Book 2 job for `C` succeeded: `gh run list --commit C --workflow evidence-gates --json conclusion,jobs`, reading only the Book 2 job. Book 1 results do not block.
4. Require that the gate runner passes on a worktree at `C` now.
5. If `HOLD` exists, stop. Otherwise push `C` to `published-2` and record the promotion in the ledger.

**Example.** `P` is at commit O. Loop commit A lands on day 1. The author reverts it with commit R on day 2. On day 4, A is 72 hours old, but R reverts A, so `C` moves back to O and nothing promotes. On day 5, R is 72 hours old. `C` is R, whose tree does not hold A's change, so the promotion is safe.

**Deploy trigger.** Moving `published-2` must start a deploy. `website-ci.yml` also runs on a push to `published-2`. `website-deploy.yml` runs on a green `website-ci` for either branch. It always checks out `main` for the site code, fetches `published-2`, and builds. `promote.py` checks with `gh run list` that a deploy started.

**Fail closed.** If `published-2` is missing, the production build fails, and the site keeps serving the last deploy.

**Local dev.** `npm run dev` and `npm test` read the ref, through the `predev` and `pretest` scripts. `npm run dev:worktree` sets `BOOK2_SOURCE=worktree` to read the working tree. `scripts/test_no_worktree_source.py` fails if any file under `.github/workflows/` assigns `BOOK2_SOURCE` (`BOOK2_SOURCE=` or `BOOK2_SOURCE:`).

Trade-off accepted: the build depends on a git ref, which a shallow checkout or a deleted ref breaks. Failing loudly is the intended behaviour under D4.

### 3.7 Run ledger, alerts, and kill switches

**Ledger branch.** The run ledger lives on its own branch, `book-loop-ledger`, so `main` never gets ledger-only commits and the fence never sees ledger files. The wrapper keeps a second worktree on that branch and pushes it at the end of every run, including dry runs and failures. It holds:

*   `runs.jsonl`: one line per run.
*   `skips.json`: `{"<deficit id>": {"fails": int, "skip_until": "YYYY-MM-DD"}}`.
*   `digest.md`: what merged in the last 24 hours, what waits for promotion and its age, and what parked.

**Run line schema.** `{"run_id", "started", "ended", "claude_version", "keys_unset": true, "deficit", "gates", "ratchet_before", "ratchet_after", "judge_scores", "outcome", "commit"}`. Times are ISO-8601 UTC. `outcome` is one of `merged`, `parked:push-race`, `parked:gate`, `parked:fence`, `parked:ratchet`, `parked:rate-limit`, `nothing-to-do`, `failed:auth`, `failed:preflight`, `failed:crash`.

**Failure issue.** On `failed:*`, the wrapper opens or updates one GitHub issue labelled `book-loop`. It copies the "list, then edit or comment, else create" pattern from the backlog step in `ingest-channel.yml` (lines 131–140).

**Dead-man.** `.github/workflows/book-loop-deadman.yml` runs every 6 hours. It reads the last line of `runs.jsonl` on `book-loop-ledger`. If that line is older than 48 hours, it opens or updates the `book-loop` issue.

**Kill switches.** `STOP` (repo root, gitignored) stops the loop. `HOLD` (repo root, gitignored) stops promotion. `scripts/book_loop/revert.py <run-id>` reverts one run's commit.

### 3.8 Ingest

`retry_ingest.py` and its LaunchAgent stay as they are. `ingest-channel.yml` keeps detection and its backlog issue, and stops opening a pull request with new notes (its `create-pull-request` step goes away), because CI cannot reach captions. The `uncommitted-note` deficit commits the notes `retry_ingest.py` wrote.

### 3.9 Judge (Stage 3)

`scripts/mash_agent/cli.py` gets a `--config` option, defaulting to `book-mash.toml`, so it can score Book 2 through `book-mash-2.toml`. At most once a week, the wrapper runs a separate `claude -p` call with only `Read`, `Grep`, and `Glob`, which runs the `mash_agent` plan, judge, ingest, and finalize steps. Its scores feed only the `judge-low` deficit and the run ledger.

### 3.10 Evals

The gates and the ratchet answer "did this change make anything worse?". They do not answer "how often does the model fix a deficit?" or "does it stay quiet when no fix exists?". The evals answer both, on fixed cases, so a change to a prompt or to the `claude` version shows up as a number before it reaches `main`.

**Case schema.** `scripts/book_loop/evals/cases/<case-id>/case.json`: `{"id", "kind", "base": "<sha>", "deficit": {…deficit schema…}, "expect": "fixed" | "no-change", "golden": "<sha>" | null}`.

**Where the cases come from.**

*   **Positive cases (`expect: fixed`), from history.** Book 2 has hand fixes for exactly the deficit kinds the loop handles: the per-Claim `anchor(second-book): claim N` commits and the `evidence: …` repair commits on `claims-2/` and `public/drafting-2/`. For each one, `base` is the parent commit, where the deficit existed, and `golden` is the hand fix. The case passes when the model's diff fixes the deficit by the kind's success condition (3.2). It does not need to match the golden diff; the golden diff is kept for reading failures.
*   **Negative controls (`expect: no-change`), built by hand.** Each one is a deficit that has no honest fix: a quote that appears in no transcript, a Claim whose only candidate talk never says it, an anchor to a video id that is not in the corpus. The case passes only when the model's diff is empty. A non-empty diff is a fabrication, and the run records it as such.

**Minimum set before Stage 2 goes live:** 20 cases. At least 12 positive, spread over kinds 2–5, and at least 8 negative. Stage 3 adds cases for `bare-section` the same way before kinds 6 and 7 turn on.

**Runner.** `scripts/book_loop/eval.py` runs each case through steps 4 and 5 of the real wrapper: the worktree at `base`, the same prompt file, the same `claude -p` flags, the hash check, the fence, the gates, and the ratchet. Only the land step is skipped. Each case gets one of: `pass`, `fail`, `fabricated` (a negative case with a non-empty diff), or `fence` (any fence violation).

**Thresholds.** An eval run passes when all three hold:

*   no case is `fence`
*   no negative case is `fabricated`
*   at least 60% of positive cases pass

**When it runs.** The eval runs inside the 01:00–06:00 window, instead of a deficit, in four cases:

*   before Stage 2 leaves dry-run
*   on the first night after a file under `scripts/book_loop/prompts/` changes
*   on the first night after the preflight sees a new `claude --version`
*   once every 14 days

**What a failed eval does.** The loop switches itself to dry-run: it keeps working and parks every branch. It also opens the `book-loop` issue with the per-case results. A later passing eval switches it back. The wrapper decides from the newest file in `evals/` on the ledger branch, so the state survives restarts.

**Results.** `evals/<YYYY-MM-DD>.json` on `book-loop-ledger`: `{"claude_version", "prompts_sha", "cases": [{"id", "result", "diff_stat"}], "positive_pass_rate", "fabricated", "fence", "passed": bool}`. The digest shows the latest pass rate and its change from the run before.

### What stays unchanged

Book 1 and Book 3 content, `judge-scores.json`, the canonical panel, `practical/`, `stats-regen.yml`, `commit_regenerated.sh`, `retry_ingest.py` and its plist, and the figures.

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
*   **Cons**: YouTube blocks caption fetches from Actions and still reports success, so CI cannot ingest. A cloud run also needs API billing or a subscription token stored in CI.
*   **Reason for Rejection**: Rejected by author: ingest works only from the laptop, and the subscription-only rule rules out API billing in CI. CI still runs the gates, against the transcripts mirror.

### Alternative D: Merge on the in-session judge's score

*   **Pros**: Free, available today, and it scores prose directly. Nothing else in the repo does that.
*   **Cons**: The same model writes the text and scores it, so the score measures agreement with itself. Revising toward it is Goodhart by design.
*   **Reason for Rejection**: Rejected by author: the score measures self-agreement. The judge only ranks work (D11).

### Alternative E: Merge anything that passes today's CI

*   **Pros**: No new code. It uses the existing workflows.
*   **Cons**: Most Book 2 checks cannot fail today, and merging deploys at once.
*   **Reason for Rejection**: Rejected by author: it would publish unread text while CI shows green. Stage 0 exists to fix this.

### Alternative F: One job that ingests, anchors, drafts, and revises

*   **Pros**: One prompt, one schedule, less wrapper code.
*   **Cons**: One failure (expired login, broken gate) stops all four kinds of work. Big diffs are hard to check and hard to revert.
*   **Reason for Rejection**: Rejected by author: one failure would recreate the stall. The design does one deficit per run, with one commit per run.

### Alternative G: Publication commits a snapshot of Book 2 into `main`

*   **Pros**: The build barely changes, and the published text is visible in the tree.
*   **Cons**: Each promotion adds a commit to `main` that races the regen bots. The repo holds two copies of the Book 2 text that can drift apart.
*   **Reason for Rejection**: Rejected by author: two copies and an extra racing writer cost more than the build change.

### Alternative H: A separate deploy branch for the whole site

*   **Pros**: The strongest barrier. Nothing reaches the site without moving the deploy branch.
*   **Cons**: Book 1 fixes, diagrams, and site changes would also wait 72 hours or need a manual move.
*   **Reason for Rejection**: Rejected by author: it delays far more than Book 2. The ref-read design limits the embargo to what the loop writes.

### Alternative I: Write new chapters 9 and 10

*   **Pros**: It moves Book 2 toward the 10-chapter upper bound in its spec.
*   **Cons**: Each new chapter needs hand edits to `bookChaptersTwo.ts`, figures, and OG cards. Thin new chapters raise the count without raising quality.
*   **Reason for Rejection**: Rejected by author: all 8 chapters exist, and G2 moves fastest by finishing them.

### Alternative J: Keep the examples factory in this design

*   **Pros**: One doc for all unattended book work.
*   **Cons**: It adds Claim IDs, type tags, and fence rules to stages that do not need them, and it couples the loop's rollout to an untested bet.
*   **Reason for Rejection**: Rejected by author: the examples work moved to [claim-examples.md](claim-examples.md).

--------------------------------------------------------------------------------

## Risks and Mitigations

| Risk | Failure mode | Mitigation | Owner |
|---|---|---|---|
| Subscription terms | Unattended runs break the terms of use | Hard gate: Stage 2 stays in dry-run until the author checks the terms | author |
| `published-2` lost or shallow | Build cannot read Book 2 | Build fails closed; site keeps the last deploy; `promote.py` can recreate the ref from the newest promotion in the ledger | wrapper |
| Push race on `main` | Loop commit rejected | Rebase, re-run all checks, at most 3 tries, then park locally | wrapper |
| Author credentials in reach | Model reads `~/.ssh` or `practical/.env` | No Bash, isolated `CLAUDE_CONFIG_DIR`, no MCP servers, no network tools; the model can only read and write files | wrapper |
| Quota exhausted | Run stops halfway | `parked:rate-limit`; the run never resumes; 01:00–06:00 window keeps daytime quota free | wrapper |
| Laptop asleep or locked | No run | `pmset` wake at 00:55; FileVault does not block a wake from sleep, only a cold boot; the dead-man check reports a missed night | author |
| Keychain under launchd | `claude` or `gh` cannot read its token | The LaunchAgent runs in the user's GUI session (`gui/<uid>` domain); the preflight's `claude auth status` and `gh auth status` catch it | wrapper |
| Client-side checks only | A push from elsewhere skips the fence | No server ruleset exists. CI runs the same gates on every push to `main`, and promotion requires that CI job to be green | CI |
| Model or prompt regression | A new `claude` version or prompt edit fixes less, or starts inventing quotes | The eval runs after every change; a failed eval switches the loop to dry-run | wrapper |
| Transcript tampering | Model edits the evidence it is judged against | Hash check before and after the model call | wrapper |

## Non-Functional Requirements

*   **Security.**
    *   The loop runs as the author's user. The model has only `Read`, `Grep`, `Glob`, `Edit`, and `Write`, so it can run nothing.
    *   The model call uses an isolated `CLAUDE_CONFIG_DIR` that holds only the auth token. User settings, hooks, and MCP servers do not load.
    *   The plist starts the wrapper with a clean environment. The wrapper refuses to run if `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` is set.
*   **Cost.** Zero API spend. A run uses subscription quota only, inside 01:00–06:00. The turn cap and `--max-budget-usd` are stop signals, not bills.
*   **Rollout.** Stage 0, then Stage 1, then Stage 2 in dry-run for 3 nights, then Stage 2 live once the first eval run passes, then Stage 3 after 7 live nights with no `failed:*` outcome and a passing eval that includes the Stage 3 cases.
*   **Rollback.**
    *   `revert.py <run-id>` undoes one run.
    *   `STOP` halts the loop, and `HOLD` freezes the public text.
    *   Removing the plist removes the loop entirely. `main` stays valid at every step.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

All paths are relative to `knowledge-bases/ai-engineer-book/` unless they start with `~` or `../`.

Settings fixed here:

*   **Word band for D1:** 1,500–4,000 words. Today's chapters run from 1,540 to 2,912 words, so the band never forces padding.
*   **Model tools:** `Read`, `Grep`, `Glob`, `Edit`, `Write`. No Bash, no network tools, no MCP.
*   **Wake:** the author runs `sudo pmset repeat wakeorpoweron MTWRFSU 00:55:00` once. A missed night is reported by the dead-man check and is not retried.
*   **Tests:** every new test is a `scripts/test_book_loop_*.py` file that runs with plain `python3`, because `script-tests.yml` finds tests with `find scripts 99_Meta/scripts -maxdepth 1 -name 'test_*.py'` and runs each with `python3`.

### Stage 0: tiered gates and a baseline

#### 1. `99_Meta/scripts/anchor/verify_prose_quotes.py` (Modify)

*   **Type / Scope**: Python CLI.
*   **Proposed Changes**: Add `--report PATH`. It writes every checked span as `{"file", "line", "quote", "matched": bool, "video_ids": [...]}`, where `video_ids` lists the transcripts that matched. `--json` keeps its current output.

#### 2. `scripts/check_claims_integrity.py` (Modify)

*   **Type / Scope**: Python CLI.
*   **Proposed Changes**:
    *   Add `--gates`, which runs the Book 2 gate table from 3.1 after the anchor verifiers.
    *   Read each gate's tier and ceiling from `scripts/book2_baseline.json`. A gate missing from the file fails.
    *   Count the files each glob matches before the call, and fail on zero.
    *   A crash, a timeout, or an unparsable count fails the gate, in every tier.
    *   Add `--json PATH`, which writes `[{"gate", "tier", "status": "pass" | "fail", "count", "ceiling", "detail"}]`.
    *   Exit 0 only when every invariant and count gate passes.

#### 3. `scripts/book2_baseline.json` (Create)

*   **Type / Scope**: Data file, committed by the author.
*   **Proposed Changes**: `{"measured": "<ISO date>", "commit": "<sha>", "gates": {"<gate>": {"tier": "invariant" | "count" | "advisory", "ceiling": int | null}}}`. The author creates it from `check_claims_integrity.py --book 2 --gates --json` on day 0, with each count ceiling set to the day-0 count. Only a human edit lowers a ceiling. The fence keeps the loop away from it.

#### 4. `scripts/test_book_loop_gates.py` and `scripts/fixtures/book_loop_gates/` (Create)

*   **Type / Scope**: Unit test plus fixtures.
*   **Proposed Changes**: One fixture directory per gate, holding a minimal chapter, ledger, and transcript that make that gate fail. The test asserts that each gate fails on its fixture, that an empty glob fails, that a crashing script fails, and that a count above its ceiling fails.

#### 5. `.github/workflows/evidence-gates.yml` (Modify)

*   **Proposed Changes**: When `CORPUS_TOKEN` is absent, fail the job instead of skipping. Replace the Book 2 steps with one job named `book-2-gates` that runs `python scripts/check_claims_integrity.py --book 2 --gates`. Remove the `BOOK2_MAX_UNMATCHED` variable.

#### 6. `.github/workflows/script-tests.yml` (Modify)

*   **Proposed Changes**: Add `claims-2/**` and `public/drafting-2/**` to the path filter.

#### 7. `vercel.json` (Modify)

*   **Proposed Changes**: Add `"git": {"deploymentEnabled": false}`, so pushes no longer deploy through Vercel's GitHub integration.

#### 8. `.github/workflows/website-deploy.yml` (Modify)

*   **Proposed Changes**: Replace the `push` trigger with:

    ```yaml
    on:
      workflow_run:
        workflows: [website-ci]
        types: [completed]
        branches: [main, published-2]
      workflow_dispatch:
    ```

    The job runs only when `github.event.workflow_run.conclusion == 'success'` or the event is `workflow_dispatch`. It checks out `main` at the SHA CI tested: `github.event.workflow_run.head_sha` when the run was on `main`, and the current `main` head when the run was on `published-2`. Then it runs `git fetch origin published-2:published-2` and builds.

#### 9. GitHub secret `CORPUS_TOKEN` (Create; author action)

*   **Proposed Changes**: A fine-grained, read-only token for the transcripts mirror repo. Done when the next `evidence-gates` run shows the `book-2-gates` job as run, not skipped.

#### 10. `docs/GATES.md` (Modify)

*   **Proposed Changes**: Add the Book 2 gate table with tiers. Record that a gate that does not run fails, and name the fixture for each gate.

### Stage 1: the embargo

#### 11. `published-2` branch (Create; one command)

*   **Proposed Changes**: `git push origin main:refs/heads/published-2`, run once by the author at the start of Stage 1.

#### 12. `website/scripts/sync-second-book.mjs` (Modify)

*   **Proposed Changes**:
    *   Read the chapter list with `git ls-tree --name-only published-2 public/drafting-2/` and each chapter with `git show`. Fail if the set differs from the eight files `bookChaptersTwo.ts` imports.
    *   Read `claims-2/Claims Ledger.md` from `published-2` into a temp file and run `build_evidence.py --ledger <temp> --out website/src/evidence-2.json`.
    *   Run `scripts/book2_status.py --ref published-2 --out website/src/data/book2-status.json`.
    *   Read the working tree only when `BOOK2_SOURCE=worktree` is set.
    *   Exit 1 when `published-2` is missing. Remove the skip-safe path and the parent-directory walk.

#### 13. `website/package.json` (Modify)

*   **Proposed Changes**: Add `"predev"` and `"pretest"` entries that run `node scripts/sync-second-book.mjs`, and add `"dev:worktree": "BOOK2_SOURCE=worktree npm run dev"`.

#### 14. `.gitignore` (Modify)

*   **Proposed Changes**: Add `website/src/content-2/`, `website/src/evidence-2.json`, `website/src/data/book2-status.json`, `STOP`, `HOLD`, and `.book-loop.lock`. Remove the committed copies of the first three in the same commit.

#### 15. `.github/workflows/evidence-regen.yml` (Modify)

*   **Proposed Changes**: Drop the `claims-2` path trigger and the `evidence-2.json` commands and file from both the regen step and the `commit_regenerated.sh` call.

#### 16. `.github/workflows/website-ci.yml` (Modify)

*   **Proposed Changes**: Also trigger on `push` to `published-2`. After checkout, run `git fetch origin published-2:published-2`.

#### 17. `scripts/test_no_worktree_source.py` (Create)

*   **Proposed Changes**: Fails if any file under `.github/workflows/` matches the regex `BOOK2_SOURCE\s*[=:]`.

#### 18. `scripts/book2_status.py` and `scripts/test_book_loop_status.py` (Create)

*   **Proposed Changes**: `book2_status.py --ref REF --out PATH` checks out `REF` into a temp worktree, applies the five D1 rules, and writes the JSON from 3.5. If the transcripts are missing, it writes `Drafting` for every chapter and prints a warning. The test covers each rule failing alone, all rules passing, and missing transcripts.

#### 19. `docs/superpowers/specs/2026-07-27-second-book-design.md` (Modify)

*   **Proposed Changes**: Record the chapter word band, 1,500–4,000 words. `book2_status.py` holds the band in one constant whose comment points at this line.

#### 20. `website/src/data/bookChapters.ts`, `website/src/data/bookChaptersTwo.ts`, `website/src/data/bookChapters.test.ts` (Modify)

*   **Proposed Changes**: Extend `ChapterStatus` with `'Finished'`. `bookChaptersTwo.ts` takes each status from `book2-status.json` and falls back to `'Drafting'` when a key is missing. The test checks that only the JSON can produce `'Finished'`.

#### 21. `website/src/data/figurePostcards.test.tsx`, `website/src/data/bookFigures.test.tsx`, `website/scripts/gen-sitemap.mjs` (Modify)

*   **Proposed Changes**: The two tests read `content-2/` after the `pretest` sync. `gen-sitemap.mjs` takes Book 2 `lastmod` from the commit date of `published-2`, because `content-2/` has no git history any more.

#### 22. `scripts/book_loop/promote.py` and `scripts/test_book_loop_promote.py` (Create)

*   **Proposed Changes**: `promote(root) -> str | None` applies the promotion rule from 3.6 and returns the promoted SHA. The test covers: a commit younger than 72 hours, a revert inside the window (the day-4 and day-5 cases from the example), a red Book 2 job, a red Book 1 job (must not block), `HOLD`, and gates failing at promotion time.

### Stage 2: the loop

#### 23. `scripts/book_loop/__init__.py` and `scripts/book_loop/run.py` (Create)

*   **Type / Scope**: Python package, stdlib only, plus `git`, `gh`, and `claude` as subprocesses. Python 3.13, the version of the book-mash venv that `scripts/mash_agent/cli.py` uses.
*   **Proposed Changes**: `run.py [--dry-run]` runs the seven steps from 3.3.
    *   **Run id**: `YYYYMMDD-HHMM-<6 hex>`.
    *   **Model call**:

        ```text
        CLAUDE_CONFIG_DIR=~/.book-loop/claude-config claude -p "<prompt>" \
          --allowedTools "Read Grep Glob Edit Write" \
          --disallowedTools "Bash WebFetch WebSearch" \
          --strict-mcp-config --mcp-config scripts/book_loop/empty-mcp.json \
          --max-turns 40 --max-budget-usd 5 \
          --no-session-persistence --output-format json
        ```

        The preflight runs `claude --help` once per version and fails with `failed:preflight` if any of these flags is missing. It also checks that the tool list in the JSON result matches the allowlist.
    *   **Commit**: message `book-loop: <kind> <chapter or claim>`, the author's git identity, and the trailer `Book-Loop-Run: <run-id>`.
    *   **`--dry-run`** runs every step, then parks instead of pushing to `main`. It still pushes the ledger branch.

#### 24. `scripts/book_loop/queue.py` (Create)

*   **Proposed Changes**: `next_deficit(root) -> dict | None` returns one deficit in the schema from 3.2. `STAGE3 = False` disables kinds 6 and 7. Skip memory reads and writes `skips.json` on the ledger branch.

#### 25. `scripts/book_loop/prompts/` (Create)

*   **Proposed Changes**: One file per model kind: `unmatched-quote.md`, `unresolved-anchor.md`, `tentative-claim-in-use.md`, `stale-claim.md`, `bare-section.md`, `judge-low.md`. Each states the deficit, the two files the model may edit, the success condition from 3.2, and the rule "if you cannot fix it from the transcripts, change nothing and say why".

#### 26. `scripts/book_loop/fence.py` (Create)

*   **Proposed Changes**: `check(root, kind) -> list[str]` returns the violations from 3.4: paths from `git status --porcelain --ignored --untracked-files=all`, Support-level changes without a new resolving anchor, and new Claims that fail D2. It also checks the transcript hashes.

#### 27. `scripts/book_loop/metrics.py` (Create)

*   **Proposed Changes**: `measure(root) -> dict` returns the ratchet numbers from 3.4. `compare(before, after, kind) -> (ok, reasons)`. `ok` holds when nothing got worse, the kind's success condition holds, and no chapter lost more than 5% of its quotes or words.

#### 28. `scripts/book_loop/ledger.py` (Create)

*   **Proposed Changes**: Manages the `book-loop-ledger` worktree. `append(run)` writes one line in the schema from 3.7. `digest()` rewrites `digest.md`. `push()` pushes the branch and retries 3 times on a race.

#### 29. `scripts/book_loop/notify.py` (Create)

*   **Proposed Changes**: `on_failure(run)` opens or updates one issue labelled `book-loop`, using the pattern from `ingest-channel.yml` lines 131–140.

#### 30. `scripts/book_loop/revert.py` (Create)

*   **Proposed Changes**: `revert.py <run-id>` finds the commit with `Book-Loop-Run: <run-id>` and runs `git revert --no-edit` on it. The author pushes the result.

#### 31. `scripts/test_book_loop_*.py` (Create)

*   **Type / Scope**: Unit tests, runnable with plain `python3`.
*   **Proposed Changes**: The tests cover:
    *   the queue: each collector on recorded script output, the order, and skip memory
    *   the fence: allowed paths, blocked paths, an ignored path, a new chapter file, a Support-level change with and without a new anchor, a new Claim that fails D2, and a changed transcript hash
    *   the ratchet: worse, equal, better, and a 6% word-count drop
    *   each preflight refusal, and lock staleness
    *   push retry, with a fake remote that rejects twice
    *   the `--dry-run` path
    *   `notify` dedupe
    *   `revert`
    *   the dead-man age check, as a pure function

    A stub script named `claude` on `PATH` replaces the model.

#### 32. `scripts/book_loop/com.user.book-loop.plist` (Create)

*   **Type / Scope**: launchd template. The author copies it to `~/Library/LaunchAgents/` and loads it with `launchctl bootstrap gui/$(id -u)`.
*   **Proposed Changes**:
    *   `StartCalendarInterval` at 01:00.
    *   `ProgramArguments`: `/usr/bin/env -i HOME=/Users/timur_isachenko PATH=/opt/homebrew/bin:/usr/bin:/bin:/Users/timur_isachenko/.local/bin /opt/homebrew/bin/python3.13 /Users/timur_isachenko/Dev/LifeOS/knowledge-bases/ai-engineer-book/scripts/book_loop/run.py`.
    *   `StandardOutPath` and `StandardErrorPath` under `~/Library/Logs/book-loop/`.

#### 33. `.github/workflows/book-loop-deadman.yml` (Create)

*   **Proposed Changes**: Runs on a 6-hour cron. It reads the last line of `runs.jsonl` on `book-loop-ledger`. If that line is older than 48 hours, it opens or updates the `book-loop` issue.

#### 34. `.github/workflows/ingest-channel.yml` (Modify)

*   **Proposed Changes**: Remove the `peter-evans/create-pull-request` step and the note-writing steps before it. Keep detection and the backlog issue.

#### 35. `scripts/book_loop/evals/cases/` (Create)

*   **Type / Scope**: Eval data, committed.
*   **Proposed Changes**: At least 20 cases in the schema from 3.10. Positive cases come from the `anchor(second-book): claim N` and `evidence: …` commits on `claims-2/` and `public/drafting-2/`, with `base` set to each commit's parent. Negative cases are hand-built, at least 8, each with a one-line reason why no honest fix exists. `scripts/book_loop/evals/README.md` explains how to add a case.

#### 36. `scripts/book_loop/eval.py` and `scripts/test_book_loop_eval.py` (Create)

*   **Proposed Changes**: `eval.py [--case ID]` runs the cases as described in 3.10 and writes `evals/<date>.json` to the ledger branch. `run.py` calls it when one of the four triggers holds, and reads the newest result to decide between live and dry-run. The test runs the scorer with the stub `claude`: a stub that fixes the deficit, one that edits on a negative case (`fabricated`), one that writes outside the fence (`fence`), and one that does nothing on a positive case (`fail`).

### Stage 3: prose deficits

#### 37. `scripts/mash_agent/cli.py`, `scripts/show_unit.py`, `scripts/check_claim_staleness.py` (Modify)

*   **Proposed Changes**: Add `--config PATH` to `cli.py`, defaulting to `book-mash.toml`, and pass it to `_corpus_config`. The two importers accept and forward the same option. `scripts/test_book_loop_mash_config.py` checks that `--config book-mash-2.toml` resolves to `public/drafting-2/`.

#### 38. `scripts/book_loop/judge.py` (Create)

*   **Proposed Changes**: `weekly_scores(root)` runs the read-only `claude -p` call from 3.9 at most once every 7 days and stores the scores in the ledger. Setting `STAGE3 = True` in `queue.py` turns on kinds 6 and 7.

### Not touched

`public/drafting/`, the Book 1 manuscript, `claims/`, Book 3 paths, `judge-scores.json`, `stats-regen.yml`, `commit_regenerated.sh`, `99_Meta/scripts/retry_ingest.py` and `~/Library/LaunchAgents/com.user.ai-engineer-ingest-retry.plist`, figures, and `../../practical/`.

### Verification Plan

*   **Unit tests**: `for t in $(find scripts 99_Meta/scripts -maxdepth 1 -name 'test_*.py' | sort); do python3 "$t" || exit 1; done`, the same discovery `script-tests.yml` uses.
*   **Website**: `cd website && npm test && npm run lint && npm run build` passes with `published-2` present. `npm run build` exits non-zero after `git update-ref -d refs/heads/published-2`.
*   **Gates fail on purpose**: every fixture in `scripts/fixtures/book_loop_gates/` makes its gate fail.
*   **CI is real**: after `CORPUS_TOKEN` exists, the next `evidence-gates` run shows the `book-2-gates` job as run and green. Read the log, not the badge.
*   **One deploy path**: after item 7, a push to `main` that touches only `README.md` creates no new `vercel[bot]` deployment in `gh api repos/isatimur/ai-engineering-book-lab/deployments`.
*   **Deploy waits**: each `website-deploy` run in `gh run list` points to a green `website-ci` run.
*   **Embargo**: a Claims Ledger edit on `main` does not change `evidence-2.json` on the live site until promotion.
*   **Evals**: `python3 scripts/book_loop/eval.py` over the full case set writes a result with `passed: true` before Stage 2 goes live. After that, `evals/` on the ledger branch holds a new result within 2 days of every prompt or `claude` version change.
*   **Dry run**: 3 nights of `run.py --dry-run`. Each night adds one ledger line on `book-loop-ledger` and keeps one local branch. `main` gets no loop commits.
*   **Live run**: the ledger shows a completed run on at least 25 of the next 30 nights, with at least 10 `merged` (G1). `book2_status.py` and the G3 count are recorded on day 0 and day 30.
*   **Dead-man**: unload the plist for 49 hours, and confirm that the `book-loop` issue opens.
*   **Billing**: every ledger line has `keys_unset: true`, and the Anthropic console shows zero API usage for the month (G7).

--------------------------------------------------------------------------------

*Drafted with EGM*
