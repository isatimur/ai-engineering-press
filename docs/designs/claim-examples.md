# Claim examples: a hand-run test of runnable examples for Book 2

*   **Author:** isatimur
*   **Status:** Draft
*   **Date:** 2026-11-30

--------------------------------------------------------------------------------

## Overview

This doc holds the "factory" part that was split out of `book-loop.md`. The author wants Book 2 to come with runnable examples, and later with lessons whose exercises check themselves. Before any loop writes examples, one hand-run slice tests the bet: can an example for a Claim be judged honestly when a model writes the code?

This doc is a stub. It records the decisions made during the brainstorm. It goes through its own review before any work starts. It depends on nothing in `book-loop.md`, and `book-loop.md` depends on nothing here.

## Decisions carried over from the brainstorm

*   **D12. Examples illustrate a Claim. They never prove it.** A passing test never raises a Support level and never counts toward any book-loop goal.
*   **D13. Claim IDs and types.** In one attended session, every Claim in `claims-2/Claims Ledger.md` gets a permanent ID (`B2-C001`…) and a type tag (`empirical`, `mechanism`, `procedure`). Only `mechanism` Claims get examples.
*   **D14. Examples run in CI only.** A workflow with no secrets, `permissions: contents: read`, stdlib Python only, and no network. The laptop never runs model-written code.
*   **D15. Lessons wait** for the slice result. When they come, they are built from the example and its frozen tests.
*   **D16. `practical/` stays untouched.**
*   **D17. Rotate the keys in `practical/.env`** before this slice starts.

## Slice outline

*   **Layout.** `examples-2/B2-Cnnn/` holds `example.py`, `test_example.py`, `SOURCE.md` (provenance: `linked-repo@sha` or `model-written`, the Claim ID, and the sha256 of the Claim text), and `tests.sha256`.
*   **Frozen tests.** A separate session sees only the Claim and its anchor. It writes `test_example.py`, which must fail against an empty stub. The author commits it with its hash. The code-writing session cannot edit it.
*   **CI gate.** `.github/workflows/examples-2.yml` checks `tests.sha256`, runs the tests three times with `PYTHONHASHSEED=0`, then runs `mutmut` and fails below a 70% kill rate. It fails on `skip`, `xfail`, or any import outside the standard library.
*   **Result.** `examples-2/RESULTS.md` records, per Claim: passed, tests changed, and whether the code shows the Claim (the author's judgment). The bet holds if 2 of 3 `mechanism` Claims pass honestly.

## Alternatives already rejected

*   **Example tests as the outside judge for Claims and prose.** Rejected by author: a test judges code. It cannot judge an empirical Claim, and it says nothing about prose.
*   **One example per Claim, harvested from talks and articles.** Rejected by author: most Book 2 Claims are empirical. Linked repos exist for under 4% of talks. Reading code from video frames breaks the "never burst YouTube" rule. Articles have no corpus.
*   **Lessons as separate content.** Rejected by author: lessons drift, and a loop that writes the exercise, the solution, and the checker proves only self-agreement.
*   **Examples in `practical/`.** Rejected by author: wrong book, wrong product, and secrets nearby.

--------------------------------------------------------------------------------

*Drafted with EGM*
