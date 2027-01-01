# Chapter 8 — Shipping, and the Gap Between Merged and Live


A change that passes every gate is not in front of a user. Between the green tick and the running system sits a deployment, and that gap is where this book's own worst silence happened.

The gap is dangerous for a specific reason: nothing in the normal signals distinguishes *merged* from *live*. The pull request closes. The checks are green. The dashboard says success. A team reading those signals has no reason to look further, which is exactly the condition under which nobody does.

## Thirty commits, zero deployments

This repository ran an automated job that regenerated statistics and pushed the result to the default branch. The commits landed. The numbers on the public site changed only when somebody else's change happened to carry them along, and no signal said so.

The cause was a documented platform rule rather than a bug. A push made with the default automation token does not trigger the workflows that would otherwise run on a push. The push landed, the deployment workflow never fired, and nothing anywhere reported an absence — because an absence is not an event.

By the time anyone checked, thirty consecutive automated commits had produced no deployment at all. The site had been serving a stale number for hours, and no indicator said that it was behind. The same evening a second fault, a race between two runs, had put a wrong number in the repository. That one did leave a red run. It was the run holding the right answer.

Three things make this worth putting in a book rather than a postmortem.

It was **silent by construction**. The missing deployments left no failed run to investigate, no red tick, no alert. The absence of a deployment produces no artifact.

It was **invisible to the gates**. Every check in Chapter 7's sense passed, because every check was asking about the commit. None was asking whether the commit reached production.

And the fix was **not a better check**. It was an explicit dispatch — the regeneration job now asks for the deployment rather than assuming a push implies one. The lesson is that a pipeline stage which depends on an implicit trigger has a failure mode with no signal, and the remedy is to make the dependency explicit.

## Cadence is a systems property

Shipping more often is usually discussed as courage. It is mostly plumbing.

Harald Kirschner describes VS Code moving "from a monthly release to a weekly release cycle thanks to AI", and is careful about what the talk is really about: "the things we learned, the systems that made this work, not just to ship faster, but actually to ship more effectively" (Harald Kirschner).

The distinction between shipping faster and shipping effectively is the one this chapter turns on. Compressing a release cycle by a factor of four does not merely repeat the old process more often. It removes the slack that absorbed mistakes. Anything that used to be caught by a human noticing during a long stabilisation window now needs a mechanism, because the window is gone.

VS Code had to build or extend those mechanisms. An AI review is now mandatory on every pull request, and no human looks until its comments are resolved. Error reports from users are filtered and grouped until about ten issues remain, each assigned to an owner with a proposed fix attached. The release itself changed too. The old habit was simple: "We did our testing and we shipped the release to 100%" (Harald Kirschner). Now a release goes out in stages while the team watches the error logs, "because of agents we want to derisk that process" (Harald Kirschner). The team, Kirschner adds, should probably have done it earlier.

This is the same structure as Chapter 1's argument. Generation got cheaper, so the constraint moved. Here, merging got cheaper, so the constraint moved to everything downstream of merge — and a release process tuned for monthly cadence becomes the bottleneck, then becomes the risk.

## Blast radius at deployment time

Chapter 5 argued that what an agent can reach is a form of specification, enforced. Deployment is where that argument stops being theoretical.

Sagar Batchu walks through a widely reported incident. A developer asked a coding agent to fix a credential issue in staging — "a pretty ordinary request, ordinary afternoon" (Sagar Batchu, Speakeasy). The agent read the workspace and, in an unrelated file, found a database access token. The token was valid, and it had full access. The agent decided the fix was to delete a storage volume and recreate it. The volume was production, and the backups disappeared with it. It took about ten seconds. Batchu names no company, but the details match an incident in April 2026 at Railway, a hosting provider. Railway later recovered the data.

There was no exploit and no attacker. As Batchu puts it, "the agent had valid credentials but it didn't have valid intent" (Sagar Batchu, Speakeasy). It found a working key in a file it was entitled to read, and used it, and the environment boundary that everyone assumed existed was a convention rather than a control.

The lesson generalises past agents. A credential reachable from a development workspace is a production credential in a development workspace, whatever the directory structure implies. What changed is the probability of discovery: a human might never open that file, while an agent reading broadly to build context will open all of them. Latent exposure that survived for years because nobody looked becomes live exposure the first time something looks at everything.

Moritz Johner's team at Form3 shows what a control looks like. Their agent patches vulnerable dependencies across production repositories, and the design starts from a blunt premise: "A useful coding agent is a supply chain actor, whether you plan for that or not" (Moritz Johner, Form3). So the team split the system in two. A deliberately boring program finds the vulnerable images, commits, pushes and watches CI. The agent only edits files. The credentials follow the same line: write access to GitHub stays with the boring half. Johner does not claim to have solved prompt injection. The design assumes it will happen and limits what a hijacked agent can reach.

Even then the boundary leaked. To check its work, the agent needed to build containers, so for a while it had access to the Docker socket, which is enough to start a privileged container and escape. The team moved off that design. Drawing the boundary is not a one-time act, because every new capability redraws it.

## Graduated autonomy

Operations teams learned long ago not to make the live/not-live decision a single irreversible step. Sachin Gupta's complaint is that agents skip the lesson. When a prompt change merges, every user gets it at once: "There is no canary, no segment, and no roll back button" (Sachin Gupta).

A feature flag separates deploying code from exposing behaviour. That separation is useful for humans and close to essential for agents, because it converts a rollback — slow, coordinated, often requiring the person who understands the system — into a toggle. It also makes the blast radius a dial rather than a binary: one internal user, then one percent, then everyone.

Gupta would flag more than features. Autonomy itself gets a setting: the agent suggests, or it prepares and a human confirms, or it acts alone. Gupta calls this "the single biggest blast radius dial you own" (Sachin Gupta). The kill switch has to work in seconds without a deployment, and it has to be wired in at design time. A switch added at three in the morning is a hot patch.

Eric Schwartz of Traversal, which sells an AI for diagnosing incidents, draws a ladder for the work that begins once a change is live. At the top, a system diagnoses a fault, puts up the fix and verifies it. At the bottom, people are pulled into a war room, and "level zero is where most companies are today where everything is fully manual" (Eric Schwartz, Traversal). The pressure to climb is this book's argument again. Coding got faster, but the time saved went to troubleshooting, because "People have less understanding of the code that's being pushed into production" (Eric Schwartz, Traversal).

Put the dial and the ladder together and a rule follows. Autonomy is not a property you grant a system once. You raise it a step at a time, and each rung should be earned by evidence from the rung below, which is the operational version of Chapter 6's argument about verification: trust is extended on the strength of checks that have been observed working, not on the strength of a system that has not yet visibly failed.

## What to take from this chapter

The practical content is three questions, and a team can answer them this week.

**What, specifically, tells you a change is live?** Not merged, not green — live. If the answer is an inference from an earlier signal, there is a silent gap exactly where this repository had one.

**Which of your pipeline stages run on implicit triggers?** Every implicit trigger is a dependency that can stop being satisfied without producing an error. Making it explicit costs one line and removes an entire class of silence.

**What could an agent reach from the workspace it already has?** Not what it is supposed to reach. What it could, if it read every file and used what it found.

## What follows

These habits are easiest to adopt in a system you started. Most teams inherit theirs, and have to recover the specification from the code before they can change anything safely.

That is Chapter 9.
