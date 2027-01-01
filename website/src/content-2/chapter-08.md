# Chapter 8 — What the Edges Teach


Jediah Katz builds agent harnesses, the code and instructions that wrap a model and turn it into an agent. At Cursor, much of that work became deleting. The team had added guardrails to cover gaps in the model's ability. One was a second, small model whose only job was to apply edits to a file. Smarter models did not need the help, so the guardrails came out.

Then came Grokbot, an agent that does office work as well as code. It emails your colleagues and books your travel. The guardrails came back: "we've actually found ourselves putting back a lot of these things, adding new prompting, adding new guardrails" (Jediah Katz, SpaceXAI). The work was full of new tasks, Katz explains, "that the models have not nailed yet."

The models had improved, and the rules still moved in both directions.

Book 1 described constrained delegation: give an agent clear intent, limited authority and a review where it matters. A fair question has followed that idea ever since. Are those limits temporary? Will a good enough model make them unnecessary?

Some of them, yes. This chapter is about telling which. The answer I take from both halves of this book is short. **A better model lets you delete the rules that made up for a weak one. It does not let you delete the rules about who answers for the result.**

## The rules you can delete

Eugene Yan uses models to find security holes in source code. With each big step in model quality, the instructions shrink: "I actually have to cut my prompt size by maybe about 50%" (Eugene Yan, Anthropic). An older model had to be told which classes of vulnerability to look for. A newer one can be told to look "for where untrusted data hits the trust boundary," and it works out the rest.

Philipp Schmid measured the same effect in tools. Schmid ran about 350 tasks through four harnesses. Two gave the model little more than a command line. The other two came with dedicated tools for working with files. The scores looked much the same. The bill did not: on the simpler setup, tasks were "almost 2x cheaper compared to more complex, more tools, agent harnesses" (Philipp Schmid, Google DeepMind). Schmid ran each task once, so treat the ratio as a hint. The direction matches what the other two found: "when models get better, they roughly need less tools."

The rules that went away have something in common. Each one told the model *how* to do the job: which bug to look for, which tool to use, how to apply an edit. A rule like that is a patch. Once the model can manage without it, the patch only costs money, and an accuracy score will not show you the waste.

So test your patches. When you change models, switch one off and run the fifty cases you collected in Chapter 3. Compare quality and cost. If nothing gets worse, leave it off.

Two cautions. All three speakers build models or agents for a living, and most of their evidence is about code, where a mistake is cheap to catch. Grokbot shows what can happen when an agent leaves that ground. Keep the rules you delete somewhere you can find them.

## Capability consolidates; accountability does not

Part I of this book showed capability gathering into fewer, larger models. Netflix is one example. It wants a single foundation model behind all its recommendations, because "by integrating the foundation model into all systems we can create high leverage" (Yesu Feng, Netflix).

Part II kept finding something that did not gather. At the *New York Times*, two people who work on the games drew a line: "Our puzzles are made by people. They're not made by AI." They added that "it'll always be true" (Quoraishee & Song, NYT). They were not predicting what models will be able to do. They were making a promise about who makes the puzzle, and a better model is no reason to break it.

Where the stakes are higher, that promise becomes a liability. Ian Livingstone thinks existing law already covers agents: "if I employ an agent to do some action, who is liable if that action causes damage, right? It is the person who employs it" (Ian Livingstone, Keycard). That can be a person or a company. Livingstone runs a business that sells access control for agents, and a remark on a panel is not legal advice. Ask your own lawyer. But do not plan on answering "the model did it."

Michele Grant, who has spent more than a decade running company mergers, turns this into one page of paper. For every decision in a process, the page names the role allowed to make it, the evidence that role needs, and where a hard case goes next. The agent prepares the analysis and stops there. "The person who makes the decision owns the consequence" (Michele Grant, Leading at Scale). Grant sees one good reason to delay a launch: "a decision with no assigned owner."

The medical teams in Chapter 6 already work this way. Dan Mason's telemedicine agent passes unusual cases to a physician's assistant and tells patients with a real emergency to "call 911, go to your doctor" (Dan Mason). When Anterior's system is unsure of a case, it can hand it to a clinician on call. At Ensemble Health, a clinical expert has to "make the final decision" on each appeal letter before it goes out (Nathan Wan, Ensemble Health).

A better model will make those handovers rarer. Somebody still has to be there to receive them.

## A person in the loop is not enough

It is tempting to stop here: put a person at the end and call the system safe. Duolingo tested that idea on itself.

Its English test counts toward university admissions and visas, so trained reviewers check the exam videos for cheating. An AI model points them to suspicious moments. The team took old sessions with no cheating in them, added false AI warnings, and slipped them into the reviewers' normal work. These reviewers score above 90% on their accuracy checks. Even so, "they actually accepted 50% of these fake signals" (Angel Ortmann Lee, Duolingo). No real test taker was affected. But half the time, a skilled person had agreed with a machine that was wrong.

The fix was a change of wording. The new guidelines said two things: the AI signal is only a first alert, and reviewers "must find independent evidence in the video footage before upholding a flag." Rejections of the fake warnings rose from 50% to 71%. The model and the people had stayed the same.

Taking the person out is no answer either. In one study, researchers put known security holes back into real projects and described the change as harmless. They refined the wording against their own copy of the reviewer, and 32 of 33 attacks got past two popular AI review tools (Alexopoulos and colleagues, 2026). An attacker can practise until the trick works. The reviewer gets one chance.

So a name on a page is where accountability starts. The person behind the name also needs three things:

- **Their own evidence.** Show them the case, and make them point to what convinced them. If all they see is the model's verdict, all they can do is agree with it.
- **The power to say no.** Grant asks for someone with "the authority to override or reverse it" and a switch that stops the agent.
- **A test of their own.** Slip a known wrong answer into their queue now and then, as Duolingo did. You test the model. Test the review too.

## What you can measure is what you can delegate

Between the rules you delete and the rules you keep, there is a third kind. These hold work back because nobody can yet tell whether the agent does it well. They can loosen, but the model's release notes will not tell you when. Your own measurements will.

Both halves of this book come back to that point. In Part I, a model learns by reinforcement only where you can compute a reward. In Part II, Anterior scores each medical case with a method that means "you evaluate before you know the true outcome" (Christopher Lovejoy, Anterior), and the score decides which cases a person should see. And at SonderMind, the standard itself comes from a person: "our system isn't deciding what correct is in a clinical edge case like this one. A licensed professional is" (Reed & Revere, SonderMind). If you cannot say what good looks like, you cannot train toward it, and you cannot hand it over.

Once you can measure the work, open it one lane at a time. Itamar Friedman suggests sorting code changes by risk: how much damage a change could do, how far it reaches, and how hard it is to understand. Low-risk changes merge without a person, "even if it's just 30%" (Itamar Friedman, Qodo). Medium-risk changes get a human reviewer. For high-risk ones, a person looks at the plan as well as the code. Qodo sells a tool that does this sorting, but you can start with a label and a list.

Grant moves an agent through four stages. It runs beside the analysts, then drafts while they check every line. Next, they check the flagged items and a random sample. In the last stage they see only the exceptions. The last one needs the most care, because nobody is looking at what the agent failed to flag. Grant's warning belongs on every dashboard: "A falling override rate does not automatically mean the agent is getting smarter. It can also mean the depth of review has slipped." Random samples tell you which it is.

The lane can also close. A new model or a changed data source means the old evidence no longer covers the system you are running. Check again before you give the freedom back.

## What the edges teach

Here is the exercise I would leave you with. Take one agent you run, and write down every rule around it: the prompt instructions, the tool limits, the approval steps, the things it may never do. Then sort them.

1. **Does the rule tell the model how to do the job?** Test without it at each model change. Delete it when nothing gets worse.
2. **Does the rule say who answers?** Keep it, however good the model gets. Check that the person is real, has the power to stop the agent, and sees evidence of their own.
3. **Does the rule hold back work you cannot yet check?** Keep it for now, and build the check. Then open the lowest-risk lane and keep taking samples.

Imagine a support agent with three rules. *Look up the order before you answer* tells it how to work, so test whether it still needs telling. *Refunds above $200 go to Maria* says who answers, so it stays. *Never say a product is safe for someone with an allergy* holds back work you cannot check today. It stays until you can, and even then somebody has to answer for the reply.

Some rules will fit two groups. Treat them as the stricter one. Some will fit none, and nobody will remember who added them. Test those like the first kind.

This is what the two halves of the book have in common. Part I showed that a model is something you can shape: you can train it, serve it and replace it. That makes its behavior your responsibility. Part II went to places where being wrong hurts someone, and found that a better model does not take the responsibility back.

Models will go on improving. Each time they do, your list of rules should get shorter. Read what is left on it. If you have sorted well, most of those lines will have a person's name on them.

If one of them should have a name and does not, start there.
