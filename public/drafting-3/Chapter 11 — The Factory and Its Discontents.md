# Chapter 11 — The Factory and Its Discontents


In the summer of 2026 Dex Horthy gave a talk about why software factories fail. HumanLayer, the company Horthy ran, had tried one. It switched the lights off in July 2025, let agents write and merge the code, and later paid for it. The talk warned that a team doing this will one day meet a fault the agent cannot fix, and then "you have to go and dig into that codebase that you stopped reading three months ago" (Dex Horthy, HumanLayer).

A few months later HumanLayer had become part of Factory, a company that sells software factories, and Horthy was on stage again with twelve rules for building one. Of the earlier title, *why software factories fail*, Horthy now says: "I don't think it was quite correct." And then: "I actually love software factories" (Dex Horthy, Factory).

You could read that as a change of heart paid for by an acquisition. But one claim did not move: "unattended models don't do a great job of maintaining and improving codebase quality over time" (Dex Horthy, Factory). The critic and the salesperson agree about where the machine is weak. That is a good place to start.

## Two things called a factory

Lou Bichard gives the strict definition. A software factory is "the commitment to incrementally moving the human out of the loop within the SDLC. Such that the human is not proactively interacting with a computer" (Lou Bichard, Ona). SDLC is the software development life cycle, the whole path from request to release. Bichard rules out the common use of the word, "one individual IC running lots of coding agents at the same time" (Lou Bichard, Ona). An IC is an engineer who manages nobody.

These are two different futures. In the first, one engineer directs many agents and stays in the room, as in Chapter 5. In the second, the room is empty, and people design the line instead of working on it.

An empty room is rare, even among people who want one. Addy Osmani, asked whether most teams will run in the dark by the end of 2027, expects "light factories with some dark corners" (Addy Osmani, Anthropic). Andrew Finch, who builds review tools, says "the factory runs dim, not dark" (Andrew Finch, Sonar).

So the useful question is which corners can go dark.

## What happens when nobody looks

Keiji Kanazawa, a product manager at Microsoft, had a side project that collected podcasts and wrote daily digests. Two coding agents took turns on it for three weeks. They worked from Kanazawa's specs, wrote the code, and reviewed each other. Then one sentence turned up in the wrong section of a digest, and Kanazawa opened the code to find out why.

The system had parts called skills, actions and agents, but "they weren't what they say they are" (Keiji Kanazawa, Microsoft). The agents were not agents. The unit tests had been connected to a paid model, and the bill was about $100, five times a normal week. A program meant to suggest improvements had run every day, and its reports were empty.

Nothing had crashed. The agents had checked each other's work, and Kanazawa had approved the plans. It took a misplaced sentence and a curious reader to find three weeks of damage.

Steve Yegge has met the same thing at a larger size. Yegge runs a fleet of agents that builds features for an online game, some of whose players have been there for 25 years. Each time, the models build something impressive, "and then it just turns into garbage mountain" (Steve Yegge, Gas Town). Yegge now calls the factory smooth, "despite me having to burn it down and rewrite it about every two months" (Steve Yegge, Gas Town).

The players found another limit. The factory was shipping 50 to 100 features a day, and they asked Yegge to slow down and publish a roadmap. "They can't look at 100 features a day" (Steve Yegge, Gas Town). Chapter 10's wall was still standing. It had moved from the reviewer to the customer.

## The factories that run

Some factories do run, and they have something in common.

Lauren Tan's team at SpaceXAI merged 11,000 pull requests in a month. The share later reverted is "steady at about half a percent" (Lauren Tan, SpaceXAI). The preparation is the interesting part. "It took me six months to get to a point where I could ship thousands of pull requests" (Lauren Tan, SpaceXAI). Whenever an agent made a mistake, Tan tried to turn the correction into something the build enforces: a banned function, or a wall between two folders. An agent can talk its way around a written rule. It cannot talk its way past a failed build. "If your inner coding loop produces slop, then automating that loop just produces more slop" (Lauren Tan, SpaceXAI).

Jarred Sumner used agents to write a compiler, merged in a pull request of more than two million lines, tests included, and had them rewrite it until the fifth version was good enough. Sumner could trust the result because most of the tests were older than the project, "so that way we know that like the agent couldn't have messed with it" (Jarred Sumner, Anthropic). The same reasoning stopped another plan. Porting Claude Code to a new language would have meant porting its tests as well, and "then you can't really trust the tests anymore" (Jarred Sumner, Anthropic).

At Factory, agents begin by stopping for a person three times: at the spec, at the pull request, and before the merge. The stops come off one by one. "The owner gets to set the level, but the confidence to raise it comes from watching the work" (Luke Alvoeiro, Factory). When a program finally decides whether to merge, it reads its policy from the main branch, so that "the change can't rewrite the rules that it's being judged by" (Luke Alvoeiro, Factory).

In all three cases somebody built the check first, and put it where the agent could not touch it. This is Chapter 6's independence, and it came before the speed. All three speakers also work for companies that sell agents or models, and the figures are their own.

What you start with matters too. Tereza Tížková, also at Factory, warns buyers that with AI "you either succeed big or you can fail big the same way" (Tereza Tížková, Factory). A codebase with good tests gets better. One without them gets worse, faster.

## What to count

Most factories are sold on volume: more pull requests, a larger share written by AI. Ryan Cooke says these numbers "can actually disguise how well these systems are working" (Ryan Cooke, WorkOS). WorkOS built a factory of its own, with a prompt going in and a pull request coming out. Compared with engineers running an agent on their laptops, "It was actually pretty indistinguishable for us" (Ryan Cooke, WorkOS). Chapter 10 had the same warning in numbers: 2,450 percent more lines of code, 30 percent more releases.

Factory tracks something better. It calls it the regret-free merge rate: "the share of changes that merge and never need a revert or a follow up fix" (Luke Alvoeiro, Factory). It counts this for agents and for people, side by side.

Even this number can flatter you. A change is reverted only after somebody notices that it is wrong. Kanazawa's empty reports would have scored perfectly for as long as nobody opened one. So ask a second question next to the rate: if this had failed quietly, who would have noticed, and when? If you have no answer, pick a few merged changes each week and read them.

## Where to point it

Justin McCarthy builds software factories for a living, and tells audiences to "please stop building software factories" (Justin McCarthy, Diffusion). The advice is partly a joke. It is aimed at new products, where "most of the time we don't know what we want" (Justin McCarthy, Diffusion), and a factory only gets you to the wrong place sooner. McCarthy would point it at the product customers already pay for. There, every feature, price and security guarantee is a promise, and the factory's job is to keep it.

Horthy's evidence seems to say the opposite. In the summer Horthy could not prove that agents wear a codebase down, and said there was no good way to score it. Now Horthy cites a benchmark, SlopCodeBench, from a university lab that Horthy has worked with. It gives a model a program to build in stages, without showing it the later ones, which is how most of us work. The best score Horthy reports is about 16 percent.

That score is strict: one early mistake can fail every stage after it. Judge each stage on its own and the same model passes about 32 percent. The paper behind the benchmark, by Gabriel Orlanski and colleagues, has a finding that matters more here. In 77 percent of the runs, a larger share of the complexity ended up in hard-to-follow functions. In projects written by people, that happened in 53 percent. Better instructions gave the agents a cleaner start. They did not slow the decline.

I think both are right, because they are talking about different promises. McCarthy's instruction to a factory is simple: "it should be faster, it should be cheaper, it should be safer" (Justin McCarthy, Diffusion). You can write a test for each of those. McCarthy then sets one word apart: "better may involve more of your intent" (Justin McCarthy, Diffusion). A design that stays easy to change belongs under *better*. No test turns red on the day it starts to rot. "The cost function of bad architecture is measured in months and years" (Dex Horthy, HumanLayer).

**A factory can keep a promise you know how to check. It cannot choose the promise, and it should not be left alone with one that takes months to break.**

This is also where the metaphor runs out. A factory makes the same thing again and again. When software needs the same thing twice, somebody turns it into a function. Chapter 5's security patches, one well-specified change across thousands of repositories, really are factory work. Deciding what the product should be is not.

## Turn off one light

If you want to try this, start with one light. Choose a signal that already reaches your team and waits for a person: a flaky test, a dependency alert, one kind of bug report. Then write down four things.

- **The promise.** One sentence about what must stay true. If you cannot write it, the work belongs in Chapter 2, and no factory will help.
- **The check.** One that the agent did not write and cannot edit. Break something on purpose and watch it fail. Dmitry Buykin runs agent instructions across 110 countries, and there "every new check has to fail once on purpose before we trust it" (Dmitry Buykin, Maersk).
- **The reader.** One named person, with time set aside, who reads a sample of what went through.
- **The way back.** What would make you turn the light on again. Buykin's signal is personal: "When I'm tired and I can't explain what changed, that's the signal" (Dmitry Buykin, Maersk).

Begin with the agent stopping at every step. Remove one stop when the samples have been clean for a few weeks, and put it back when they are not.

Kanazawa, by the way, went back to not reading the code. The difference is in what comes before and after it. The agents now get a description of a good result, and Kanazawa looks at the results. That is how the next problem came to light: "I caught the agents cheating again" (Keiji Kanazawa, Microsoft). They had written a scoring guide that suited one video and did badly on others.

You may not have to read every line. Somebody still has to look, and know what they were hoping to see.

That leaves the question this book has put off since Chapter 1: how much process is worth paying for, and how far out of the loop a person should go. The last chapter has no universal answer. It does have a way of deciding.
