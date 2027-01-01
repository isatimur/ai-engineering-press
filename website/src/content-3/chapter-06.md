# Chapter 6 — The Independence Problem


Chapter 5 ended on a question. If a step is complete when its check passes, then the check is where the authority sits — and nothing so far has established that the check is any good.

This is the chapter the rest of the book leans on. The claim is narrow and unfashionable: **verification has to be independent of the thing it verifies, and almost nobody's is.**

## Start with how often it matters

Corey Gallon gives this chapter its baseline, and he gives it with a number rather than an impression. He put over 107 billion tokens through agents in a year, then went back through his own sessions to see where they went wrong. "In about four in 10 sessions, an agent got something wrong that mattered" (Corey Gallon, Rexmore).

Not four in ten lines. Four in ten sessions contained a consequential error. The figure counts errors made, before any review: "It isn't how often those errors made it into work outputs" (Corey Gallon, Rexmore). That rate is the thing every other argument in this chapter has to be sized against. It is low enough that an unreviewed agent looks competent most of the time, and high enough that an agent nobody reviews will sooner or later ship something bad.

Tomas Reimers of Graphite describes the aggregate version from the vantage of a company that reviews code for a living. Their product started about a year ago, and what they noticed was simple: "the amount of code being written by AI was going up and up and up, but so was the amount of bugs" (Tomas Reimers, Graphite).

Both halves follow from Chapter 1. Generation got cheap, so volume rose. Defect rate per unit did not fall to zero, so defects rose with volume. The constraint moved to catching them.

## The verifier is not a neutral instrument

The obvious response is to add an automated reviewer. The problem is that the reviewer can be wrong too, in two different ways. It can look at the wrong evidence. And it can share the blind spots of the thing it reviews.

A team from Browserbase, working with a Microsoft researcher, measured the first on a web-agent benchmark. Judged by the official WebVoyager judge, the model scored 74%. Judged by a verifier built to agree with human labels, the same model on the same benchmark scored around 38%. As they put it, "there's a huge gap between what the existing verifiers say and what is actually the ground truth" (Browserbase).

Sit with the size of that. The judge did not shade the result. It nearly doubled it. Every decision made on the strength of that 74% — ship it, move on, optimise something else — was made on a number in which, by the stricter count, about half the successes were false.

The stricter judge is not the truth either. In the paper behind the talk, *The Art of Building Verifiers for Computer Use Agents*, it failed about three in ten of the runs that people had passed. The real score is probably somewhere between the two. And a stronger agent lost less: one built on GPT-5 went from 91% to 71%.

Still, note the direction of the error. On one of the sets that people had labelled, the old judge failed about a quarter of the good runs and passed nearly half of the bad ones. A noisy instrument announces itself through inconsistency. A generous one reads as good news, and good news is rarely audited.

Would a better model have fixed the old judge? The authors tried that. They put a much newer model in the same seat, and its agreement with people improved only modestly. What helped was changing what the judge looked at.

So the better verifier had to earn its number. Its builders made it look at screenshots of what happened, not at the agent's account of what happened. They compared its verdicts with human labels, and kept two thirds of those labels out of their own sight until the work was finished. In the end it "agrees with humans as often as humans agree with one another" (Browserbase). That is a modest sentence, and it is the right standard. A judge nobody has compared with people is an opinion with a decimal point.

The second way to be wrong is harder to see. Elliot Kim and colleagues compared more than 350 language models in 2025 and asked what happens when two of them both get a question wrong. On one leaderboard they picked the same wrong answer 60% of the time, where chance would give about a third. Models from the same company agreed more. The most accurate models also agreed more, even across companies. This is the mechanism to carry forward. When a verifier shares the mistakes of the thing it judges, its errors do not cancel. They confirm.

## Independence has to be engineered

Tariq Shaukat of Sonar states the design principle that follows, and it is the clearest articulation of this chapter's thesis in the corpus. What they have seen work is "zero trust multi-layered verification" — and the reasoning is explicit: "Every model has biases. Every model produces has a character has a personality. So, let's make sure we use different models and different techniques to make sure your code is safe, to make sure it's reliable, to make sure it's secure" (Tariq Shaukat, Sonar).

Different models and different techniques. Not a better model: a *differently* wrong one, plus methods that fail for unrelated reasons. A type checker and a language model do not share blind spots, because they do not share a mechanism. Two frontier models prompted similarly very well might.

Daksh Gupta's company, Greptile, reviews pull requests for thousands of others, and it has put a number on this. When one model both writes and reviews the code, it misses its own kind of mistake, because "they fail in the same ways during review that they do during code generation" (Daksh Gupta, Greptile). Give the review to a different vendor's model and "there's a 10% higher catch rate" (Daksh Gupta, Greptile). It is a vendor's own figure, and Gupta does not say whether it means ten points or a tenth more. Either way it is modest. That is useful to know. Swapping the model buys some independence, and it does not buy all of it.

Shaukat also frames the upstream half of this as preemptive verification — reducing how much there is to verify in the first place, which is where Chapters 2 through 4 earn their place. A specification that was argued over produces less for the verifier to catch.

Uber's uReview is the same philosophy at industrial scale, built for thousands of engineers across hundreds of teams (Will Bond & Ameya Ketkar, Uber). At that size the economics are unforgiving in a specific way: a reviewer that cries wolf gets ignored, and an ignored reviewer is worse than no reviewer, because it occupies the slot where a real check would have gone. The reviewer cannot be asked how sure it is, either: "the model doesn't know that it's wrong" (Ameya Ketkar, Uber). So Uber looks at what the engineers do, by tracking whether a comment leads to a change. About two thirds do. That shows the comments are acted on, not that they are right, because an engineer can accept a bad suggestion too. And look at how it is counted. By Uber's published account, uReview runs again on the final commit, and a comment counts as addressed if the reviewer no longer raises it. The engineer supplies the change. The reviewer still marks its own work.

## What a cold reader sees

The rest of Gallon's evidence is a story about a letter. A company in the portfolio was in a billing dispute, and an agent drafted a demand letter on the premise that the vendor's contract had expired. The agent then checked its own claims against the contract and the invoices, and reported them verified.

Next came reviewers with none of the drafting agent's history. Each got the letter, the contract, the invoices and a role with a reason to find fault: the company's litigator, the vendor's counsel, and an auditor who trusts no number. The auditor found the sums correct to the cent. Both lawyers found the same clause in the fine print. The contract had renewed itself for three years, less than three weeks earlier. The letter would have walked the company out of a contract still in force.

The drafting agent had read that contract. While revising, it had even deleted a line that had the renewal right. Gallon's summary fits this whole chapter: "The original agent's own check had agreed with its own error" (Corey Gallon, Rexmore).

Look at what made the difference. Gallon's talk credits no better model. The reviewers had less information than the author, and that was the point: no drafts, no history, and no conclusion to agree with. One letter does not prove a rule, but it shows the risk: the context that makes an agent useful while it writes can blind it when it checks.

## Why your own gates are the most dangerous

Here is where the principle bites hardest, and it is the part the vendor literature does not cover, because it is not about a product.

The reviewer that shares your blind spots is not usually a model. It is you, last Tuesday.

A gate you wrote encodes your understanding of what can go wrong. It tests the failures you imagined. It passes the failures you did not — silently, with a green tick, which is the same signal it gives when everything is genuinely fine. The gate is not lying. It is answering a question you wrote, and you wrote the question out of the same understanding that produced the code.

This repository has supplied an uncomfortable number of examples. Each one is a commit you can read, and I give its number.

A gate that validated generated diagrams reported zero stale and zero missing-source for almost six months in CI, while erroring on every single file, because it ran a command that works on a Mac and fails on Linux (3d3935da). It never found a problem there because it never read a file. A green tick, every run.

An integrity runner that ran several sub-checks collected the exit code of one of them into a variable and never read the variable. A crash in that sub-check printed a traceback and the runner reported that all anchors resolve (cc1f2f67).

An anchor verifier required an excerpt of at least three characters, so that a quote could not be a single punctuation mark. But `---` and `+++` are three characters, and both appear in almost every diff, so either would have certified nearly any commit it was pointed at (41878cba).

And a capture format asked authors to paste the evidence block into the same file the verifier searched for the evidence — so the file proved the claim by containing the claim. Stripping the pasted blocks turned a clean result into three failures (c6a7400f).

Each of these was written by someone competent, trying to be careful, with the explicit goal of catching mistakes. That is the uncomfortable part. Conscientiousness is not the defence. Several of them were introduced *by the work of fixing the previous one*.

## What independence actually requires

The practical content of this chapter is three habits, and none of them is a tool.

**Make the check fail on purpose.** A check never observed failing has not been shown to work. Break the thing deliberately and confirm the gate goes red. This is the only direct evidence that a passing result carries information, and it takes minutes.

**Check with a different mechanism than you built with.** If a script's output verifies the script, you have one mechanism agreeing with itself. Rebuild the test independently, or verify against a source the implementation never touches.

**Treat a silent pass as suspicious when the thing is new.** A gate that has never once objected is more likely to be blind than to be guarding a perfect codebase. The first question is not what it caught, but what it *would* catch — and the answer should come from a demonstration, not an inspection of the code.

Each of these is a way of buying independence that nobody will sell you, because the thing you need is not a better verifier. It is a verifier that fails differently from you.

## What follows

Agreeing that gates must be able to fail is easy. Building ones that can, in a pipeline where most of the code arrives from a machine and the volume keeps rising, is a different problem — and it has its own economics, because a gate that fires constantly gets switched off and a gate that never fires gets trusted.

That is Chapter 7.
