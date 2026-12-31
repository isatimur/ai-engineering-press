# Chapter 3 — Building Frontier Models

The model you build on will be retired one day, and you will not be asked.

Sarah Sachs leads the AI teams at Notion and negotiates the company's AI contracts. Two upgrades from that job will sound familiar to anyone paying the bill. In the first, a reasoning model improves and its price per token stays the same, but "it uses three times as many output tokens". In the second, the new version costs "40% more than its predecessor, which is being deprecated in the next four months". Neither is a thought experiment. "These are real scenarios that we face at notion," Sachs says, "common pretty much monthly now." (Sarah Sachs, Notion) Your revenue does not grow by 40% in the same four months.

The releases come from many directions at once. Reviewing the first half of 2025, Simon Willison "counted 30 significant model releases in the past six months" (Simon Willison). That is more than one a week, and it counts only the ones that anyone working in the field should know about.

Chapter 1 covered how a model is trained, and Chapter 2 how it is served. This chapter is about the labs that build them: how they choose what to work on, why some of them give the result away, and which tests they aim at. Few readers will train a frontier model. Everyone who builds on one lives with those choices. So each section ends with a decision that is yours: how to read a release, when to run open weights, what to measure, and how to stay able to leave.

## Frontier progress is bottleneck-hunting

A lab does not improve everything at once. It looks for the one weakness that holds its best system back, and works on that.

Raia Hadsell, VP of Research at Google DeepMind, puts the habit in two short sentences: "we look for root nodes. You know we're not going to waste time on the leaves." Jack Rae, the tech lead for thinking in Gemini, tells the history of the field the same way: "progress has really been marked by identifying key bottlenecks towards intelligence and then solving them." (Jack Rae, Google DeepMind) Both speakers work at one lab, so treat this as a good description of DeepMind, and only a likely one of the others.

Meta's FAIR lab shows what such a choice looks like from close up. Its researchers wanted models that reason and plan, and they had to pick a place to begin. "And we start with code because it's an interesting sandbox in which to think about reasoning," says Jacob Kahn. Code has rules, and it runs. A model can be trained to predict what a program does when it executes, and then be checked against what the program did. Whether reasoning learned there carries over to problems without a compiler is FAIR's bet, and it is still open.

This gives you a way to read a release. A new model is usually a fix for a specific weakness, so the average score on the launch page tells you little. Ask two questions instead. Which bottleneck did the lab go after? And is it the one that hurts your product? If your system fails because it retrieves the wrong contract, a model that plans better will plan carefully around the wrong contract. If it fails in the ninth step of a long task, the same release may be worth a week of your time.

## Whether progress has stalled is still disputed

Every year brings a round of claims that the models have hit a wall. The people closest to the question disagree, and the date on each argument matters.

Dylan Patel of SemiAnalysis made the case for patience around the middle of 2024. The "models that we're using today are largely the same as the models that were trained in 2022," Patel said: same generation of design, often smaller, trained for longer. On that reading the plateau was a gap between runs. The very large model had not come out yet, "but we will soon" see it (Dylan Patel, SemiAnalysis).

Two years later, Sara Hooker of Adaption argues that the big one is not coming. "I'm saying we are probably at the ceiling of size," Hooker says, and what is left is "what you innovate within that" (Sara Hooker, Adaption). Daniel Han of Unsloth reaches a similar place from the training side: scaling intelligence by adding parameters "probably has plateaued most likely", which is why the effort has moved to reasoning (Daniel Han, Unsloth). Neither says that models have stopped improving. They say that size has stopped being the way.

You do not need to settle this to plan well. If Patel is right, a larger model may arrive one day, at a price and date you do not control. If Hooker and Han are right, the gains will come from post-training and from thinking longer, which show up on your bill as extra output tokens. Under both, waiting for the next model is a poor plan. Ship something that earns its keep on the model you have today, and treat the next one as a bonus.

## When open weights are worth it

For years the industry assumed that the best models would stay closed and that open weights would follow a generation or two behind. DeepSeek-R1 broke that assumption in public. Meta had already reported parity with GPT-4 for Llama 3.1 405B in July 2024, but R1 is the release that made the news. Eugene Cheah of Featherless calls it "the first open source model to catch up and surpass" GPT-4, proof that "you do not need a billion dollars to compete" with the big labs. Others now make claims of their own; Olive Song says of MiniMax's M2, "I think we're on the top of the open source models." (Olive Song, MiniMax) These are vendors grading their own work. What they show is that the gap is small enough to argue about.

A small gap does not mean you should switch. In Barr Yaron's 2026 survey of AI engineers, 94% ran closed models in production and 45% ran open ones, and more than nine in ten of that second group ran both. "Open weights augment but they don't replace." (Barr Yaron, Amplify) The useful question is which part of your work belongs on them.

Amir Haghighat, CTO of Baseten, has watched large companies make that decision. Baseten runs models for other companies and gains when they leave closed APIs, so weigh this account with that in mind. It makes the list of bad reasons more interesting. Vendor lock-in "is not something that I hear about", Haghighat says, because the big providers are similar enough that a team can move with some prompt tuning and a fresh round of evals. Compliance, privacy and security are "also not problems" for these buyers, because the cloud providers already run closed models inside a customer's own network (Amir Haghighat, Baseten).

What does push companies out is narrower:

- **Quality on one task.** None of these companies expects to beat a frontier lab at general intelligence. But a couple of big health plans held years of labelled medical documents, and for pulling procedure and diagnosis codes out of them "the frontier models are not necessarily the right tool".
- **Latency.** Shared APIs are "optimized for high throughput and high QPS at the expense of latency". A voice agent feels that at once.
- **Cost per action.** Falling token prices were supposed to solve cost. Then agents arrived, and "every single user action can result in literally 50 inference calls".
- **Difference.** Executives have started to ask what happens when they and their competitors all call the same models: "what is our advantage"?

If none of the four describes you, stay on the API. If one does, move that one workload and leave the rest where it is.

Then price the move honestly. The popular recipe is an open model, a serving engine and some GPUs. "I know for a fact that this is not true," Haghighat says of the idea that this adds up to production. That setup does not guarantee "more than two nines". Two nines allows more than seven hours of downtime a month. Four nines, the level Haghighat sets for critical work, allows about four minutes. The distance between those numbers is failover, cold starts, crash recovery and people on call. Chapter 2 covers the serving side. The point here is that the weights are free and the service is not.

## Open source is a strategy, not charity

If your product will stand on someone's free model, it helps to know why it is free.

Mistral says it plainly. Devendra Chaplot describes open source as something that goes "hand inand with profit", and lists the returns. The first is reach: it "serves as a very good branding and marketing tool for us". The second is a funnel: "if people try out our open source models and they really like it they come to us for an upgrade to propriety models and uh they pay for the upgrade." (Devendra Chaplot, Mistral AI) Alibaba's Qwen team values something else, the work that comes back: "the developers can give us some feedbacks to help us uh improve our models." (Junyang Lin, Alibaba Qwen) At Google, Omar Sanseviero says Gemma is "more about enabling the ecosystem to build on top of it" (Omar Sanseviero, Google DeepMind), and Kathleen Kenealy describes the aim as "building something to empower and accelerate the amazing work being done by the open source community" (Kathleen Kenealy, Google DeepMind).

None of these motives is a problem. Each one tells you what might change. A model that exists as a funnel may stop at the size where the paid product begins. A model that exists to grow an ecosystem will be looked after for as long as the ecosystem matters to its owner. The weights you have downloaded stay yours; the next version, and the terms it comes with, do not.

So read the licence before you read the benchmark. Cheah gives a case where the licence decided the outcome. Mistral's Nemo spread quickly through companies, and one reason was that it came "without the Llama license restriction that many Enterprise lawyers were rather uncomfortable about" (Eugene Cheah, Featherless). There the lawyers shaped the choice as much as any test score did. Have that conversation in the first week.

## Benchmarks are how the field steers itself

A public benchmark looks like a scoreboard. It works more like a steering wheel, because labs train toward the tests that people watch.

Alex Duffy of Every describes the life of a benchmark as a meme. One person has an idea of what to measure. It spreads, the labs "train on it or test on it until it eventually becomes saturated", and the field moves on to the next. Duffy sees an opening in that: "the people that can build benchmarks are going to shape the future." (Alex Duffy, Every) For a lab, that is influence over a generation of models. For you, it is a warning about the numbers on the launch page. By the time everyone quotes a test, the labs have been aiming at it for a while.

Willison's answer was a home-made test. "I'm kind of beginning to lose trust in the leaderboards as well," Willison says, and leans instead on a small benchmark that "started as a joke and has actually turned into something that I I rely on quite a lot" (Simon Willison). It asks each new model to draw a pelican riding a bicycle, in code, with no image tools. A cheap model then judged 500 pairs of drawings to rank them all. The judging cost 18 cents.

Your version should be duller and closer to home. Take fifty real cases from your product, including the ones that went wrong, and write down what a good answer looks like for each. That is enough to show a big change, for better or worse, on the afternoon of a release. It will not show a gain of a few points; for that you need several hundred cases. It also has a property no public test can keep: nobody is training on it.

Teams know they need this, and it is still where they struggle. In both the 2025 and 2026 editions of Yaron's survey, evaluation came out as the most painful part of the work, though in 2026 "by a very thin margin" (Barr Yaron, Amplify). If you do one thing after this chapter, build the fifty cases. Every other decision here depends on them.

## Build to switch

Set two facts beside each other. Labs ship something significant every week. And the model inside a finished product hardly ever changes. Cheah, whose company serves thousands of open models, finds production models "a lot more sticky as most people think": in enterprises they are often not "changed for quarters or or even years at a time". Alex Atallah sees the same at OpenRouter, where changing models takes almost no work. Even there, "It's not the case that people just hop from model to model." (Alex Atallah, OpenRouter)

Some of that is good sense. A model that works, with prompts tuned to it and results you trust, is worth keeping. The danger is a model you keep because nobody knows what would break. That is also how lock-in returns. Haghighat does not hear about it from buyers, while Sachs plans around it. The two are closer than they sound. Changing the API is easy, as Haghighat says. What traps a team is having no quick way to prove that the replacement is good enough.

Notion's answer is to make moving ordinary. Users can choose a model, but an automatic setting chooses for them, and it "handles about 75% of our traffic" (Sarah Sachs, Notion). Sachs judges the options by "the cost per capability per second, not just the tokens", measured over a whole task, because the cheapest single call may not give the cheapest result. On large commitments in return for lower prices, Sachs is blunt: "I don't think the discount is ever worth the loss in optionality." Notion sells this freedom to its own customers, so it has a reason to praise it. The arithmetic behind it holds for smaller companies too.

Open weights help even if you never run them. Sachs is careful here. "I'm not trying to make a case that open weight is the best model out there," Sachs says. The case is about time: if today's models are good enough for a task, "then in six months, they're probably covered by open weight." That is a forecast with "probably" in it. But an alternative you have already tested gives you something to say when the price goes up by 40%.

## Practical checklist

- **Collect fifty real cases.** Include the failures, and write down what a good answer is. Run them on every model you consider.
- **Name your bottleneck.** Write one sentence on what limits your product today. When a model ships, ask whether it touches that sentence. If it does not, skip the release.
- **Compare the cost of a finished task.** Count every call, retry and output token. An upgrade at the same price per token can still triple the bill.
- **Find every retirement date.** List the models you depend on and when each one goes away. Any that has no tested replacement is this month's work.
- **Move to open weights one workload at a time.** Name the reason first: quality on a task, latency, cost per action, or difference. Then add the cost of keeping the service up.
- **Read the licence and the motive.** Have a lawyer look before the prototype becomes a product, and ask what the lab gains by giving the model away.

So far this has been a story about text and code. The same labs are now moving into speech, images, driving and robots, and what they learned about language is going with them. Chapter 4 follows them there.
