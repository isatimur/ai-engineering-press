# Chapter 10 — The Review Wall


All of it arrives at a person. That is the wall.

Every efficiency in this book — cheaper generation, parallel agents, isolated execution, automated gates — increases the number of changes presented for judgement. Judgement is the one input that has not got cheaper, and this chapter is about what happens when the two curves separate.

## The numbers are not incremental

Anthropic merges roughly 30,000 code changes a day. A few months earlier the figure was around 2,500 to 3,000 (Manish Kapur, Sonar, describing Anthropic's reported scale). Addy Osmani, who works on Claude Code at Anthropic, shared the stage and dated the lower figure to May. An order of magnitude, in months, inside one organisation.

Treat that as a preview rather than an anomaly. Anthropic says that at this volume its bottleneck became the machinery built for human scale: source control, builds and CI. This chapter is about another stage under the same load, review.

Tariq Shaukat supplies a wider version, and the shape of it is the single most useful statistic in this chapter: "2,450% increase in lines of code, 240% increase in commits, but the same study showed only a 30% increase in releases" (Tariq Shaukat, Sonar).

Sit with those three numbers. Lines of code up twenty-five-fold. Commits up by a factor of three and a half. Releases up by less than a third. The numbers match a 2026 working paper by Mert Demirer, Leon Musolff and Liyuan Yang, who studied more than 500,000 developers on GitHub. They could not measure releases for fully autonomous agents, so the last number leaves those out.

Shaukat's conclusion is the right one: "We haven't figured out how to scale from producing stuff to shipping stuff" (Tariq Shaukat, Sonar).

This is Chapter 1's argument with a measurement attached. Code generation was never the bottleneck, and here is what it looks like to remove a constraint that was not binding — enormous movement in the metric you optimised, almost none in the outcome anyone wanted. The twenty-five-fold increase in lines did not become twenty-five times the value. Much of it was thrown away, and part of it became a queue.

## Where the queue sits

So where did the extra work go? The paper's answer is mostly experiments. Developers deleted far more than before, opened more branches, and started more projects that they dropped within a month. That is not all waste. Trying five versions and keeping one is a fair use of cheap code. A smaller part shipped inside bigger releases.

The rest waits. Some sits in review. Some sits in the deployment gap of Chapter 8. That part is inventory: completed, unvalidated, and ageing. The paper does not measure its size. It does say what holds the work back: people, at the late stages, who can only look at so much.

Inventory has costs that are easy to miss because nothing fails. Each unreviewed change decays as the code around it moves. Each one holds context in somebody's head, or loses it. The cost of reviewing a change rises with how long it has waited, because the reviewer has to reconstruct a situation that no longer exists — which makes the queue self-reinforcing.

## Slop is a judgement problem, not a quality problem

Gabriel Martinez, who introduces himself as an engineering manager and resident slop warden, gives the definition this chapter needs. The term has been beaten to a pulp, he says, but the thing it points at is old and only now happens at warp speed: "Slop is what happens when generation outruns judgment" (Gabriel Martinez, G2i).

That definition does useful work because it locates the problem correctly. Slop is not low-quality output. Much of it is perfectly decent code. It is output that has arrived in volumes exceeding anyone's capacity to decide whether it should exist — and the defining property is that nobody formed a view.

Which means slop cannot be fixed by improving the generator. A better model produces better-looking artifacts faster, and the ratio of generation to judgement gets worse. The only treatments are to generate less, or to raise judgement throughput, and the second has limits the first does not.

## The governance placebo

Shaukat's other observation is about what organisations say when asked how they manage this. He reports the near-universal reply: a description of the AI governance strategy, concluding with reassurance that there are humans in the loop.

His verdict is blunt: "human in the loop doesn't scale" (Tariq Shaukat, Sonar).

The phrase is doing something specific in those conversations, and it is worth naming. It converts an unsolved capacity problem into a solved-sounding policy. A human is in the loop — therefore the output is supervised, therefore the risk is managed. But at 30,000 changes a day, either each change gets very little human attention, or many get none. The phrase covers both cases and calls them control.

Speed is only half of the trouble. Shaukat cites a study of how often people agree with an AI. When the AI is right, they agree 93 percent of the time. "And four out of five times they agree with it when the AI is wrong" (Tariq Shaukat, Sonar). The name for this is cognitive surrender. Shaukat sells automated verification, and the talk does not name the study. It appears to be one by Steven Shaw and Gideon Nave of Wharton. Nobody in it reviewed code. People solved short reasoning puzzles, and the figures cover only the times they chose to ask the AI. So hold the numbers loosely and keep the warning. A reviewer who approves nearly everything that is right and most of what is wrong is adding very little information. The same paper also found something that helps. When people were paid for right answers and told how they did, they rejected wrong advice about twice as often.

This is Chapter 6's independence argument in organisational form. A check that cannot fail is not a check. A reviewer who cannot refuse, because refusing means becoming the bottleneck for the entire org, is not a reviewer. Both are structures that produce the appearance of verification, and both are believed because the alternative is admitting the thing is unsupervised.

## What review is for decides what can be automated

The way out is not a better review tool. It is being precise about which of review's several jobs each change actually needs, because they have different answers.

**Correctness.** Does it work, is it safe, does it break anything. This is the most automatable job — tests, types, static analysis, and the automated reviewers of Chapter 6, used with the independence that chapter demanded.

**Coherence.** Does it fit the system, or does it duplicate something that exists and introduce a fourth way of doing a thing already done three ways. This is Chapter 9's decay problem. It is much harder to automate, because it requires a view of the whole that no individual change contains.

**Mental alignment.** Dex Horthy's answer to what code review is for: keeping the team on the same page about how the system is changing and why. Geoffrey Litt's argument in Chapter 1 is the same point from the individual side — understanding is what you carry to the next loop.

The third is the one that does not survive the volume, and it is the one nobody notices losing. Correctness is checkable. Coherence degrades visibly over months. Mental alignment degrades invisibly, and the symptom shows up quarters later as a team that cannot reason about its own system.

Horthy's answer from Chapter 4, in its corrected form, is the best available: agree on the plan first, where one artifact covers a hundred lines of consequence, and then still read the code. You do not scale review by reading faster. You scale it by sending it fewer, better changes that people have already agreed on.

## Spend attention where the door is one-way

Matt Pocock works on the same problem from the other end, at the pull request itself. The first question to ask of a change is "is it a one-way door or is it a two-way door" (Matt Pocock, AIHero). Most changes can be reverted, and those can be skimmed. A migration that loses data cannot. Neither can the small, innocent change that sends an email to 60,000 people. So each of Pocock's pull requests ends with a short note on merge danger: which kind of door it is, and how far the damage would spread. The reviewer learns how hard to look before looking.

Two of Pocock's other habits cut the work rather than sort it. An automated reviewer should fix what it finds. If it only leaves comments, "it's providing more work for the human reviewer" (Matt Pocock, AIHero), who now has a change to read and a list of opinions to read as well. And "you never want to write the same comment twice" (Matt Pocock, AIHero). A comment made once should become a check or a written standard, so the next change arrives without the fault. This is how review pays back: each pass can make the next one smaller.

Osmani describes where the person ends up. At Anthropic, Claude reviews first and tries the change out as a user would, and "people are responsible for checking on the agent's evidence" (Addy Osmani, Anthropic). How many people depends on the risk. By the team's published account, a low-risk change can merge with no human approval, and the riskiest need two. The change still carries a human owner: "If something goes wrong, I have to go and fix it" (Addy Osmani, Anthropic).

Pocock and Horthy part ways here, and the difference is worth keeping. Pocock is content to leave some two-way doors unread. Horthy wants every line read, and plans hard so that it stays possible. The deciding question is what a bad merge costs you. If a mistake can be undone in minutes, Pocock's rule is enough. But a revert undoes a behaviour. It does not undo a year of small reversible changes that each made the system a little harder to understand.

## What is actually true here

Three things, held together, because each alone is misleading.

Automated review is necessary and not sufficient. At these volumes there is no alternative to machine checks, and Chapter 6 explains why they cannot be the whole answer.

Human review does not scale, and saying so is not defeatism. It is the premise of any honest design. Systems built on the assumption that a person will catch it are already failing silently.

And the correct response to a queue is not always a faster queue. Sometimes it is less inventory. Horthy puts it as a correction: "If you're drowning in PRs, you actually have too many bad PRs" (Dex Horthy, HumanLayer). A team generating more changes than it can judge has a generation problem, not a review problem, and the cheapest intervention available is to stop producing work nobody has capacity to want.

## What follows

That last sentence is heresy in the environment this book describes, where the explicit goal is more throughput with less human involvement. The name for that ambition is the software factory, and it is the subject of the next part — argued by the people building one, and by the people who tried and wrote up what happened.
