# Chapter 2 — Inference Economics


The first book took the model as given and began after the weights froze. Chapter 1 broke that assumption on the training side: the model is increasingly something you build, not something you receive. This chapter breaks it on the other side. Once you have a model — trained, tuned, and ready — you still have to run it. Running it is where the money, the latency, and the hard constraints actually live.

That is the subject of inference economics. Training is a capital cost you pay once. Inference is a recurring cost you pay on every request, for as long as the product lives. It is also where the user waits, where the bill compounds, and where a good model can still fail because the system around it is slow or expensive. The center of the AI business is not the training run. It is the served token.

Alex Atallah built OpenRouter into a marketplace that routes traffic across dozens of model providers, so he watches the whole flow from the middle of it. He states the scale of it plainly: "Inference might be the largest market ever in software." (Alex Atallah, OpenRouter) The whole open-model ecosystem — the serving frameworks, the inference clouds, the on-device runtimes this chapter surveys — exists because serving is where recurring cost and competitive advantage live. If the model is the product, inference is the cost of goods sold.

This chapter runs in two movements. The first is serving performance: how you make a given model fast and cheap — the software layer of engines, compilers, quantization, and on-device runtimes that you control. The second is the compute substrate: the GPUs, networks, data centers, and economics underneath, the floor you cannot move, up to and including geopolitics. Movement A is the frontier you can push. Movement B is the ceiling that pushes back. Together they decide what a trained model can actually do once real users arrive. Chapter 1 fed this one — reinforcement learning produces models you then have to serve. Chapter 3 asks who can afford to build at the frontier. Chapter 4 meets the hardest latency budgets of all, in voice and media.

## Movement A — Serving Performance

### Speed and cost are a system property, not a model property

A model's latency and cost are not printed on the checkpoint. They are set by the system you run it on.

Kyle Kranen ran one of NVIDIA's largest inference deployments — tens of millions of dollars a quarter — and his central point is that the model alone tells you almost nothing about how it will perform in production. "A good model and a good system that takes into account the actual constraints for what you need from your deployment is actually key to the success of both your deployment and the application." (Kyle Kranen, NVIDIA) His example keeps the same 16 GPUs and only runs the two stages of inference on separate ones: "we can achieve up to two times the tokens per second per GPU at a fixed latency, which means that you're now paying two times less for your application." (Kyle Kranen, NVIDIA) The variable that moves is the deployment, not the checkpoint. Kranen frames it as an inference Pareto frontier — the curve trading latency against cost against quality — and the engineering work is knowing where on that curve your application needs to sit, then building the system that puts you there.

Mark Moyou, an NVIDIA architect who works this problem with enterprise clients, gives the same warning from the cost side: LLM inference is not a normal model deployment, and it is not trivial once you have to manage scale, performance, and cost at once (Mark Moyou, NVIDIA). The naive path — take the model, wrap it in a simple server, ship it — leaves most of the performance and most of the savings on the table. Dmytro Dzhulgakov of Fireworks separates two levers. A smaller open model, tuned for a narrow job, can match a large one while running up to ten times faster. Tuning the serving stack is a second gain, on whichever model you choose (Dmytro Dzhulgakov, Fireworks). The lesson under all three is one claim: if you want a model to be fast and cheap, you optimize the system, not just the model.

### The serving stack is the lever

If the system sets the cost, the serving framework is the first thing you reach for.

A serving engine is the software that turns model weights into a running API endpoint — batching requests, managing the key-value cache, and squeezing the hardware. The open ecosystem has matured fast here. Charles Frye of Modal benchmarked the open inference engines, and his framing captures the shift: open-weights models and open-source inference servers have improved together, to the point where running your own is now a real option rather than a compromise (Charles Frye, Modal). SGLang, an open-source serving framework, supports new releases from labs like DeepSeek and Qwen on launch day (SGLang, Baseten). TensorRT-LLM sits at the high-performance end: Baseten's engineers credit it with some of the highest performance possible on GPUs, and warn that the learning curve is steep (TensorRT-LLM, Baseten).

The point is not which framework wins. It is that the framework is now a design decision with a large payoff, and the payoff is open to anyone. Dzhulgakov's whole pitch at Fireworks is productionizing open models — taking a checkpoint anyone can download and serving it faster and cheaper than the naive path allows. The right settings depend on your prompts and your latency target, and by tuning them, he says, "in many cases you can get multiple X improvements." (Dmytro Dzhulgakov, Fireworks) A team that treats serving as an afterthought gives up that multiple on every request. A team that treats it as a lever gets frontier-adjacent economics out of open weights.

### Compilers and generated kernels are automating the expert layer

The deepest performance work used to require a scarce specialist. Increasingly, it is done by search and by models.

A kernel is the low-level code that runs one operation on the GPU. Hand-writing fast kernels is expert work, and experts are rare. Two shifts are removing that bottleneck. The first is search-based compilation: Joe Fioti's Luminal is a deep-learning compiler for CPUs, GPUs, and ASICs that discovers efficient kernels — flash attention among them — automatically, by search rather than by hand (Joe Fioti, Luminal). His theme is radical simplification through search: a far simpler library that gives up nothing on performance, because the compiler finds the fast path. The second shift is generation: Natalie Serrino's Gimlet Labs works on AI-generated kernels that can meaningfully speed up custom code with no human effort at all (Natalie Serrino, Gimlet Labs). The optimization that used to gate a deployment behind a specialist is becoming something a compiler or a model produces on demand.

Portability is the other half of this. Yusuf Olokoba of Muna frames the practical question as one of reach: "How do I use more models in more places without having to rebuild or extend?" (Yusuf Olokoba, Muna) Chris Lattner's MAX at Modular attacks the same seam — real applications span GPU compute, CPU preprocessing, and orchestration, often across different vendors, and the productivity win is a stack that spans them without a rewrite (Chris Lattner, Modular). The direction is consistent: the expert layer of inference optimization is being automated and abstracted, which widens the set of people who can deploy a model well.

### Inference is moving onto the device

For a growing class of models, the cheapest and most private data center is the one already in your pocket.

The hardware crossed a threshold. Adrien Grondin runs Gemma 4 on an iPhone at 40 tokens per second through Apple's MLX framework — a capable open model, on a phone, fast enough to use (Adrien Grondin, Locally AI). Prince Canuma, a core MLX contributor, makes the economic case directly: offload the subscription "completely on device and then all you need to pay is your energy bill." (Prince Canuma, Neywa Labs) He backs it with working demos on consumer Macs — vision, speech, even a million-token context enabled by his own cache-compression work — and with a reason that is not about cost at all. His father went blind in rural Africa, where cloud subscriptions are unaffordable and connectivity is unreliable; for that user, on-device is not a preference but the only option. On-device inference changes who can reach AI, not just what it costs.

The pattern is not confined to Apple silicon. Mozilla's Llamafile, from Stephen Hood and Justine Tunney, makes open models run fast on ordinary consumer CPUs, with the explicit goal of democratizing access (Stephen Hood & Justine Tunney, Llamafile). Microsoft's Foundry Local, presented by Emma Ning, brings the same capability to cross-platform apps through the ONNX Runtime, and her first argument for it is the conference-Wi-Fi problem — cloud AI fails the moment the network does (Emma Ning, Microsoft). A per-month subscription becomes a one-time energy cost. A round trip to a data center becomes a local call. The move from demo to default is underway.

### The tightest budget is real time

Some workloads have no slack. When a human is waiting to hear a reply, every part of the serving stack has to fit inside the pause. Neil Zeghidour of Gradium AI sets the bar by how people talk: "in a human conversation, you need the entire stack of understanding, producing an answer, and pronouncing it to be around 200 milliseconds." (Neil Zeghidour, Gradium AI)

Neil Dwyer of Gabber ran realtime text-to-speech in production. His talk is billed as a way to serve voice at roughly a dollar an hour, and on stage he explains why price matters: some voice platforms cost upwards of $5 an hour, which rules out most consumer apps. His method is open-source models, LoRAs, and careful load balancing. The biggest delay turned out to be in the output itself. The stock voice opened with about 600 milliseconds of silence, and his GPUs spent most of that time generating it. "We could actually just fine-tune the silence away," he says, and latency fell to roughly 100 milliseconds. (Neil Dwyer, Gabber) These realtime economics are the seam where this chapter meets Chapter 4, which takes up voice and media models on their own terms. Here the point is narrower and belongs to inference economics: when the budget is this tight, wasted compute is a delay the caller can hear.

## Movement B — The Compute Substrate

### Underneath the stack is a substrate that sets the ceiling

Every serving trick in Movement A runs on physical hardware, and that hardware sets a ceiling no software can lift.

For years most AI engineers built above an API boundary — the OpenAI call, the Anthropic call — and never touched the metal. Charles Frye argues that boundary is no longer enough: AI's extreme demand for mathematical throughput means engineers now need to understand the GPU underneath — its processors, its memory, its limits — the way every programmer once had to learn a little about hardware (Charles Frye, Modal). The substrate is not a footnote to the serving stack. It is the thing the serving stack is fighting against.

And the substrate is more than chips. Paul Gilbert of Arista Networks describes the full picture as infrastructure that must be built and wired together: "What we do is a plumbing… how you train models, what the infrastructure looks like, and how you do inferencing on the infrastructure." (Paul Gilbert, Arista Networks) Building an AI data center means power, cooling, networking, and the fabric that moves data between GPUs fast enough to keep them busy. That plumbing is now a first-order engineering discipline, because it sets the ceiling the software in Movement A is trying to reach.

### The substrate is contested — in silicon and in geopolitics

Because the substrate sets the ceiling, whoever changes the substrate changes what is possible — which makes it a place of intense competition.

New silicon is one front. Sunny Madra of Groq frames his company's specialized inference chip against a historical marker: "just 25 years ago we crossed the 1 gigahertz speed barrier in microprocessors." (Sunny Madra, Groq) The analogy is deliberate. A step change in raw inference speed does not just make existing products faster; the bet is that it unlocks applications that were impractical at the old speed. Purpose-built inference hardware is a bet that the GPU is not the last word on the substrate.

The other front is national. Dylan Patel of SemiAnalysis argues that the infrastructure behind AI — chips, data centers, power, supply chains — has become an arena for geopolitical competition, with China, the United States, and the Middle East each maneuvering. His sharpest example, from 2025, is Huawei. The company was under sanctions, yet through an intermediary "they were still able to actually access TSMC to manufacture these chips." (Dylan Patel, SemiAnalysis) This is where inference economics stops being a purely technical discipline. The cost and availability of the substrate now depend on trade policy, fabrication capacity, and national strategy. The ceiling on what any serving stack can do is, in part, a political variable — a strange and important thing to have to say about the cost of running a model.

### Trust is becoming a first-class inference requirement

For a large class of buyers, a model is unusable until they can run it on sensitive data without surrendering the data or the result. That is an inference problem, and it has become a product category.

Mike Bursell names the blocker directly: "AI is transforming everything. Healthcare, finance, automation, digital marketing. But one thing holds it back, and that's trust. How do you run models on sensitive data without handing it over?" (Mike Bursell) His answer is confidential computing — running inference inside a hardware-protected environment so the data stays private even from the operator of the machine. The demand is real, because the alternative — shipping regulated data to someone else's GPU — is a non-starter for the industries with the most to spend.

Sahil Yadav and Hariharan Ganesan of Telemetrak reach trust from the enterprise side, after a decade deploying AI in healthcare, industrial IoT, and telecom. Their recurring question is the one a CIO actually asks: can we trust the model's decisions when they drive mission-critical outcomes and the bottom line? (Yadav & Ganesan, Telemetrak) Between the two talks, trust splits into two requirements inference must now meet: confidentiality — the data is safe — and reliability — the decision can be relied upon. Neither is a property of the model in isolation. Both are properties of how and where it is served. Trust has moved from an afterthought to a design input, alongside speed and cost.

## Inference is the discipline, not the afterthought

Put the two movements together and the chapter's claim is simple. A model's cost and speed profile is a design input as fundamental as its accuracy. You set that profile in the serving stack — the engines, compilers, quantization, and on-device runtimes of Movement A — and you set it against a substrate you do not fully control — the GPUs, networks, power, and politics of Movement B.

This is why inference, not training, is the discipline most AI engineers will spend their careers inside. Most engineers will never run a pre-training job. Nearly all of them will serve a model, and the moment they do, they inherit the whole problem: the Pareto frontier, the framework, the kernel, the device, the chip, the data center, the trust boundary. Atallah said only that inference *might* be the largest market ever in software, and this book has no independent measure of it. If it is, that is because inference is the part of AI that never stops charging — and the part where good engineering compounds on every request. The next chapter turns to who can afford to build at the frontier of that market at all.
