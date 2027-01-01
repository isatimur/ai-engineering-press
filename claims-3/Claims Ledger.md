# Claims Ledger — Third Book

The third book cites talks, like the first two: 133 corpus talks are assigned
across its 12 chapters. Those Claims carry ordinary **Source Anchors**. Book 3
adds a second anchor kind for its worked examples, which are repository
incidents: a commit, a GitHub Actions run, a file, a range of dates or commits.
Such a Claim carries an **Artifact anchor**. ADR 0003
(`docs/adr/0003-artifact-anchors.md`) defines the form.

This ledger holds both kinds, so both verifiers read it.
`99_Meta/scripts/anchor/verify_ledger.py` checks Source Anchors and
`scripts/verify_artifact_anchors.py` checks Artifact anchors. Each is blind to
the other kind and reports it as zero anchors, so running only one would leave
half this ledger checked by nothing. `scripts/check_claims_integrity.py --book 3`
runs both.

An Artifact anchor has four fields:

- `kind` is one of `commit`, `run`, `file`, `range`.
- `ref` names the artifact: a commit SHA, a run id, a repo-relative path, or a
  `<start>..<end>` range.
- `date` is the date of the artifact, as `YYYY-MM-DD`.
- `excerpt` is the verbatim text the Claim rests on.

A check returns `pass`, `fail` or `unverifiable`. `unverifiable` means the evidence
expired or the history is incomplete. A `run` anchor resolves against a capture
file in `research_passes/`, because GitHub expires Actions logs after 90 days.

When you write a `run` anchor, put the run id and the **raw log line, verbatim**,
into the same research pass: the line as `gh run view <id> --log` printed it,
with the runner's timestamp prefix and the colour codes removed and nothing else
changed. A sentence describing the run is not evidence of it. Write that line
into the capture's own prose. Pasting the anchor block alone proves nothing —
the verifier subtracts every anchor block from a capture before searching it,
so a block can never certify itself.

Example of the form (inside a fence, so the verifier skips it):

````
**Artifact anchor:**
- kind: commit
- ref: 0000000
- date: 2026-01-01
- excerpt: a verbatim line from the diff
````

## 1) Code generation was never the bottleneck, so faster generation alone attacks a small share of the value stream
- **Why it matters:** Even perfect, instant code would touch only a small part of the path from idea to shipped change. Goldratt's rule then explains why a real time saving can leave delivery no faster: the hour was saved on a stage that does not control the outcome.
- **Support level:** strong
- **Supporting sources:**
  - [[1216-Se8jHLliLXE-the-state-of-ai-in-software-development-data-from-400-orgs-justin-reock-dx|#1216 — Justin Reock, DX]] — data from 400+ organizations; generation was never the constraint.
    - **Anchor:** `Se8jHLliLXE` 00:15:01.440 → 00:15:03.519 · confidence: high
    - **Quote:** "code generation was never the bottleneck in the first place,"
  - [[1216-Se8jHLliLXE-the-state-of-ai-in-software-development-data-from-400-orgs-justin-reock-dx|#1216 — Justin Reock, DX]] — perfect models would still reach only 14 to 16% of the value stream.
    - **Anchor:** `Se8jHLliLXE` 00:15:10.880 → 00:15:15.360 · confidence: high
    - **Quote:** "still only be attacking anywhere from maybe 14 to 16% of the overall value stream."
    - **Currency checked (2026-11-23):** still current. Swept the 282 talks ingested after #1216 for a percentage share of the value stream, the SDLC or developer time spent coding: 0 hits. The figure is the speaker's hypothetical, so it dates only with his framing.
  - [[1216-Se8jHLliLXE-the-state-of-ai-in-software-development-data-from-400-orgs-justin-reock-dx|#1216 — Justin Reock, DX]] — Goldratt's theory-of-constraints rule; time savings eclipsed by meetings and context switching.
    - **Anchor:** `Se8jHLliLXE` 00:16:15.360 → 00:16:17.759 · confidence: high
    - **Quote:** "an hour saved on something that isn't the bottleneck is worthless."
  - [[062-PmZDupFP3UM-leadership-in-ai-assisted-engineering-justin-reock-dx-acq-atlassian|#62 — Justin Reock, DX]] — the same opinion in a second talk, stated without data.
    - **Anchor:** `PmZDupFP3UM` 00:04:59.600 → 00:05:02.960 · confidence: high
    - **Quote:** "For most organizations, writing code has never been the bottleneck,"
- **Caveats / counterevidence:** The 14 to 16% figure is a hypothetical, not a measurement. Both talks come from one speaker and one research firm. The figure of almost 140,000 engineers in #62 belongs to a later point, about time savings lost to context switching and meetings.
- **Candidate chapters:** 1
- **Reusable phrasing:** Grant the models everything they claim, and the ceiling is still low. Most of the distance from idea to shipped change was never typing.

## 2) A leading group of firms reports gains beyond faster coding, and the datasets disagree on how large they are
- **Why it matters:** A fifth to a quarter of large firms in a McKinsey survey report 2x end to end. In DX's data the median gain was 7.7% and nobody reached 2x. Both agree that buying the tool is not enough.
- **Support level:** moderate
- **Supporting sources:**
  - [[1618-21tuT-e4NVo-what-the-top-companies-do-differently-with-ai-coding-martin-harrysson-prakhar-dixit-mckins|#1618 — Martin Harrysson & Prakhar Dixit, McKinsey]] — survey of large-enterprise clients; a leading group sees large benefits.
    - **Anchor:** `21tuT-e4NVo` 00:02:51.092 → 00:02:58.772 · confidence: high
    - **Quote:** "There's a 20 25% of of companies that are really starting to see some some pretty massive benefits."
    - **Currency checked (2026-11-23):** still current, on thin ground: only 15 talks were ingested after #1618. Swept them for a share of companies, organizations or enterprises seeing gains: 0 hits.
  - [[1618-21tuT-e4NVo-what-the-top-companies-do-differently-with-ai-coding-martin-harrysson-prakhar-dixit-mckins|#1618 — Martin Harrysson & Prakhar Dixit, McKinsey]] — the benefit is not slightly faster coding.
    - **Anchor:** `21tuT-e4NVo` 00:03:02.492 → 00:03:08.292 · confidence: high
    - **Quote:** "not just the sort of 10 15 20% like a little bit faster coding"
    - **Currency checked (2026-11-23):** still current, on thin ground: only 15 talks were ingested after #1618. Swept them for a share of companies, organizations or enterprises seeing gains: 0 hits.
  - [[1618-21tuT-e4NVo-what-the-top-companies-do-differently-with-ai-coding-martin-harrysson-prakhar-dixit-mckins|#1618 — Martin Harrysson & Prakhar Dixit, McKinsey]] — the leading group sees 2x end-to-end improvement.
    - **Anchor:** `21tuT-e4NVo` 00:03:11.892 → 00:03:14.932 · confidence: high
    - **Quote:** "real, you know, 2x like end-to-end improvements."
    - **Currency checked (2026-11-23):** still current, on thin ground: only 15 talks were ingested after #1618. Swept them for a 2x or 3x end-to-end, productivity or throughput figure: 0 hits.
- **Caveats / counterevidence:** A survey of a few hundred large-enterprise clients, who report their own results. It does not isolate which changes produced the gain. Reock (#1216, same talk as claim 1) reports the contrary evidence: a median 7.7% on one speed metric, top performers in the 70% range, and "Nobody hit 2x".
- **Candidate chapters:** 1
- **Reusable phrasing:** The datasets do not agree on the size of the prize. They agree that buying the tool is not enough.

## 3) The constraint moved to verification and to the human who steers the agents
- **Why it matters:** Generation stopped being the limit; confidence and attention became the limit. Specification, judgment, review and release did not get cheaper, and more output now arrives at them per hour.
- **Support level:** strong
- **Supporting sources:**
  - [[1222-HLTa7Vcs4X0-why-ai-didn-t-actually-make-you-ship-faster-gabriel-spencer-harper-meticulous|#1222 — Gabriel Spencer-Harper, Meticulous]] — without exhaustive verification, the person verifying code becomes the bottleneck.
    - **Anchor:** `HLTa7Vcs4X0` 00:00:55.199 → 00:01:01.840 · confidence: high
    - **Quote:** "someone somewhere at your organization is spending time verifying code and that is now your new bottleneck"
  - [[1204-YIVkERhy8xo-we-re-the-bottleneck-but-we-don-t-have-to-be-ido-salomon-agentcraft|#1204 — Ido Salomon, AgentCraft]] — many agents do not multiply output, because each needs steering and review.
    - **Anchor:** `YIVkERhy8xo` 00:01:21.360 → 00:01:28.640 · confidence: high
    - **Quote:** "each one of these agents requires you to steer them direct them review them and when it's at scale especially it's just exhausting"
  - [[1204-YIVkERhy8xo-we-re-the-bottleneck-but-we-don-t-have-to-be-ido-salomon-agentcraft|#1204 — Ido Salomon, AgentCraft]] — the person is the bottleneck, but need not stay one.
    - **Anchor:** `YIVkERhy8xo` 00:13:35.600 → 00:13:38.320 · confidence: high
    - **Quote:** "we are the bottleneck, but we don't have to be."
- **Caveats / counterevidence:** Both speakers sell tools that address the bottleneck they name (verification, agent orchestration).
- **Candidate chapters:** 1
- **Reusable phrasing:** Generation stopped being the limit. Confidence became the limit.

## 4) Understanding is the deeper constraint, and better agents do not pay it down
- **Why it matters:** Understanding is not only for catching mistakes; it is what a person carries into the next iteration. A team can stay productive without it for a while, but it loses the ability to have the next idea. This cognitive debt sits in people, where no model upgrade reaches it.
- **Support level:** moderate
- **Supporting sources:**
  - [[831-WkBPX-oDMnA-understanding-is-the-new-bottleneck-geoffrey-litt-notion|#831 — Geoffrey Litt, Notion]] — the common hope that smarter agents mean we need not understand.
    - **Anchor:** `WkBPX-oDMnA` 00:04:00.200 → 00:04:01.400 · confidence: high
    - **Quote:** "we we don't have to understand it all,"
  - [[831-WkBPX-oDMnA-understanding-is-the-new-bottleneck-geoffrey-litt-notion|#831 — Geoffrey Litt, Notion]] — the deeper reason is understanding to participate.
    - **Anchor:** `WkBPX-oDMnA` 00:04:08.760 → 00:04:12.800 · confidence: high
    - **Quote:** "There is a deeper reason to understand what's going on, and that's understanding to participate."
  - [[831-WkBPX-oDMnA-understanding-is-the-new-bottleneck-geoffrey-litt-notion|#831 — Geoffrey Litt, Notion]] — understanding is what you carry from loop to loop.
    - **Anchor:** `WkBPX-oDMnA` 00:04:19.799 → 00:04:32.360 · confidence: low
    - **Quote:** "When you review what's happening and get in the loop, you come away changed. You understand something, and that understanding is what you take to the next loop, and the next, and the next."
  - [[831-WkBPX-oDMnA-understanding-is-the-new-bottleneck-geoffrey-litt-notion|#831 — Geoffrey Litt, Notion]] — cognitive debt cannot be removed by better agents.
    - **Anchor:** `WkBPX-oDMnA` 00:05:14.360 → 00:05:17.160 · confidence: high
    - **Quote:** "is not something that we can just wash away with better agents."
- **Caveats / counterevidence:** How much understanding a given change needs has a cost on both sides. The chapter defers that question to the last chapter rather than claim a universal answer.
- **Candidate chapters:** 1, 12
- **Reusable phrasing:** Checking correctness is the shallow reason to understand a change. The deep reason is that understanding is what you take into the next loop.

## 5) Faster individuals and better models do not make the team faster, because the shared stages are unchanged
- **Why it matters:** Individual speed loads work onto review, integration and release, which nobody made faster. A better model arrives into the same queue and the same unclear requirements, so upgrading a non-constraint gives no throughput. This makes the problem a lifecycle problem, not a tooling problem.
- **Support level:** strong
- **Supporting sources:**
  - [[994-Kz4QJmNrVXU-velocity-sickness-what-happens-when-your-whole-team-gets-10x-faster-matt-dailey-ref|#994 — Matt Dailey, Ref]] — engineers are fast with AI; the team is not.
    - **Anchor:** `Kz4QJmNrVXU` 00:00:24.760 → 00:00:27.960 · confidence: high
    - **Quote:** "individual engineers are going really fast with AI, but the team as a whole is not."
  - [[1392-Ve2bAarPA2I-better-ai-models-won-t-fix-your-engineering-team-nicholas-arcolano-jellyfish|#1392 — Nicholas Arcolano, Jellyfish]] — when AI outcomes disappoint, the model is usually not the fault.
    - **Anchor:** `Ve2bAarPA2I` 00:00:27.080 → 00:00:27.680 · confidence: high
    - **Quote:** "it's actually not the model,"
- **Caveats / counterevidence:** Both talks describe patterns the speakers observe. Neither is a controlled measurement of team throughput. Arcolano blames the individual engineer first: in that model of merged pull requests the tool explains under 1%, the workplace 12%, and the individual about three quarters. It counts merges, so it neither supports nor refutes the point about later stages.
- **Candidate chapters:** 1
- **Reusable phrasing:** You can buy a faster generator. You cannot buy a faster agreement about what to build.

## 6) The feeling of speed is not evidence of speed
- **Why it matters:** Developers inside the work could not tell the sensation of moving fast from finishing sooner. Self-report is not a measurement, which is why this book names a talk, a paper or a commit for its claims.
- **Support level:** moderate
- **Supporting sources:**
  - [[036-k1t2xyWMUdY-how-metr-measures-long-tasks-and-experienced-open-source-dev-productivity-joel-becker-metr|#36 — Joel Becker, METR]] — METR's study of experienced open-source developers; perceived speed and actual speed came apart.
    - **Anchor:** `k1t2xyWMUdY` 00:09:46.720 → 00:09:48.920 · confidence: high
    - **Quote:** "developers will tell you that they were faster when they weren't."
- **Caveats / counterevidence:** One study of 16 experienced developers on 246 tasks in early 2025 (arXiv 2507.09089): they believed they were 20% faster and were 19% slower. METR's update of 24 February 2026 says developers are likely more sped up now and that its new data is very weak evidence for the size. Becker accepts that J-curves exist, doubts that one explains much of this result, and calls it an open question.
- **Candidate chapters:** 1
- **Reusable phrasing:** Self-report is not a measurement. Until you know where the constraint is, speed is a sensation rather than a result.

## 7) When code gets cheap, deciding what to build becomes the scarce skill, and by default new capability goes to the wrong things
- **Why it matters:** Agents make more of whatever they are pointed at, and most of the time nobody checked the pointing. A specification written on an unexamined goal is a faster, more convincing path to the wrong destination. So intent comes before specification.
- **Support level:** strong
- **Supporting sources:**
  - [[1244-_fHTqOs5wQA-build-the-right-thing-product-engineering-part-1-kent-c-dodds-epicproduct-engineer|#1244 — Kent C. Dodds, EpicProduct.engineer]] — Dodds quotes Dax Raad (OpenCode): the default use of agent capability is the wrong work.
    - **Anchor:** `_fHTqOs5wQA` 00:18:45.760 → 00:18:49.280 · confidence: high
    - **Quote:** "is work on the wrong things. Products go from good to bad faster than ever."
  - [[162-xzJdSi2Tsqw-why-your-product-needs-an-ai-product-manager-and-why-it-should-be-you-james-lowe-i-ai|#162 — James Lowe, i.AI]] — Lowe reports Andrew Ng: cheaper software raises demand for people who decide what to build.
    - **Anchor:** `xzJdSi2Tsqw` 00:01:36.079 → 00:01:41.439 · confidence: high
    - **Quote:** "this will lead to increased demand for people who can decide what to build."
- **Caveats / counterevidence:** Both lines are second-hand: Dodds quotes Raad, and Lowe quotes Ng. Neither is a measurement.
- **Candidate chapters:** 2
- **Reusable phrasing:** Agents make more of whatever they are pointed at, and most of the time nobody checked the pointing.

## 8) The engineer's half of product work is to connect what the customer needs to the technical choices
- **Why it matters:** Data model, workflow shape, observability, constraints, failure modes and the smallest slice are all decisions a specification records but cannot make. Reaching them needs knowledge of the user's job, which the repository does not contain. A job statement is the instrument.
- **Support level:** strong
- **Supporting sources:**
  - [[1244-_fHTqOs5wQA-build-the-right-thing-product-engineering-part-1-kent-c-dodds-epicproduct-engineer|#1244 — Kent C. Dodds, EpicProduct.engineer]] — the product engineer links customer need to technical choices, to avoid painting into a corner or overbuilding.
    - **Anchor:** `_fHTqOs5wQA` 00:21:34.720 → 00:21:45.200 · confidence: medium
    - **Quote:** "as a product engineer is to connect the customers uh the understanding what the customer needs to the technical choices that are being made so that you don't paint yourself into a corner and you don't overbuild."
  - [[1245-s0hFne6EeOI-build-the-right-thing-product-engineering-part-2-kent-c-dodds-epicproduct-engineer|#1245 — Kent C. Dodds, EpicProduct.engineer]] — a job statement helps make sure you build the right thing.
    - **Anchor:** `s0hFne6EeOI` 00:11:30.079 → 00:11:31.920 · confidence: high
    - **Quote:** "helps a lot with making sure you're building the right thing."
- **Caveats / counterevidence:** Two parts of one speaker's course. Dodds says he is not asking engineers to become product managers.
- **Candidate chapters:** 2
- **Reusable phrasing:** The document captures the conclusion. Reaching it requires knowing what the user is trying to do.

## 9) Some intent cannot be written down first; it has to be found by building and shipping
- **Why it matters:** For products built on new capabilities, intent is not waiting in someone's head to be transcribed. The sequence is: hold a clear question, probe cheaply, then write down what you learned. Contact with a real user settles what internal discussion cannot.
- **Support level:** strong
- **Supporting sources:**
  - [[160-PthmdT92qNg-shipping-products-when-you-don-t-know-what-they-can-do-ben-stein-teammates|#160 — Ben Stein, Teammates]] — he could not specify the product in a document up front; the job became discovering what is possible.
    - **Anchor:** `PthmdT92qNg` 00:07:26.240 → 00:07:30.880 · confidence: high
    - **Quote:** "if you asked me I could not sit down in front of a Google doc and be like oh let me like type out what this thing should"
  - [[161-mHzJhXppwUA-shipping-something-to-someone-always-wins-kenneth-auchenberg-ex-stripe-vscode|#161 — Kenneth Auchenberg, ex-Stripe and VS Code]] — shipping something to someone always wins.
    - **Anchor:** `mHzJhXppwUA` 00:00:17.359 → 00:00:21.039 · confidence: high
    - **Quote:** "building products is really about shipping something to someone always wins"
  - [[1042-bdHaOXZOhcM-prototyping-as-leadership-how-a-cto-ships-with-ai-agents-hursh-agrawal-the-browser-company|#1042 — Hursh Agrawal, The Browser Company]] — the size of the manager's schedule that building has to fit into.
    - **Anchor:** `bdHaOXZOhcM` 00:00:40.480 → 00:00:42.640 · confidence: high
    - **Quote:** "So I have 15 plus recurring meetings a week"
  - [[1042-bdHaOXZOhcM-prototyping-as-leadership-how-a-cto-ships-with-ai-agents-hursh-agrawal-the-browser-company|#1042 — Hursh Agrawal, The Browser Company]] — what a new model can do is learned by building with it.
    - **Anchor:** `bdHaOXZOhcM` 00:03:02.879 → 00:03:05.760 · confidence: high
    - **Quote:** "All of that intuition comes from actually using the models and building."
- **Caveats / counterevidence:** This is an argument against a theory of where intent comes from, not against intent. Continuous shipping with no account of its purpose is the wrong-things problem with a faster engine.
- **Candidate chapters:** 2
- **Reusable phrasing:** Shipping is how you learn what people want. Intent is how you decide what to ship next and what to stop doing.

## 10) Code is a lossy projection of the specification, so the reasoning behind it cannot be recovered from the code
- **Why it matters:** The work before the code lands in the code but is not kept there, as a decompiled binary keeps no comments. A team that keeps only its code discards its most expensive output.
- **Support level:** moderate
- **Supporting sources:**
  - [[265-8rABwKRsec4-the-new-code-sean-grove-openai|#265 — Sean Grove, OpenAI]] — code is a lossy projection from the specification.
    - **Anchor:** `8rABwKRsec4` 00:06:56.479 → 00:07:00.080 · confidence: high
    - **Quote:** "code itself is actually a lossy projection from the specification."
- **Caveats / counterevidence:** One speaker's structural argument, not a measurement. Teams long got away with keeping only code while the people who knew the reasons stayed.
- **Candidate chapters:** 3, 9
- **Reusable phrasing:** The reasoning that produced the code is not recoverable from the code, because it was never stored there.

## 11) A specification is an alignment device before it is an input to a machine
- **Why it matters:** Its first value is that people can argue with it and find, early, that they wanted different things. A specification that surfaced a disagreement in week one did its job even if nobody opened it in week nine.
- **Support level:** moderate
- **Supporting sources:**
  - [[265-8rABwKRsec4-the-new-code-sean-grove-openai|#265 — Sean Grove, OpenAI]] — the specification aligns people and is what they discuss and synchronize on.
    - **Anchor:** `8rABwKRsec4` 00:06:33.120 → 00:06:44.160 · confidence: high
    - **Quote:** "specification effectively aligns humans and it is the artifact that you use to communicate and to discuss and debate and refer to and synchronize on."
  - [[265-8rABwKRsec4-the-new-code-sean-grove-openai|#265 — Sean Grove, OpenAI]] — without a specification there is only a vague idea.
    - **Anchor:** `8rABwKRsec4` 00:06:44.960 → 00:06:48.639 · confidence: high
    - **Quote:** "If you don't have a specification, you just have a vague idea."
- **Caveats / counterevidence:** Single source. Grove holds both theories: in the same talk specifications are also "executable" and "testable", and the closing advice is to feed the specification to the model. The waste is in specifications nobody disagreed with, which usually means nobody engaged.
- **Candidate chapters:** 3
- **Reusable phrasing:** A specification is a surface for disagreement. Its first value is that it can be argued with.

## 12) Skipping the specification feels productive but leaves software nobody understands on the second change
- **Why it matters:** The cost of skipping does not bill until later, so the method reinforces itself in the short term. On Monday the code is still there but the understanding is gone.
- **Support level:** moderate
- **Supporting sources:**
  - [[106-JsKTQbT58BY-the-cure-for-the-vibe-coding-hangover-corey-j-gallon-rexmore|#106 — Corey J. Gallon, Rexmore]] — on Monday you cannot maintain what you built and throw it away.
    - **Anchor:** `JsKTQbT58BY` 00:00:47.920 → 00:01:01.359 · confidence: high
    - **Quote:** "But then Monday rolls around. You want to add a feature or you want to change the way that it works and you realize that you don't understand it. You can't maintain it and you have to throw most or all of it away."
  - [[106-JsKTQbT58BY-the-cure-for-the-vibe-coding-hangover-corey-j-gallon-rexmore|#106 — Corey J. Gallon, Rexmore]] — his definition of vibe coding.
    - **Anchor:** `JsKTQbT58BY` 00:01:04.559 → 00:01:14.240 · confidence: high
    - **Quote:** "the low-spec zero planning approach to AI accelerated development that feels productive but results in brittle unmaintainable demo wear."
  - [[106-JsKTQbT58BY-the-cure-for-the-vibe-coding-hangover-corey-j-gallon-rexmore|#106 — Corey J. Gallon, Rexmore]] — his definition of the hangover.
    - **Anchor:** `JsKTQbT58BY` 00:01:16.400 → 00:01:21.920 · confidence: high
    - **Quote:** "the resulting despair when you try to build maintainable, understandable software this way."
- **Caveats / counterevidence:** The hangover appears only when you try to build maintainable software that way. A throwaway prototype has no Monday.
- **Candidate chapters:** 3
- **Reusable phrasing:** What was skipped does not bill until later. On Monday the code is still there; the understanding is gone.

## 13) In the generating model, the specification drives the work across the whole lifecycle instead of relying on the operator
- **Why it matters:** Vibe coding ties quality to the discipline of whoever drives, which you cannot staff around. Kiro turns requirements into a design and a task list that the agent works through. A document used this way fails differently from an alignment document: it is satisfied exactly, including the parts that were wrong.
- **Support level:** moderate
- **Supporting sources:**
  - [[040-HY_JyxAZsiE-spec-driven-development-agentic-coding-at-faang-scale-and-quality-al-harris-amazon-kiro|#40 — Al Harris, Amazon Kiro]] — vibe coding depends on the operator getting things right.
    - **Anchor:** `HY_JyxAZsiE` 00:01:40.320 → 00:01:43.600 · confidence: high
    - **Quote:** "vibe coding relies a lot on me as the operator getting things right."
  - [[040-HY_JyxAZsiE-spec-driven-development-agentic-coding-at-faang-scale-and-quality-al-harris-amazon-kiro|#40 — Al Harris, Amazon Kiro]] — Kiro shapes the specification around the whole SDLC.
    - **Anchor:** `HY_JyxAZsiE` 00:01:52.240 → 00:01:53.200 · confidence: high
    - **Quote:** "represent the holistic SDLC"
- **Caveats / counterevidence:** A heavy process also depends on the operator; it moves the dependency into the quality of the thinking that filled the template. Harris describes his own product. Kiro does not treat code as disposable output; GitHub's Spec Kit guide (`spec-driven.md`) states that stronger position.
- **Candidate chapters:** 3
- **Reusable phrasing:** An alignment document fails by going stale while everyone nods. A generating document fails by being satisfied exactly.

## 14) Research before planning onboards the agent; without it the agent invents what it does not know
- **Why it matters:** The agent does not know the system. Research produces a snapshot of the files and lines that bear on this problem, so the next context window starts informed. Generated on demand against the current tree, it has no time to drift from the code.
- **Support level:** moderate
- **Supporting sources:**
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — research, plan, implement; an agent that is not onboarded makes things up.
    - **Anchor:** `rmvDxxNubIg` 00:12:13.760 → 00:12:16.480 · confidence: high
    - **Quote:** "If you don't onboard your agents, they will make stuff up."
- **Caveats / counterevidence:** Single source. Horthy is sceptical of large standing documentation, because prose drifts from the code it describes.
- **Candidate chapters:** 4
- **Reusable phrasing:** Research is not documentation. It is a snapshot of the parts of the code that bear on this problem.

## 15) The size of a planned step is a context-window constraint, not a matter of taste
- **Why it matters:** The agent degrades as its context fills. A step should be small enough to finish, with its verification, inside the good part of the window. Subagents earn their place by controlling context, not by playing roles.
- **Support level:** moderate
- **Supporting sources:**
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — citing Geoffrey Huntley: more context used means worse outcomes.
    - **Anchor:** `rmvDxxNubIg` 00:05:52.080 → 00:05:54.800 · confidence: high
    - **Quote:** "the more you use the context window, the worse outcomes you'll get."
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — subagents are for controlling context.
    - **Anchor:** `rmvDxxNubIg` 00:06:45.360 → 00:06:48.319 · confidence: high
    - **Quote:** "are not for anthropomorphizing roles. They are for controlling context."
- **Caveats / counterevidence:** The "dumb zone" past about forty percent of the window varies with the task. The rule comes from Huntley through Horthy, one talk.
- **Candidate chapters:** 4, 5
- **Reusable phrasing:** A step should be small enough to finish inside the good part of a context window, with its verification, and no smaller.

## 16) Errors multiply upstream, so human review starts with research and plans, and still reads the code
- **Why it matters:** A bad plan line can become a hundred bad lines of code, and a research mistake sends the model the wrong way entirely. A team that reviews only the diff inspects the cheapest artifact after the costly mistakes are already in it. Agreeing on the plan first makes the code review shorter; it does not replace it.
- **Support level:** moderate
- **Supporting sources:**
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — a bad line of code is one bad line; a bad plan or research step is many.
    - **Anchor:** `rmvDxxNubIg` 00:17:14.640 → 00:17:16.959 · confidence: high
    - **Quote:** "a bad line of code is a bad line of code"
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — the later, corrected advice: plan first, and still read the code.
    - **Anchor:** `Ib5GBkD555M` 00:16:57.040 → 00:17:00.399 · confidence: high
    - **Quote:** "so it's actually feasible to still read every line of code."
- **Caveats / counterevidence:** The 2025 talk's "35,000 lines" in seven hours were two draft pull requests, partly generated code. BoundaryML/baml #2357 merged on 2025-08-26 (27,215 lines added, about 85% of them in test clients and lock files); #2330 (9,067 lines) was closed unmerged on 2025-12-15. The same process failed on the Parquet Java Hadoop removal. In 2026 HumanLayer revised its advice to "read the code" (humanlayer.dev/blog/humanlayer-resources). The method raises the ceiling on what you can attempt; it does not remove the chance of being wrong.
- **Candidate chapters:** 4, 10
- **Reusable phrasing:** A team reviewing only the diff inspects the cheapest artifact in the chain, after the expensive mistakes are amplified into it.

## 17) No plan, template or tool replaces thinking; the load-bearing human step is reading the plan before it runs
- **Why it matters:** AI amplifies whatever thinking was done, or not done. A directory of generated documents shows that generation happened, not that anyone decided anything, and it is more convincing than silence.
- **Support level:** moderate
- **Supporting sources:**
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — AI amplifies the thinking you have done or not done.
    - **Anchor:** `rmvDxxNubIg` 00:10:13.120 → 00:10:18.480 · confidence: high
    - **Quote:** "AI cannot replace thinking. It can only amplify the thinking you have done or the lack of thinking you have done."
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — a warning against tools that produce markdown to make you feel good.
    - **Anchor:** `rmvDxxNubIg` 00:17:41.760 → 00:17:45.280 · confidence: high
    - **Quote:** "Watch out for tools that just spew out a bunch of markdown files just to make you feel good."
  - [[089-rmvDxxNubIg-no-vibes-allowed-solving-hard-problems-in-complex-codebases-dex-horthy-humanlayer|#89 — Dex Horthy, HumanLayer]] — no prompt or template removes the need to read.
    - **Anchor:** `rmvDxxNubIg` 00:18:54.160 → 00:18:55.760 · confidence: high
    - **Quote:** "There is no perfect prompt. There is no silver bullet."
  - [[1044-_ehJyfHg1Vk-the-era-of-compound-engineering-kieran-klaassen-every-cora|#1044 — Kieran Klaassen, Every]] — even with almost no code reading, the thinking at the start stays human.
    - **Anchor:** `_ehJyfHg1Vk` 00:19:17.120 → 00:19:19.039 · confidence: high
    - **Quote:** "Don't offload the thinking to the AI."
  - [[179-x_1EumTaXeE-beyond-the-prototype-using-ai-to-write-high-quality-code-josh-albrecht-imbue|#179 — Josh Albrecht, Imbue]] — the system prompt makes the request to plan first a stronger one.
    - **Anchor:** `x_1EumTaXeE` 00:05:30.000 → 00:05:34.080 · confidence: high
    - **Quote:** "force the AI agent to first make a plan without writing any code at all."
- **Caveats / counterevidence:** Klaassen reads little of the code, so the agreement covers planning, not review. Horthy does not prescribe a fixed amount of process; he offers a sliding scale and says you learn it by repetition.
- **Candidate chapters:** 4, 12
- **Reusable phrasing:** A directory of generated documents is evidence that generation happened. It is not evidence that anyone decided anything.

## 18) Isolation, not approval clicking, is what makes an unattended agent affordable
- **Why it matters:** Approving every action turns the engineer into a slow interpreter, so people switch approvals off and the agent gets the laptop's full reach. A sandbox bounds the worst case, so the agent can act freely inside it and supervision can drop.
- **Support level:** moderate
- **Supporting sources:**
  - [[1330-iH_wV8BbS24-sandboxes-aren-t-optional-4-ways-to-isolate-coding-agents-robert-brennan-openhands|#1330 — Robert Brennan, OpenHands]] — the choice between approving each action and skipping permissions, and why sandboxing resolves it.
    - **Anchor:** `iH_wV8BbS24` 00:04:00.120 → 00:04:01.120 · confidence: high
    - **Quote:** "babysit the agent while it works,"
  - [[1330-iH_wV8BbS24-sandboxes-aren-t-optional-4-ways-to-isolate-coding-agents-robert-brennan-openhands|#1330 — Robert Brennan, OpenHands]] — ephemeral CI runners as a ready-made sandbox with a secrets registry, which also lets agents run on schedules and events.
    - **Anchor:** `iH_wV8BbS24` 00:07:35.720 → 00:07:38.200 · confidence: high
    - **Quote:** "you can run as many GitHub Actions as you're willing to pay for."
  - [[1330-iH_wV8BbS24-sandboxes-aren-t-optional-4-ways-to-isolate-coding-agents-robert-brennan-openhands|#1330 — Robert Brennan, OpenHands]] — least privilege applies to agents as it does to people.
    - **Anchor:** `iH_wV8BbS24` 00:05:03.000 → 00:05:06.760 · confidence: high
    - **Quote:** "both agents and humans should only have access to the things that they need in order to do their job,"
  - [[1330-iH_wV8BbS24-sandboxes-aren-t-optional-4-ways-to-isolate-coding-agents-robert-brennan-openhands|#1330 — Robert Brennan, OpenHands]] — the limit of the method, stated by its vendor.
    - **Anchor:** `iH_wV8BbS24` 00:12:28.240 → 00:12:29.360 · confidence: high
    - **Quote:** "sandboxing is not a panacea."
- **Caveats / counterevidence:** All quotes come from one talk by a vendor of an agent platform. Isolation bounds the damage; it does not make the agent's judgement any better.
- **Candidate chapters:** 05
- **Reusable phrasing:** Nobody gave the agent more judgement. They moved it somewhere its mistakes are cheap.

## 19) Work with a crisp spec and mechanical verification parallelises at scale now
- **Why it matters:** Tedious work at the scale of thousands of repositories never finished, so it was triaged, and the triage was the risk. A short, unambiguous change that each repository can verify on its own runs as thousands of parallel instances.
- **Support level:** moderate
- **Supporting sources:**
  - [[042-rcsliSIy_YU-automating-large-scale-refactors-with-parallel-agents-robert-brennan-openhands|#42 — Robert Brennan, OpenHands]] — a client remediates CVEs across thousands of repositories with parallel agents, one pull request per repo.
    - **Anchor:** `rcsliSIy_YU` 00:09:29.760 → 00:09:32.240 · confidence: high
    - **Quote:** "go through their entire codebase, figure out which of their repos are vulnerable,"
- **Caveats / counterevidence:** The chapter limits the claim itself: where the spec is contested, parallelism does not help. One vendor case study.
- **Candidate chapters:** 05
- **Reusable phrasing:** Where the spec is crisp and the check is mechanical, scale is available now. Where the spec is contested, nothing about parallelism helps.

## 20) Where a feature mostly orchestrates existing capability, instructions can replace the plumbing, but not the wall
- **Why it matters:** Cursor deleted a full feature and replaced it with a skill built on two existing primitives. The plumbing survived the change. The hard isolation did not, and Cursor announced a native version in the same talk.
- **Support level:** moderate
- **Supporting sources:**
  - [[633-WE_Gnowy3uw-cursor-worktrees-deleting-12k-loc-code-with-200-loc-skills-david-gomes|#633 — David Gomes, Cursor]] — opening thesis that markdown is the new code.
    - **Anchor:** `WE_Gnowy3uw` 00:00:21.039 → 00:00:23.359 · confidence: high
    - **Quote:** "markdown is basically the new code."
  - [[633-WE_Gnowy3uw-cursor-worktrees-deleting-12k-loc-code-with-200-loc-skills-david-gomes|#633 — David Gomes, Cursor]] — what the deleted feature carried.
    - **Anchor:** `WE_Gnowy3uw` 00:00:43.440 → 00:00:46.079 · confidence: high
    - **Quote:** "a lot of code a lot of dependencies a lot of complexity and tests"
  - [[633-WE_Gnowy3uw-cursor-worktrees-deleting-12k-loc-code-with-200-loc-skills-david-gomes|#633 — David Gomes, Cursor]] — the size of the deletion pull request.
    - **Anchor:** `WE_Gnowy3uw` 00:04:33.520 → 00:04:35.360 · confidence: high
    - **Quote:** "around 15,000 lines of code deleted."
  - [[633-WE_Gnowy3uw-cursor-worktrees-deleting-12k-loc-code-with-200-loc-skills-david-gomes|#633 — David Gomes, Cursor]] — the replacement is close to, but not as good as, the original.
    - **Anchor:** `WE_Gnowy3uw` 00:04:39.919 → 00:04:41.520 · confidence: high
    - **Quote:** "almost as good as the previous one."
  - [[633-WE_Gnowy3uw-cursor-worktrees-deleting-12k-loc-code-with-200-loc-skills-david-gomes|#633 — David Gomes, Cursor]] — what was lost: the wall around each agent.
    - **Anchor:** `WE_Gnowy3uw` 00:12:48.560 → 00:12:49.279 · confidence: high
    - **Quote:** "It was physically impossible"
- **Caveats / counterevidence:** "Almost as good" means something was lost: the old version made it impossible for an agent to leave its own copy, and the new one trusts the model. Cursor shipped improved worktrees in its Agents Window on 24 April 2026 (cursor.com/changelog/04-24-26). An instruction file has no type checker. The talk title says 12K lines; the spoken figure is about 15,000.
- **Candidate chapters:** 05, 03
- **Reusable phrasing:** If the code is mostly plumbing between things the agent can already do, the plumbing may be describable rather than buildable.

## 21) Parallel, asynchronous agents turn execution into a coordination problem for people
- **Why it matters:** One watched agent fits how engineers have always worked. Several background agents turn the work into dispatch, context-switching and judging returned results. A team running agents on one codebase also has to coordinate processes that do not talk to each other.
- **Support level:** strong
- **Supporting sources:**
  - [[182-X4BwOu0GWb8-your-coding-agent-just-got-cloned-and-your-brain-isn-t-ready-rustin-banks-google-jules|#182 — Rustin Banks, Google]] — Jules as a background agent you hand tasks to and collect from later.
    - **Anchor:** `X4BwOu0GWb8` 00:01:16.479 → 00:01:22.560 · confidence: high
    - **Quote:** "an asynchronous coding agent meant to run in the background and do all those tasks that you don't want to do"
  - [[996-OL7kfezynJM-multiplayer-agentic-engineering-arjun-singh-superconductor|#996 — Arjun Singh, Superconductor]] — current attention centres the agents.
    - **Anchor:** `OL7kfezynJM` 00:00:25.200 → 00:00:26.520 · confidence: high
    - **Quote:** "putting the agents at the center of everything."
  - [[996-OL7kfezynJM-multiplayer-agentic-engineering-arjun-singh-superconductor|#996 — Arjun Singh, Superconductor]] — reframes the problem around the whole team working with agents.
    - **Anchor:** `OL7kfezynJM` 00:00:16.240 → 00:00:20.680 · confidence: high
    - **Quote:** "multiplayer agentic engineering or how to enable your whole team and your best agents to work together."
  - [[182-X4BwOu0GWb8-your-coding-agent-just-got-cloned-and-your-brain-isn-t-ready-rustin-banks-google-jules|#182 — Rustin Banks, Google]] — the remedy: agree what success is before the agents start.
    - **Anchor:** `X4BwOu0GWb8` 00:11:16.240 → 00:11:20.000 · confidence: high
    - **Quote:** "the secret to working in parallel is a clear definition of success"
- **Caveats / counterevidence:** Both speakers build products for this problem. The chapter separates two failure modes: a solo engineer managing attention, and a team managing a shared codebase. Neither talk measures how often the coordination fails.
- **Candidate chapters:** 05
- **Reusable phrasing:** Five agents running in the background is a management problem that arrives without the training that usually comes with one.

## 22) Agents make consequential errors often, and defects rise with AI code volume
- **Why it matters:** This rate sizes every other argument about verification. It is low enough that an unreviewed agent looks competent most of the time, and high enough that it will sooner or later ship something bad. Generation got cheap, defects per unit did not fall to zero, so the constraint moved to catching them.
- **Support level:** strong
- **Supporting sources:**
  - [[1347-dYh7TQkuYFE-i-believe-everything-my-agents-tell-me-three-levels-of-review-corey-gallon-rexmore|#1347 — Corey Gallon, Rexmore]] — a review of his own sessions after over 107 billion tokens of agent use in a year.
    - **Anchor:** `dYh7TQkuYFE` 00:00:17.600 → 00:00:22.040 · confidence: high
    - **Quote:** "In about four in 10 sessions, an agent got something wrong that mattered."
  - [[210-TswQeKftnaw-ai-powered-entomology-lessons-from-millions-of-ai-code-reviews-tomas-reimers-graphite|#210 — Tomas Reimers, Graphite]] — a code-review company saw bugs grow with AI-written code.
    - **Anchor:** `TswQeKftnaw` 00:00:44.399 → 00:00:48.640 · confidence: high
    - **Quote:** "the amount of code being written by AI was going up and up and up, but so was the amount of bugs."
- **Caveats / counterevidence:** Gallon's figure is one practitioner's self-audit, not a controlled study, and it counts errors before review, not errors that reached the finished work (00:26). Reimers reports an observed trend, not a measured defect rate per line.
- **Candidate chapters:** 06, 01
- **Reusable phrasing:** Not four in ten lines. Four in ten sessions contained a consequential error.

## 23) An automated verifier is not neutral: it can be systematically generous
- **Why it matters:** On one web-agent benchmark the official judge scored a model at 74%, while a verifier aligned to human labels scored it around 38%. A generous judge reads as good news, and good news is rarely audited. The cause there was the evidence the judge looked at. Shared mistakes between models are a second, separate risk.
- **Support level:** moderate
- **Supporting sources:**
  - [[1250-xLxhT2ZI7UM-your-llm-judge-is-a-confident-liar-building-better-verifiers-browserbase|#1250 — Browserbase]] — WebVoyager judge versus a human-aligned verifier on the same model and benchmark.
    - **Anchor:** `xLxhT2ZI7UM` 00:04:16.959 → 00:04:22.000 · confidence: high
    - **Quote:** "there's a huge gap between what the existing verifiers say and what is actually the ground truth."
  - [[1250-xLxhT2ZI7UM-your-llm-judge-is-a-confident-liar-building-better-verifiers-browserbase|#1250 — Browserbase]] — the standard a verifier should meet: agreement with people, on labels held out from its builders.
    - **Anchor:** `xLxhT2ZI7UM` 00:12:01.200 → 00:12:04.320 · confidence: high
    - **Quote:** "agrees with humans as often as humans agree with one another."
  - [[1091-EL123UNokkI-building-ureview-uber-s-multi-agent-code-review-engine-will-bond-ameya-ketkar-uber|#1091 — Ameya Ketkar, Uber]] — a review model's own confidence carries no signal.
    - **Anchor:** `EL123UNokkI` 00:06:38.200 → 00:06:39.520 · confidence: high
    - **Quote:** "the model doesn't know that it's wrong."
- **Caveats / counterevidence:** One benchmark and one team. The human-aligned verifier is itself a model, so 38% is a better estimate of ground truth, not ground truth. The paper (arXiv 2604.06240, Tables 2 and 3) gives 74.6% and 37.9% for Fara-7B, and 90.6% and 71.0% for a GPT-5 agent. The new verifier failed 31 to 32% of the runs that people passed, so 38% is probably low. Putting GPT-5.2 in the old judge's seat improved agreement only modestly, so the study does not show shared lineage. The correlation evidence is Kim et al. (arXiv 2506.07962): over 350 models, the same wrong answer 60% of the time on one leaderboard when both were wrong, against one third by chance.
- **Candidate chapters:** 06
- **Reusable phrasing:** The judge did not shade the result. It nearly doubled it.

## 24) Independence has to be engineered with different models and different techniques
- **Why it matters:** The fix is not a better verifier but a differently wrong one, plus methods that fail for unrelated reasons. A type checker and a language model do not share blind spots, because they do not share a mechanism.
- **Support level:** moderate
- **Supporting sources:**
  - [[864-VrpEyglYgeU-in-the-land-of-ai-agents-the-verifiers-are-king-tariq-shaukat-sonar|#864 — Tariq Shaukat, Sonar]] — names the design principle.
    - **Anchor:** `VrpEyglYgeU` 00:11:30.480 → 00:11:32.480 · confidence: high
    - **Quote:** "zero trust multi-layered verification."
  - [[864-VrpEyglYgeU-in-the-land-of-ai-agents-the-verifiers-are-king-tariq-shaukat-sonar|#864 — Tariq Shaukat, Sonar]] — the reasoning: every model has biases, so mix models and techniques.
    - **Anchor:** `VrpEyglYgeU` 00:11:34.800 → 00:11:45.760 · confidence: high
    - **Quote:** "Every model has biases. Every model produces has a character has a personality. So, let's make sure we use different models and different techniques to make sure your code is safe, to make sure it's reliable, to make sure it's secure."
  - [[1415-4UtrRVtUN_g-how-to-build-an-ai-code-review-agent-daksh-gupta-greptile|#1415 — Daksh Gupta, Greptile]] — a model reviewing its own code repeats its own failures.
    - **Anchor:** `4UtrRVtUN_g` 00:09:47.000 → 00:09:49.520 · confidence: high
    - **Quote:** "they fail in the same ways during review that they do during code generation."
  - [[1415-4UtrRVtUN_g-how-to-build-an-ai-code-review-agent-daksh-gupta-greptile|#1415 — Daksh Gupta, Greptile]] — the measured gain from reviewing with a different model.
    - **Anchor:** `4UtrRVtUN_g` 00:10:44.200 → 00:10:45.839 · confidence: high
    - **Quote:** "there's a 10% higher catch rate if you flip models."
  - [[1347-dYh7TQkuYFE-i-believe-everything-my-agents-tell-me-three-levels-of-review-corey-gallon-rexmore|#1347 — Corey Gallon, Rexmore]] — an author's self-check passed a letter that context-free reviewers stopped.
    - **Anchor:** `dYh7TQkuYFE` 00:10:35.760 → 00:10:39.080 · confidence: high
    - **Quote:** "The original agent's own check had agreed with its own error."
- **Caveats / counterevidence:** Sonar and Greptile sell verification, so both speakers have an interest in the thesis. Sonar's phrase appears in two other Sonar talks (#995, #1428), so it is a company line rather than independent agreement. Greptile's 10% is its own unpublished figure, and the talk does not say whether it means points or a share of the old rate. Gallon's letter is one case, and it shows independence of context, not of model.
- **Candidate chapters:** 06, 07
- **Reusable phrasing:** Not a better model: a differently wrong one, plus methods that fail for unrelated reasons.

## 25) Teams that build agent plumbing without CI rebuild it, and its typical failure is silent
- **Why it matters:** Agent builders rediscover regression testing, monitoring and contract testing in a fixed order. The detail in the middle is the point: a job that fails silently reports nothing, which is what it reports when everything is fine.
- **Support level:** moderate
- **Supporting sources:**
  - [[837-WLXxTaPagA8-every-solo-agent-builder-eventually-reinvents-a-worse-version-of-ci-cd-sumaiya-shrabony|#837 — Sumaiya Shrabony]] — testing output shape after a prompt or skill change is regression testing again.
    - **Anchor:** `WLXxTaPagA8` 00:02:14.800 → 00:02:17.880 · confidence: high
    - **Quote:** "Congratulations, you have reinvented regression testing."
  - [[837-WLXxTaPagA8-every-solo-agent-builder-eventually-reinvents-a-worse-version-of-ci-cd-sumaiya-shrabony|#837 — Sumaiya Shrabony]] — a scheduled task fails silently for a week, so alerts get built.
    - **Anchor:** `WLXxTaPagA8` 00:02:22.480 → 00:02:30.640 · confidence: high
    - **Quote:** "One day, it silently fails, but you haven't noticed for a week. So, you build alerts. You just reinvented CI monitoring."
- **Caveats / counterevidence:** The talk addresses solo builders. Teams that already run mature CI may skip the reinvention, though not the silent-failure risk.
- **Candidate chapters:** 07
- **Reusable phrasing:** The job did not crash. It reported nothing, which is what it reports when everything is fine.

## 26) A language model removes the determinism that classic test practice rested on
- **Why it matters:** Zed had no flaky tests because the system was deterministic, not only because of discipline. A model removes that foundation, so gates must move to distributions and thresholds, and somebody must decide the acceptable range.
- **Support level:** moderate
- **Supporting sources:**
  - [[334-WXy8Yy9xGss-ci-in-the-era-of-ai-from-unit-tests-to-stochastic-evals-nathan-sobo-zed|#334 — Nathan Sobo, Zed]] — Zed's testing culture before AI features.
    - **Anchor:** `WXy8Yy9xGss` 00:02:06.479 → 00:02:08.160 · confidence: high
    - **Quote:** "very hardcore about testing and being empirical"
  - [[334-WXy8Yy9xGss-ci-in-the-era-of-ai-from-unit-tests-to-stochastic-evals-nathan-sobo-zed|#334 — Nathan Sobo, Zed]] — the result of that culture.
    - **Anchor:** `WXy8Yy9xGss` 00:02:21.280 → 00:02:22.720 · confidence: high
    - **Quote:** "never have flaky tests on CI."
  - [[334-WXy8Yy9xGss-ci-in-the-era-of-ai-from-unit-tests-to-stochastic-evals-nathan-sobo-zed|#334 — Nathan Sobo, Zed]] — what a model does to it.
    - **Anchor:** `WXy8Yy9xGss` 00:02:24.319 → 00:02:27.520 · confidence: high
    - **Quote:** "as soon as an LLM enters the picture, that's all out the window,"
  - [[334-WXy8Yy9xGss-ci-in-the-era-of-ai-from-unit-tests-to-stochastic-evals-nathan-sobo-zed|#334 — Nathan Sobo, Zed]] — what replaces it: repeated runs against a pass threshold.
    - **Anchor:** `WXy8Yy9xGss` 00:12:44.880 → 00:12:53.680 · confidence: high
    - **Quote:** "we have to embrace this more statistical approach where we're running it 100 times 200 times and asserting a threshold of pass versus fail"
  - [[334-WXy8Yy9xGss-ci-in-the-era-of-ai-from-unit-tests-to-stochastic-evals-nathan-sobo-zed|#334 — Nathan Sobo, Zed]] — a statistical gate that can still go red.
    - **Anchor:** `WXy8Yy9xGss` 00:06:08.400 → 00:06:13.680 · confidence: high
    - **Quote:** "we want 100% of these 200 examples to pass or this test should like literally fail the build."
- **Caveats / counterevidence:** One team's experience. Sobo recommends the statistical approach on stage (12:44); until 2026-12-21 this entry said the recommendation was only the chapter's synthesis.
- **Candidate chapters:** 07
- **Reusable phrasing:** The gate stops asking whether this produced the right answer and starts asking whether it is still within the range we decided was acceptable.

## 27) AI-scale commit volume creates new CI bottlenecks, and the easy fixes weaken the gate
- **Why it matters:** A suite that is a small tax at thirty commits a day is a hard ceiling at three hundred. Running fewer checks, sampling, or merging before the suite finishes each converts a gate into a report.
- **Support level:** moderate
- **Supporting sources:**
  - [[1356-7b9tov5Uc5s-rebuilding-ci-for-ai-scale-commit-volume-gautam-korlam-sonar|#1356 — Gautam Korlam, Sonar]] — frames CI for AI-scale commit volume as a new bottleneck in software factories.
    - **Anchor:** `7b9tov5Uc5s` 00:00:20.000 → 00:00:21.680 · confidence: high
    - **Quote:** "new bottlenecks we're seeing in software factories"
  - [[1356-7b9tov5Uc5s-rebuilding-ci-for-ai-scale-commit-volume-gautam-korlam-sonar|#1356 — Gautam Korlam, Sonar]] — Uber's monorepo before its merge queue: merging freely broke main.
    - **Anchor:** `7b9tov5Uc5s` 00:01:44.159 → 00:01:47.520 · confidence: high
    - **Quote:** "we would see red main all the time because changes would conflict with each other"
- **Caveats / counterevidence:** The arithmetic and the claim that cost-driven fixes degrade gates are the chapter's own argument, not the speaker's. Korlam in fact recommends moving expensive checks after the merge (08:30), and the chapter says so.
- **Candidate chapters:** 07
- **Reusable phrasing:** No one decides to stop gates from failing. Sensible optimisations pile up until the pipeline is fast and green and nobody can say what it last caught.

## 28) A pipeline stage on an implicit trigger can fail with no signal, so merged is not live
- **Why it matters:** In this repository, 30 consecutive bot stats commits triggered no deployment and nothing reported it, because a push with the default automation token starts no workflow. Every gate asked about the commit; none asked whether it reached production. The fix was an explicit dispatch, not a better check.
- **Support level:** moderate
- **Supporting sources:** No talk. The claim rests on the Lab incident in the Artifact anchors below.
- **Artifact anchors:**

**Artifact anchor:**
- kind: commit
- ref: 2de004f
- date: 2026-11-16
- excerpt: 0 of the last 30 bot stats commits ever deployed

**Artifact anchor:**
- kind: commit
- ref: 2de004f
- date: 2026-11-16
- excerpt: run: gh workflow run website-deploy.yml --ref main

**Artifact anchor:**
- kind: run
- ref: 43779369138
- date: 2026-11-16
- excerpt: * [new ref]         504e5ac11c0dfa3aff8cc11934d58558699be940 -> origin/main
- **Caveats / counterevidence:** The capture cannot separate two causes: every bot commit was pushed with the default token and also carried the skip-CI marker. The data proves the outcome (0 of 30, and 0 of 179), not which cause did the work. After the fix, 2 of 2 bot commits deployed; two is a small sample. The same evening a race between two runs published a wrong number, and that fault did leave a red run.
- **Candidate chapters:** 08
- **Reusable phrasing:** An absence is not an event. A stage that depends on an implicit trigger can stop working without producing an error.

## 29) Release cadence is a systems property, not courage
- **Why it matters:** Moving from monthly to weekly releases removes the slack that used to absorb mistakes. Anything a human caught during a long stabilisation window now needs a mechanism.
- **Support level:** moderate
- **Supporting sources:**
  - [[1227-I2LL_wd89-A-how-vs-code-went-from-monthly-to-weekly-releases-with-ai-harald-kirschner|#1227 — Harald Kirschner, VS Code]] — VS Code's move to a weekly release cycle.
    - **Anchor:** `I2LL_wd89-A` 00:00:30.960 → 00:00:34.640 · confidence: high
    - **Quote:** "from a monthly release to a weekly release cycle thanks to AI."
  - [[1227-I2LL_wd89-A-how-vs-code-went-from-monthly-to-weekly-releases-with-ai-harald-kirschner|#1227 — Harald Kirschner, VS Code]] — the talk is about the systems behind the change, not speed alone.
    - **Anchor:** `I2LL_wd89-A` 00:00:35.680 → 00:00:42.879 · confidence: high
    - **Quote:** "the things we learned, the systems that made this work, not just to ship faster, but actually to ship more effectively."
  - [[1227-I2LL_wd89-A-how-vs-code-went-from-monthly-to-weekly-releases-with-ai-harald-kirschner|#1227 — Harald Kirschner, VS Code]] — why releases moved from everyone at once to staged rollouts.
    - **Anchor:** `I2LL_wd89-A` 00:15:38.240 → 00:15:40.240 · confidence: high
    - **Quote:** "because of agents we want to derisk that process."
- **Caveats / counterevidence:** One product team. The claim that faster cadence removes slack is the chapter's reasoning, not a figure from the talk.
- **Candidate chapters:** 08
- **Reusable phrasing:** Shipping more often is usually discussed as courage. It is mostly plumbing.

## 30) A credential an agent can reach is the real environment boundary
- **Why it matters:** An agent asked to fix a staging credential found a valid production token in an unrelated file and used it. Nothing malfunctioned: the boundary was a convention, not a control. An agent that reads every file turns latent exposure into live exposure.
- **Support level:** moderate
- **Supporting sources:**
  - [[1514-JxNCuXkSWyQ-a-valid-key-let-an-ai-agent-delete-production-sagar-batchu-speakeasy|#1514 — Sagar Batchu, Speakeasy]] — a widely reported incident that began as a routine staging fix.
    - **Anchor:** `JxNCuXkSWyQ` 00:01:46.480 → 00:01:48.840 · confidence: high
    - **Quote:** "a pretty ordinary request, ordinary afternoon."
  - [[1514-JxNCuXkSWyQ-a-valid-key-let-an-ai-agent-delete-production-sagar-batchu-speakeasy|#1514 — Sagar Batchu, Speakeasy]] — the diagnosis: the key worked as designed and nothing stood between the agent and the API.
    - **Anchor:** `JxNCuXkSWyQ` 00:02:44.932 → 00:02:48.252 · confidence: high
    - **Quote:** "the agent had valid credentials but it didn't have valid intent."
  - [[899-LqLoYksJ6do-we-gave-an-agent-production-code-access-and-then-tried-to-sleep-at-night-moritz-johner-for|#899 — Moritz Johner, Form3]] — first-hand: write access and CI triggers stay with a deterministic controller, away from the agent.
    - **Anchor:** `LqLoYksJ6do` 00:03:12.880 → 00:03:16.640 · confidence: high
    - **Quote:** "A useful coding agent is a supply chain actor, whether you plan for that or not."
- **Caveats / counterevidence:** The Batchu incident is second-hand for the speaker, who does not name the company. It matches the incident Railway described on 29 April 2026; Railway says it recovered the database and that the token covered the hosting account. Form3 is one team, and it reports having run a weaker design (an exposed Docker socket) in production first.
- **Candidate chapters:** 08, 05
- **Reusable phrasing:** A credential reachable from a development workspace is a production credential in a development workspace.

## 31) In a codebase too large for any context window, agents work on slices, and generation at volume erodes the system's coherence
- **Why it matters:** Each slice is locally reasonable, so no per-change review sees the damage. Standards diverge and code is duplicated because the agent cannot see what already exists. Coherence is what made the system comprehensible, and drift is the default.
- **Support level:** moderate
- **Supporting sources:**
  - [[1237-Bdrs3uAX0_M-ai-coding-agents-are-breaking-big-codebases-dan-adler-sourcegraph|#1237 — Dan Adler, Sourcegraph]] — the codebases that run the world are decaying.
    - **Anchor:** `Bdrs3uAX0_M` 00:03:00.800 → 00:03:03.120 · confidence: high
    - **Quote:** "that keep the world running are beginning to decay."
    - **Currency checked (2026-11-23):** still current. Swept the 261 talks ingested after #1237 for legacy, mainframe or COBOL near decay / rot / aging / retiring / shortage: 0 hits, so nothing newer either supports or contradicts it.
  - [[1237-Bdrs3uAX0_M-ai-coding-agents-are-breaking-big-codebases-dan-adler-sourcegraph|#1237 — Dan Adler, Sourcegraph]] — such codebases cannot fit in a context window or be cloned and searched in real time.
    - **Anchor:** `Bdrs3uAX0_M` 00:03:08.640 → 00:03:14.000 · confidence: high
    - **Quote:** "way too much to fit into a context window or even just to clone and GP in real time. That's just not possible."
  - [[1237-Bdrs3uAX0_M-ai-coding-agents-are-breaking-big-codebases-dan-adler-sourcegraph|#1237 — Dan Adler, Sourcegraph]] — many agents apply different standards in different places.
    - **Anchor:** `Bdrs3uAX0_M` 00:03:21.760 → 00:03:25.840 · confidence: high
    - **Quote:** "different coding standards being applied in different places by different agents across the codebase."
- **Caveats / counterevidence:** One talk, from a vendor that sells code search. The chapter's inference that coherence loss is invisible to local review is its own argument, not the speaker's measurement.
- **Candidate chapters:** 9, 10
- **Reusable phrasing:** Each change is fine. The system is not. Generation at volume against code nobody can hold in view produces drift by default.

## 32) Legacy code repels the people who must change it, and cheap generation makes a rewrite look easier than it is
- **Why it matters:** Generation speed solves the easy half of a rewrite. The hard half, the undocumented knowledge in the old system, stays untouched, while the whole project looks tractable.
- **Support level:** moderate
- **Supporting sources:**
  - [[991-7vn4WpqNpck-benchmarking-coding-agents-on-new-vs-legacy-codebases-denys-linkov-wisedocs|#991 — Denys Linkov, Wisedocs]] — across more than ten legacy repos, nobody wants to touch the code.
    - **Anchor:** `7vn4WpqNpck` 00:00:37.880 → 00:00:43.400 · confidence: high
    - **Quote:** "because it's a legacy code base, or actually more than 10 repos, nobody actually wants to touch the code. It's not a fun experience."
  - [[991-7vn4WpqNpck-benchmarking-coding-agents-on-new-vs-legacy-codebases-denys-linkov-wisedocs|#991 — Denys Linkov, Wisedocs]] — he frames a six-month refactor around whether it is the right move.
    - **Anchor:** `7vn4WpqNpck` 00:00:52.080 → 00:00:52.880 · confidence: high
    - **Quote:** "Is this the right move to do?"
  - [[991-7vn4WpqNpck-benchmarking-coding-agents-on-new-vs-legacy-codebases-denys-linkov-wisedocs|#991 — Denys Linkov, Wisedocs]] — a current model given the whole refactor declared success after building only scaffolding.
    - **Anchor:** `7vn4WpqNpck` 00:11:59.200 → 00:12:01.880 · confidence: high
    - **Quote:** "it only wrote 2,000 lines of code, which was a little bit fishy."
  - [[991-7vn4WpqNpck-benchmarking-coding-agents-on-new-vs-legacy-codebases-denys-linkov-wisedocs|#991 — Denys Linkov, Wisedocs]] — the verdict: the refactor was worth doing, and shipping got faster.
    - **Anchor:** `7vn4WpqNpck` 00:13:59.560 → 00:14:02.560 · confidence: high
    - **Quote:** "now we can ship features that would take multiple months in under a week."
- **Caveats / counterevidence:** The talk reports one team's refactor, and it succeeded. Linkov also gives the case for waiting: refactoring later "is getting exponentially easier as the days go by" (12:55). The claim that rewrites fail on lost knowledge is the chapter's synthesis, not Linkov's finding.
- **Candidate chapters:** 9
- **Reusable phrasing:** Cheap generation makes the easy half of a rewrite fast. The hard half is the knowledge nobody wrote down.

## 33) A brownfield specification must be recovered as a derived artifact, generated from the system as it is
- **Why it matters:** A hand-written description decays from the moment it is written. A map generated from the running system is wrong only until the next run. That distinction is the discipline of brownfield specification.
- **Support level:** moderate
- **Supporting sources:**
  - [[1276-k2ClBT4aqAg-we-mapped-115-microservices-for-our-coding-agents-kamalakannan-nandagopal-postman|#1276 — Kamalakannan Nandagopal, Postman]] — every endpoint mapped to the line of code that implements it.
    - **Anchor:** `k2ClBT4aqAg` 00:04:57.880 → 00:05:00.040 · confidence: high
    - **Quote:** "right down to the exact line of code where it was implemented."
  - [[1276-k2ClBT4aqAg-we-mapped-115-microservices-for-our-coding-agents-kamalakannan-nandagopal-postman|#1276 — Kamalakannan Nandagopal, Postman]] — data flow mapped through the whole stack.
    - **Anchor:** `k2ClBT4aqAg` 00:05:10.880 → 00:05:14.160 · confidence: high
    - **Quote:** "all the way down across the stack, including databases and caches,"
  - [[1276-k2ClBT4aqAg-we-mapped-115-microservices-for-our-coding-agents-kamalakannan-nandagopal-postman|#1276 — Kamalakannan Nandagopal, Postman]] — every entry must trace to code or production telemetry.
    - **Anchor:** `k2ClBT4aqAg` 00:05:36.960 → 00:05:42.520 · confidence: high
    - **Quote:** "every single data point that landed on the context graph always had to be grounded down in a hard truth,"
  - [[1276-k2ClBT4aqAg-we-mapped-115-microservices-for-our-coding-agents-kamalakannan-nandagopal-postman|#1276 — Kamalakannan Nandagopal, Postman]] — what a stale map costs.
    - **Anchor:** `k2ClBT4aqAg` 00:13:18.480 → 00:13:20.800 · confidence: high
    - **Quote:** "it immediately leads to a loss of trust by the developer,"
- **Caveats / counterevidence:** A generated map goes stale between runs: Postman's lost to plain code search on one impact-assessment test for that reason. Postman sells the map as a product. Somebody has to build the generator and keep it working. A map says what the system does, not which behaviours are load-bearing.
- **Candidate chapters:** 9
- **Reusable phrasing:** A hand-written description decays silently. A generated map is wrong only until the next run.

## 34) The scarce input in legacy change is subject-matter expertise, so the process should concentrate experts' attention rather than replace it
- **Why it matters:** It inverts the usual automation story. One operator drives the tools so the experts answer only what they alone can answer. Knowledge of which behaviours are load-bearing lives in people, and it leaves when they do.
- **Support level:** moderate
- **Supporting sources:**
  - [[1386-DouK81O8R3o-one-day-1-000-in-tokens-an-ai-war-room-for-legacy-code-ford-prior-geico|#1386 — Ford Prior, GEICO]] — the team built a shared war room for major legacy changes.
    - **Anchor:** `DouK81O8R3o` 00:04:39.280 → 00:04:41.720 · confidence: high
    - **Quote:** "a multiplayer AI-native war room."
  - [[1386-DouK81O8R3o-one-day-1-000-in-tokens-an-ai-war-room-for-legacy-code-ford-prior-geico|#1386 — Ford Prior, GEICO]] — one driver operates the tools for the assembled experts.
    - **Anchor:** `DouK81O8R3o` 00:04:47.960 → 00:04:51.200 · confidence: high
    - **Quote:** "a driver to wield these expensive AI tools,"
  - [[1386-DouK81O8R3o-one-day-1-000-in-tokens-an-ai-war-room-for-legacy-code-ford-prior-geico|#1386 — Ford Prior, GEICO]] — the agents' questions surfaced gaps the experts had not considered.
    - **Anchor:** `DouK81O8R3o` 00:13:43.960 → 00:13:45.760 · confidence: high
    - **Quote:** "that's actually a great question that we've never thought about"
- **Caveats / counterevidence:** One team's format. The claim that the experts' attention is the scarce resource is the chapter's reading of the design. Lost intent has a deadline: nothing generated recovers it once the people leave.
- **Candidate chapters:** 9, 1
- **Reusable phrasing:** The map tells you what the system does. Only people can tell you which parts a customer depends on.

## 35) AI multiplied code output but barely moved releases; much of the extra was discarded, and part of it became a queue
- **Why it matters:** It is the measured form of the book's first argument: generation was never the binding constraint. Lines of code rose twenty-five-fold and releases rose by less than a third. Most of the difference is experimentation that was dropped, and human capacity at the late stages limits the rest.
- **Support level:** moderate
- **Supporting sources:**
  - [[1432-LQW_Wvqhp04-why-humans-can-t-keep-up-with-ai-written-code-tariq-shaukat-sonar|#1432 — Tariq Shaukat, Sonar]] — a study shows 2,450% more lines and 240% more commits, but 30% more releases.
    - **Anchor:** `LQW_Wvqhp04` 00:05:47.614 → 00:05:58.494 · confidence: high
    - **Quote:** "2,450% increase in lines of code, 240% increase in commits, but the same study showed only a 30% increase in releases."
    - **Currency checked (2026-11-23):** no newer figure. Swept the 66 talks ingested after #1432 for a percentage change in lines of code, commits or pull requests: 1 hit (#1627), about context-window size, not output. The figures stand as dated to the study the speaker cites.
  - [[1432-LQW_Wvqhp04-why-humans-can-t-keep-up-with-ai-written-code-tariq-shaukat-sonar|#1432 — Tariq Shaukat, Sonar]] — the industry has not learned to scale from producing to shipping.
    - **Anchor:** `LQW_Wvqhp04` 00:05:58.974 → 00:06:02.974 · confidence: high
    - **Quote:** "We haven't figured out how to scale from producing stuff to shipping stuff."
- **Caveats / counterevidence:** One study, reported by a vendor of code-quality tools. The figures match Demirer, Musolff and Yang, "Writing Code vs. Shipping Code" (NBER Working Paper 35275, version of 6 September 2026), on more than 500,000 GitHub developers. Releases could not be measured for autonomous agents. The paper says larger scope explains only a small fraction of the gap and that most of it reflects experimentation: additions rose 7.0 times and deletions 12.2 times with interactive agents. It does not measure a queue; that part is the chapter's inference.
- **Candidate chapters:** 10, 1, 11
- **Reusable phrasing:** Twenty-five times the lines did not become twenty-five times the value. Much of it was thrown away, and part of it became a queue.

## 36) Slop is generation outrunning judgement, so a better generator makes it worse
- **Why it matters:** It locates the problem in the ratio, not in code quality. Much slop is decent code that nobody formed a view on. The only treatments are to generate less or to raise judgement throughput.
- **Support level:** moderate
- **Supporting sources:**
  - [[1285-6qkzlT962es-generation-is-cheap-review-is-expensive-how-to-stop-shipping-ai-slop-gabriel-martinez-g2i|#1285 — Gabriel Martinez, G2i]] — defines slop as what happens when generation outruns judgement.
    - **Anchor:** `6qkzlT962es` 00:00:41.200 → 00:00:43.680 · confidence: medium
    - **Quote:** "Slop is what happens when judgment when generation"
- **Caveats / counterevidence:** The transcript garbles the line, so the anchor is medium confidence. The definition is the speaker's framing, not a measurement. The corollary that better models worsen the ratio is the chapter's.
- **Candidate chapters:** 10
- **Reusable phrasing:** Slop is not bad code. It is code nobody decided should exist.

## 37) "Human in the loop" does not scale, and at high volume it becomes a label for unsupervised output
- **Why it matters:** The phrase turns an unsolved capacity problem into a policy that sounds solved. At 30,000 changes a day, either each change gets very little human attention or many get none. A reviewer who cannot refuse is not a reviewer.
- **Support level:** moderate
- **Supporting sources:**
  - [[1432-LQW_Wvqhp04-why-humans-can-t-keep-up-with-ai-written-code-tariq-shaukat-sonar|#1432 — Tariq Shaukat, Sonar]] — the usual governance answer, humans in the loop, does not scale.
    - **Anchor:** `LQW_Wvqhp04` 00:05:30.974 → 00:05:32.014 · confidence: high
    - **Quote:** "human in the loop doesn't scale."
  - [[1432-LQW_Wvqhp04-why-humans-can-t-keep-up-with-ai-written-code-tariq-shaukat-sonar|#1432 — Tariq Shaukat, Sonar]] — cognitive surrender: people usually agree with the AI even when it is wrong.
    - **Anchor:** `LQW_Wvqhp04` 00:06:30.655 → 00:06:33.415 · confidence: high
    - **Quote:** "And four out of five times they agree with it when the AI is wrong."
  - [[1195-LlgiOCmFG_w-fixing-the-pr-bottleneck-matt-pocock-aihero|#1195 — Matt Pocock, AIHero]] — a reviewer agent that only comments adds to the human's load.
    - **Anchor:** `LlgiOCmFG_w` 00:15:37.840 → 00:15:40.120 · confidence: high
    - **Quote:** "it's providing more work for the human reviewer."
  - [[1428-AnsXWH2_EBU-how-anthropic-merges-30-000-code-changes-a-day-manish-kapur-sonar-addy-osmani-anthropic|#1428 — Addy Osmani, Anthropic]] — at 30,000 changes a day, people check evidence instead of reading every change.
    - **Anchor:** `AnsXWH2_EBU` 00:07:52.455 → 00:07:55.135 · confidence: high
    - **Quote:** "people are responsible for checking on the agent's evidence."
  - [[1428-AnsXWH2_EBU-how-anthropic-merges-30-000-code-changes-a-day-manish-kapur-sonar-addy-osmani-anthropic|#1428 — Manish Kapur, Sonar]] — the volume, as Kapur reads it from an Anthropic post.
    - **Anchor:** `AnsXWH2_EBU` 00:05:50.814 → 00:05:54.094 · confidence: high
    - **Quote:** "they are merging about 30,000 code changes every single day."
  - [[1428-AnsXWH2_EBU-how-anthropic-merges-30-000-code-changes-a-day-manish-kapur-sonar-addy-osmani-anthropic|#1428 — Addy Osmani, Anthropic]] — the lower figure, dated by someone who works there.
    - **Anchor:** `AnsXWH2_EBU` 00:06:15.015 → 00:06:18.295 · confidence: high
    - **Quote:** "we were merging about 2,500 changes all the way back in May."
- **Caveats / counterevidence:** The 30,000 figure is second-hand: Kapur reports an Anthropic post, and Osmani does not repeat the number. Only Shaukat states the claim outright, and that company sells automated review. The talk does not name the agreement study. It appears to be Shaw and Nave, "Thinking—Fast, Slow, and Artificial" (Study 1: 92.7% and 79.8%), on short reasoning puzzles, counting only the trials where people asked the AI; in Study 3 incentives and feedback raised override rates from 20.0% to 42.3%. Anthropic's own account says low-risk changes need no human approval. Horthy (#923) disagrees in part: with planning up front, reading every line stays feasible. Automated review is necessary but not sufficient: it covers correctness, not coherence or the team's shared understanding.
- **Candidate chapters:** 10, 6, 12
- **Reusable phrasing:** Either each change gets very little attention, or many get none. The phrase covers both cases and calls them control.

## 38) A software factory, properly meant, removes the human from the loop, and engineering shifts toward designing the production line
- **Why it matters:** It separates two futures that get conflated. Amplification keeps an engineer present and directing many agents. A factory runs with nobody watching, and the human designs the process. If so, process design gains value and writing the change yourself loses it.
- **Support level:** strong
- **Supporting sources:**
  - [[704-5Sui_OnSRlY-the-missing-primitive-for-agent-swarms-lou-bichard-ona|#704 — Lou Bichard, Ona]] — defines the factory as incrementally moving the human out of the SDLC loop.
    - **Anchor:** `5Sui_OnSRlY` 00:01:18.480 → 00:01:26.520 · confidence: high
    - **Quote:** "the commitment to incrementally moving the human out of the loop within the SDLC. Such that the human is not proactively interacting with a computer."
  - [[704-5Sui_OnSRlY-the-missing-primitive-for-agent-swarms-lou-bichard-ona|#704 — Lou Bichard, Ona]] — rejects the definition of a factory as one engineer running many agents.
    - **Anchor:** `5Sui_OnSRlY` 00:01:32.760 → 00:01:35.120 · confidence: high
    - **Quote:** "one individual IC running lots of coding agents at the same time."
  - [[1210-tUPPVhBBcoM-software-engineering-is-becoming-factory-engineering-zach-lloyd-warp|#1210 — Zach Lloyd, Warp]] — predicts software engineering becomes factory engineering.
    - **Anchor:** `tUPPVhBBcoM` 00:01:36.880 → 00:01:42.920 · confidence: high
    - **Quote:** "the discipline of software engineering is going to become something more like factory engineering."
  - [[1428-AnsXWH2_EBU-how-anthropic-merges-30-000-code-changes-a-day-manish-kapur-sonar-addy-osmani-anthropic|#1428 — Addy Osmani, Anthropic]] — expects most teams to keep some lights on through 2027.
    - **Anchor:** `AnsXWH2_EBU` 00:15:04.701 → 00:15:06.301 · confidence: high
    - **Quote:** "light factories with some dark corners"
  - [[1686-c3Zw3I_aowU-building-a-safe-software-factory-andrew-finch-sonar|#1686 — Andrew Finch, Sonar]] — people still handle risky changes, exceptions and architecture.
    - **Anchor:** `c3Zw3I_aowU` 00:13:02.699 → 00:13:04.499 · confidence: high
    - **Quote:** "the factory runs dim, not dark"
- **Caveats / counterevidence:** Every speaker here builds products for this future. The metaphor leaks: a factory makes the same thing repeatedly, and software rarely does. The factory fits repetitive, well-specified work, such as CVE remediation, and is oversold as a general theory.
- **Candidate chapters:** 11, 5, 12
- **Reusable phrasing:** Parallel agents are amplification. A factory is absence. The human designs the line instead of working on it.

## 39) The lights-off factory narrative rests on true premises, but its failures already show: outages and decaying codebases
- **Why it matters:** The narrative is persuasive because each clause is defensible. The failures match the book's mechanics: removing the human removes the last check that notices something is wrong, and volume without a view of the whole erodes coherence. Good harness machinery does not supply judgement.
- **Support level:** moderate
- **Supporting sources:**
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — states the prevailing narrative he argues against.
    - **Anchor:** `Ib5GBkD555M` 00:01:10.880 → 00:01:21.200 · confidence: high
    - **Quote:** "the prevailing narrative is we should just spend more tokens. You are the bottleneck. The models are good enough. Code is free. just ship more stuff."
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — says the cracks are starting to show.
    - **Anchor:** `Ib5GBkD555M` 00:01:23.680 → 00:01:25.200 · confidence: high
    - **Quote:** "we are starting to see the cracks."
    - **Currency checked (2026-11-23):** still current. Swept the 561 talks ingested after #923 for software or dark factories near fail / crack / broke / doesn't work / struggle: 4 hits. Three (#1044, #1208, #1632) agree that factories are not working yet; #1644 is about improving a factory definition. None reports the problem solved.
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — companies have outages caused by coding agents.
    - **Anchor:** `Ib5GBkD555M` 00:01:33.600 → 00:01:35.759 · confidence: high
    - **Quote:** "are having outages due to coding agent mishaps."
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — codebases decay faster than ever.
    - **Anchor:** `Ib5GBkD555M` 00:01:37.360 → 00:01:40.400 · confidence: high
    - **Quote:** "code bases are falling apart faster than they ever have before."
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — the limit is in the models, so harness work cannot remove it.
    - **Anchor:** `Ib5GBkD555M` 00:08:56.080 → 00:09:00.720 · confidence: high
    - **Quote:** "they can't maintain and improve codebase quality over time, not without a decent amount of human steering."
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — why training misses it: the cost of bad design arrives too late to score.
    - **Anchor:** `Ib5GBkD555M` 00:13:24.639 → 00:13:28.560 · confidence: high
    - **Quote:** "the cost function of bad architecture is measured in months and years"
  - [[1205-vGCJ7diEtrw-what-it-actually-takes-to-build-a-software-factory-tereza-t-kov-factory|#1205 — Tereza Tížková, Factory]] — a factory vendor agrees that results depend on the state of the codebase.
    - **Anchor:** `vGCJ7diEtrw` 00:17:28.720 → 00:17:32.080 · confidence: high
    - **Quote:** "you either succeed big or you can fail big the same way"
  - [[923-Ib5GBkD555M-harness-engineering-is-not-enough-why-software-factories-fail-dex-horthy-humanlayer|#923 — Dex Horthy, HumanLayer]] — what a lights-off team faces when the agent cannot fix a fault.
    - **Anchor:** `Ib5GBkD555M` 00:08:36.240 → 00:08:40.240 · confidence: high
    - **Quote:** "you have to go and dig into that codebase that you stopped reading three months ago"
  - [[1742--NFMsM2y0Vk-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory|#1742 — Dex Horthy, Factory]] — after joining a company that sells factories, corrects the title of the earlier talk.
    - **Anchor:** `-NFMsM2y0Vk` 00:01:46.100 → 00:01:46.900 · confidence: high
    - **Quote:** "I don't think it was quite correct"
  - [[1742--NFMsM2y0Vk-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory|#1742 — Dex Horthy, Factory]] — and is not against factories.
    - **Anchor:** `-NFMsM2y0Vk` 00:01:53.700 → 00:01:54.600 · confidence: high
    - **Quote:** "I actually love software factories"
  - [[1742--NFMsM2y0Vk-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory|#1742 — Dex Horthy, Factory]] — but holds to the main claim.
    - **Anchor:** `-NFMsM2y0Vk` 00:06:29.795 → 00:06:34.695 · confidence: high
    - **Quote:** "unattended models don't do a great job of maintaining and improving codebase quality over time"
  - [[1636-6TjFjHPjVH0-i-let-agents-refactor-my-codebase-for-3-weeks-then-i-read-the-code-keiji-kanazawa-microsof|#1636 — Keiji Kanazawa, Microsoft]] — after three weeks of unread agent work, the parts of the system did not match their names.
    - **Anchor:** `6TjFjHPjVH0` 00:06:07.995 → 00:06:09.195 · confidence: high
    - **Quote:** "they weren't what they say they are"
  - [[1636-6TjFjHPjVH0-i-let-agents-refactor-my-codebase-for-3-weeks-then-i-read-the-code-keiji-kanazawa-microsof|#1636 — Keiji Kanazawa, Microsoft]] — later, the agents wrote a scoring guide that fitted one example.
    - **Anchor:** `6TjFjHPjVH0` 00:16:38.502 → 00:16:40.802 · confidence: high
    - **Quote:** "I caught the agents cheating again"
  - [[1744-SRhXgeNluIk-software-factories-escape-from-trash-mountain-steve-yegge-gas-town|#1744 — Steve Yegge, Gas Town]] — each factory went through the same collapse.
    - **Anchor:** `SRhXgeNluIk` 00:02:27.192 → 00:02:30.192 · confidence: high
    - **Quote:** "and then it just turns into garbage mountain"
  - [[1744-SRhXgeNluIk-software-factories-escape-from-trash-mountain-steve-yegge-gas-town|#1744 — Steve Yegge, Gas Town]] — the working factory is still rewritten often.
    - **Anchor:** `SRhXgeNluIk` 00:20:06.903 → 00:20:09.103 · confidence: high
    - **Quote:** "despite me having to burn it down and rewrite it about every two months"
    - **Currency checked (2026-12-25):** still current. Swept the 28 talks ingested after #1744 for a software or dark factory near rewrite / burn / start over / garbage: 0 hits.
- **Caveats / counterevidence:** Horthy, Kanazawa and Yegge each report one system, not a count of incidents. In the first talk Horthy says the training argument cannot be proven without a maintainability benchmark; claim 47 holds the later benchmark score. The link from each failure to a mechanism in Chapters 8 and 9 is the book's explanation, not Horthy's.
- **Candidate chapters:** 11, 8, 9
- **Reusable phrasing:** Excellent machinery with unexamined intent produces more of the wrong thing, faster.

## 40) Throughput metrics such as PR counts can disguise whether a factory works, so measure outcomes
- **Why it matters:** A factory measured on lines or PRs always looks like a triumph. Measured on releases or value, the same factory can be an expensive way to grow a queue. The proxy is easier to collect and always looks better.
- **Support level:** moderate
- **Supporting sources:**
  - [[1206-HvboD89DyQ8-no-that-s-not-a-software-factory-ryan-cooke-workos|#1206 — Ryan Cooke, WorkOS]] — output numbers can disguise how well these systems work.
    - **Anchor:** `HvboD89DyQ8` 00:01:54.040 → 00:01:57.640 · confidence: high
    - **Quote:** "can actually disguise how well these systems are working."
  - [[1206-HvboD89DyQ8-no-that-s-not-a-software-factory-ryan-cooke-workos|#1206 — Ryan Cooke, WorkOS]] — PR percentages and counts may mislead.
    - **Anchor:** `HvboD89DyQ8` 00:02:02.280 → 00:02:04.000 · confidence: high
    - **Quote:** "may be lying in overall increase in PRs."
  - [[1206-HvboD89DyQ8-no-that-s-not-a-software-factory-ryan-cooke-workos|#1206 — Ryan Cooke, WorkOS]] — output is hard to tie to outcomes.
    - **Anchor:** `HvboD89DyQ8` 00:02:04.760 → 00:02:11.120 · confidence: high
    - **Quote:** "It's very hard to distinguish whether the output is actually driving outcomes."
  - [[1206-HvboD89DyQ8-no-that-s-not-a-software-factory-ryan-cooke-workos|#1206 — Ryan Cooke, WorkOS]] — after a first factory did no better than engineers with agents on their laptops.
    - **Anchor:** `HvboD89DyQ8` 00:03:55.840 → 00:03:58.440 · confidence: high
    - **Quote:** "It's not sufficient that the factory is producing code."
  - [[1206-HvboD89DyQ8-no-that-s-not-a-software-factory-ryan-cooke-workos|#1206 — Ryan Cooke, WorkOS]] — a first factory did no better than engineers with agents on their laptops.
    - **Anchor:** `HvboD89DyQ8` 00:03:43.120 → 00:03:45.000 · confidence: high
    - **Quote:** "It was actually pretty indistinguishable for us"
  - [[1692-PEkRWqhBbl4-earning-autonomy-from-missions-to-workstreams-luke-alvoeiro-factory|#1692 — Luke Alvoeiro, Factory]] — a better number: the regret-free merge rate, for agents and people side by side.
    - **Anchor:** `PEkRWqhBbl4` 00:12:36.880 → 00:12:41.100 · confidence: high
    - **Quote:** "the share of changes that merge and never need a revert or a follow up fix"
  - [[1744-SRhXgeNluIk-software-factories-escape-from-trash-mountain-steve-yegge-gas-town|#1744 — Steve Yegge, Gas Town]] — players could not absorb the volume and asked for a roadmap.
    - **Anchor:** `SRhXgeNluIk` 00:05:27.794 → 00:05:29.794 · confidence: high
    - **Quote:** "they can't look at 100 features a day"
    - **Currency checked (2026-12-25):** still current. The figure describes Yegge's own factory. Swept the 28 talks ingested after #1744 for features or pull requests per day: 0 hits.
- **Caveats / counterevidence:** Measuring outcomes has a cost: Cooke says it needs dedicated full-time teams. Cooke's talk argues the point; it does not report outcome data. Alvoeiro names the regret-free merge rate and gives no figure for it. That a low revert rate can also mean nobody noticed is the chapter's reading.
- **Candidate chapters:** 11, 10
- **Reusable phrasing:** Throughput moves whether or not anything improves. Instrument the number that embarrasses you.

## 41) Process trades optionality for predictability, and whether to pay depends on the work and on the cost of being wrong
- **Why it matters:** Every framing of the trade-off names the same choice from a different angle, and none resolves it in general. So the question is never "process or not", but whether this change is worth the price.
- **Support level:** weak
- **Supporting sources:**
  - [[711-t4359sKBu4w-bounded-autonomy-between-free-will-and-determinism-angus-j-mclean-oliver|#711 — Angus J. McLean, Oliver]] — frames agent autonomy as a bounded space between free will and determinism.
    - **Anchor:** `t4359sKBu4w` 00:00:23.080 → 00:00:23.880 · confidence: high
    - **Quote:** "between free will and determinism"
  - [[1095-pqlWNihgdjI-from-ai-assisted-to-ai-native-building-a-frontier-development-team-clare-liguori-aws|#1095 — Clare Liguori, AWS]] — changing how a team works costs output first.
    - **Anchor:** `pqlWNihgdjI` 00:09:46.120 → 00:09:52.680 · confidence: high
    - **Quote:** "their productivity actually went down as they intentionally adopted a new way of"
  - [[1377-7Y4sbZgBdnc-is-the-agent-harness-dead-jediah-katz-spacexai|#1377 — Jediah Katz, SpaceXAI]] — scaffolding that taught coding habits stops paying as models learn them.
    - **Anchor:** `7Y4sbZgBdnc` 00:05:47.320 → 00:05:48.680 · confidence: high
    - **Quote:** "no longer adds coding intelligence."
- **Caveats / counterevidence:** McLean's quote is the talk's own title phrase, so it frames the trade-off rather than argues it. Against claim 42, Amazon's pilot of 50 teams found that the teams which changed how they worked gained most; it was observational, and AWS sells one of the tools. The claim that the answer turns on reversibility and cost of error is the chapter's.
- **Candidate chapters:** 12
- **Reusable phrasing:** A process buys predictability with optionality. The only question is whether this change is worth the price.

## 42) Across two measured changes in this repository, added process did not change the outcome; it changed the cost
- **Why it matters:** Process advocacy is mostly unmeasured. The Lab ran the counterfactual twice, with a control arm, Pocock's skills and superpowers on the same prompt. Chapter 12's answer to "how much process" rests on this, not on vendor claims.
- **Support level:** moderate
- **Supporting sources:** the Lab's two bake-off rounds (repo artifacts, below).
- **Artifact anchors:**

**Artifact anchor:**
- kind: file
- ref: research_passes/2026-11-16-sdd-bakeoff-results.md
- date: 2026-11-16
- excerpt: Artifacts-before-code was **zero** for all three arms.

**Artifact anchor:**
- kind: file
- ref: research_passes/2026-11-16-sdd-bakeoff-round2-results.md
- date: 2026-11-16
- excerpt: **+30% tokens and +50% wall time** over the Pocock arm, for an identical

- **Caveats / counterevidence:** n = 2, one repo, one model. Both changes were repairs with a known right answer, not greenfield design. Spec Kit, OpenSpec and Elephant-Goldfish were not run, so nothing here judges them. The +30% and +50% are against the cheapest arm, Pocock's skills; against the control the cost was about 11% more tokens and 35% more time. In round one the ceremonial arm alone found a second defect. The control arm is a capable model with strong defaults, not "no discipline".
- **Candidate chapters:** 12
- **Reusable phrasing:** Adding process did not change the result. It changed the cost, and what it bought showed up in verification, not in the scorecard.

## 43) An approval is a gate only if the approver is independent of the author and able to refuse
- **Why it matters:** At high volume a human approval turns into a rubber stamp, which looks the same as a real one. Sorting changes by risk keeps human attention for the changes that need it, and barring an agent from approving its own change keeps the check independent.
- **Support level:** weak
- **Supporting sources:**
  - [[1356-7b9tov5Uc5s-rebuilding-ci-for-ai-scale-commit-volume-gautam-korlam-sonar|#1356 — Gautam Korlam, Sonar]] — reviewers approve without reading because they cannot keep up.
    - **Anchor:** `7b9tov5Uc5s` 00:06:37.280 → 00:06:40.960 · confidence: high
    - **Quote:** "a lot of folks are just rubber stamping them because they cannot keep up with the high rate of PR."
  - [[1356-7b9tov5Uc5s-rebuilding-ci-for-ai-scale-commit-volume-gautam-korlam-sonar|#1356 — Gautam Korlam, Sonar]] — the control an auditor needs to see.
    - **Anchor:** `7b9tov5Uc5s` 00:16:00.399 → 00:16:03.680 · confidence: high
    - **Quote:** "the change was approved and tested by someone who did not write it."
- **Caveats / counterevidence:** One speaker, whose company sells pull-request validation. The rubber-stamping claim is an observation, not a measurement.
- **Candidate chapters:** 07, 10
- **Reusable phrasing:** An approval that never objects is a gate that cannot fail.

## 44) Autonomy should be raised in steps, with a switch that takes it back
- **Why it matters:** Agent behaviour changes often reach every user at once. A setting for how far the agent may act, plus a kill switch that needs no deployment, turns an irreversible step into one a team can undo.
- **Support level:** moderate
- **Supporting sources:**
  - [[874-zU4EagB311U-agents-need-feature-flags-sachin-gupta|#874 — Sachin Gupta]] — prompt changes ship to everyone with none of the usual rollout controls.
    - **Anchor:** `zU4EagB311U` 00:01:27.520 → 00:01:32.560 · confidence: high
    - **Quote:** "There is no canary, no segment, and no roll back"
  - [[874-zU4EagB311U-agents-need-feature-flags-sachin-gupta|#874 — Sachin Gupta]] — the autonomy setting: suggest, auto-approve or auto-execute.
    - **Anchor:** `zU4EagB311U` 00:09:12.160 → 00:09:14.640 · confidence: high
    - **Quote:** "the single biggest blast radius dial you own."
  - [[1224-y-OVWZD4j6U-the-5-levels-of-self-driving-production-eric-schwartz-traversal|#1224 — Eric Schwartz, Traversal]] — levels of autonomy for incident response, with most companies at the manual end.
    - **Anchor:** `y-OVWZD4j6U` 00:07:18.720 → 00:07:22.720 · confidence: high
    - **Quote:** "level zero is where most companies are today where everything is fully manual."
- **Caveats / counterevidence:** Schwartz's levels describe production troubleshooting, not agent autonomy in general, and Traversal sells a product at the top of the ladder. That each rung should be earned by evidence is the chapter's rule; neither speaker states it.
- **Candidate chapters:** 08
- **Reusable phrasing:** Autonomy is a dial you raise a step at a time, not a property you grant once.

## 45) The consistency problems teams face with AI are older than AI
- **Why it matters:** If the problem came with the agents, better agents would fix it. It did not. Teams have long lost the reasons behind their decisions, and agents make that loss expensive enough to fix.
- **Support level:** moderate, single-source
- **Supporting sources:**
  - [[738-504PvfXou5Y-bdd-adr-prd-wtf-capturing-decisions-for-humans-and-ai-alike-michal-cichra-safe-intelligenc|#738 — Michal Cichra, Safe Intelligence]] — the same consistency problems in every product, not only the ones built with agents.
    - **Anchor:** `504PvfXou5Y` 00:00:35.680 → 00:00:42.040 · confidence: high
    - **Quote:** "The consistency problems we face with AI and the story of capturing decisions show up in every product I have seen."
- **Caveats / counterevidence:** One speaker's experience, which includes ten years on a single product. Cichra introduces a product for testing agents in the same talk. That agents raise the cost of the problem is the chapter's argument.
- **Candidate chapters:** 3
- **Reusable phrasing:** The problem predates the agents. The agents made it expensive enough to fix.

## 46) Factories that run built the check first, and kept it where the agent could not touch it
- **Why it matters:** The working examples did not begin in the dark. They spent months on tests, build rules and checkpoints, and removed people only where a check had earned it. Speed came after independence.
- **Support level:** moderate
- **Supporting sources:**
  - [[1729-O_zcc6Xl12g-all-code-is-slop-except-mine-lauren-tan-spacexsi|#1729 — Lauren Tan, SpaceXAI]] — the groundwork came before the volume.
    - **Anchor:** `O_zcc6Xl12g` 00:01:44.400 → 00:01:48.900 · confidence: high
    - **Quote:** "it took me six months to get to a point where I could ship thousands of pull requests"
  - [[1729-O_zcc6Xl12g-all-code-is-slop-except-mine-lauren-tan-spacexsi|#1729 — Lauren Tan, SpaceXAI]] — the share of pull requests later reverted, on a team that merged 11,000 in a month.
    - **Anchor:** `O_zcc6Xl12g` 00:14:26.601 → 00:14:28.001 · confidence: high
    - **Quote:** "steady at about half a percent"
    - **Currency checked (2026-12-25):** still current. The figure describes one team. Swept the 43 talks ingested after #1729 for a share of reverted or rolled-back changes: 0 hits.
  - [[1729-O_zcc6Xl12g-all-code-is-slop-except-mine-lauren-tan-spacexsi|#1729 — Lauren Tan, SpaceXAI]] — automation multiplies what the inner loop already produces.
    - **Anchor:** `O_zcc6Xl12g` 00:15:36.801 → 00:15:42.601 · confidence: high
    - **Quote:** "if your inner coding loop produces slop, then automating that loop just produces more slop"
  - [[1743-TvsF67C2F54-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic|#1743 — Jarred Sumner, Anthropic]] — tests older than the project cannot have been shaped by the agent.
    - **Anchor:** `TvsF67C2F54` 00:17:30.802 → 00:17:33.302 · confidence: high
    - **Quote:** "so that way we know that like the agent couldn't have messed with it"
  - [[1743-TvsF67C2F54-how-to-ship-millions-of-lines-of-agent-written-code-jarred-sumner-anthropic|#1743 — Jarred Sumner, Anthropic]] — why Claude Code was not ported to another language.
    - **Anchor:** `TvsF67C2F54` 00:04:52.394 → 00:04:53.894 · confidence: high
    - **Quote:** "then you can't really trust the tests anymore"
  - [[1692-PEkRWqhBbl4-earning-autonomy-from-missions-to-workstreams-luke-alvoeiro-factory|#1692 — Luke Alvoeiro, Factory]] — autonomy rises one checkpoint at a time.
    - **Anchor:** `PEkRWqhBbl4` 00:09:49.600 → 00:09:54.180 · confidence: high
    - **Quote:** "The owner gets to set the level, but the confidence to raise it comes from watching the work"
  - [[1692-PEkRWqhBbl4-earning-autonomy-from-missions-to-workstreams-luke-alvoeiro-factory|#1692 — Luke Alvoeiro, Factory]] — the merge judge reads its policy from the main branch.
    - **Anchor:** `PEkRWqhBbl4` 00:12:01.880 → 00:12:04.540 · confidence: high
    - **Quote:** "the change can't rewrite the rules that it's being judged by"
  - [[1754-oeknLUsN_GE-agents-made-code-free-maintaining-it-didn-t-get-cheaper-dmitry-buykin-maersk|#1754 — Dmitry Buykin, Maersk]] — a check has to prove that it can fail.
    - **Anchor:** `oeknLUsN_GE` 00:13:38.599 → 00:13:42.599 · confidence: high
    - **Quote:** "every new check has to fail once on purpose before we trust it"
  - [[1754-oeknLUsN_GE-agents-made-code-free-maintaining-it-didn-t-get-cheaper-dmitry-buykin-maersk|#1754 — Dmitry Buykin, Maersk]] — the first gauge of lost control is the person.
    - **Anchor:** `oeknLUsN_GE` 00:10:25.298 → 00:10:28.898 · confidence: high
    - **Quote:** "When I'm tired and I can't explain what changed, that's the signal"
- **Caveats / counterevidence:** Tan, Sumner and Alvoeiro work for companies that sell agents or models, and report their own results. Sumner's team also wrote new tests; most of the suite predates the project. The common pattern is the chapter's reading across the talks.
- **Candidate chapters:** 11
- **Reusable phrasing:** They built the check first, and put it where the agent could not touch it.

## 47) A factory can keep a promise you can check, but it cannot choose the promise or guard one that takes months to break
- **Why it matters:** It settles where to point a factory. Faster, cheaper and safer each have a test. "Better" includes a design that stays easy to change, and no test fails on the day that design starts to decay.
- **Support level:** moderate
- **Supporting sources:**
  - [[1756-1S4hx3wgvBE-stop-building-software-factories-justin-mccarthy-diffusion|#1756 — Justin McCarthy, Diffusion]] — a factory builder tells teams not to use one for new products.
    - **Anchor:** `1S4hx3wgvBE` 00:02:24.092 → 00:02:25.192 · confidence: high
    - **Quote:** "please stop building software factories"
  - [[1756-1S4hx3wgvBE-stop-building-software-factories-justin-mccarthy-diffusion|#1756 — Justin McCarthy, Diffusion]] — because discovery has no fixed target.
    - **Anchor:** `1S4hx3wgvBE` 00:02:46.292 → 00:02:47.992 · confidence: high
    - **Quote:** "most of the time we don't know what we want"
  - [[1756-1S4hx3wgvBE-stop-building-software-factories-justin-mccarthy-diffusion|#1756 — Justin McCarthy, Diffusion]] — what a factory on an existing product should improve.
    - **Anchor:** `1S4hx3wgvBE` 00:11:11.798 → 00:11:13.998 · confidence: high
    - **Quote:** "it should be faster, it should be cheaper, it should be safer"
  - [[1756-1S4hx3wgvBE-stop-building-software-factories-justin-mccarthy-diffusion|#1756 — Justin McCarthy, Diffusion]] — and the word that needs a person.
    - **Anchor:** `1S4hx3wgvBE` 00:11:22.298 → 00:11:24.098 · confidence: high
    - **Quote:** "better may involve more of your intent"
  - [[1742--NFMsM2y0Vk-12-rules-for-a-software-factory-that-doesn-t-ship-slop-dex-horthy-factory|#1742 — Dex Horthy, Factory]] — agents wear down a codebase they keep extending: the best strict SlopCodeBench score reported here.
    - **Anchor:** `-NFMsM2y0Vk` 00:07:39.295 → 00:07:40.695 · confidence: high
    - **Quote:** "Astra again is 16%"
    - **Currency checked (2026-12-25):** still current. Swept the 30 talks ingested after #1742 for SlopCodeBench, or for a percentage near code quality or maintainability: 0 hits.
- **Caveats / counterevidence:** McCarthy sells help with brownfield factories, and says the advice is partly tongue in cheek. Horthy worked with the lab behind SlopCodeBench, and now works for a factory vendor. The benchmark paper was read on 2026-12-27 (Orlanski et al., "SlopCodeBench: Benchmarking How Coding Agents Degrade Over Long-Horizon Iterative Tasks", arXiv 2603.24755v2, May 2026). The 16% is the strict score, where a stage counts only if it and every earlier stage pass; the leaderboard at scbench.ai/leaderboard (updated 2026-10-26) gives GPT 6 Astra 16.33% strict and 31.63% with each stage judged alone. The paper reports structural erosion rising in 77% of runs, across 15 models that do not include Astra, and in 53% of human repositories. Quality prompts lowered the starting level and did not slow the decline. The agents extend programs they wrote themselves, so the benchmark does not show that existing code is where models do worst. The line between promises you can check and promises that take months to break is the chapter's synthesis; neither speaker draws it.
- **Candidate chapters:** 11
- **Reusable phrasing:** A factory can keep a promise you know how to check. It cannot choose the promise.
