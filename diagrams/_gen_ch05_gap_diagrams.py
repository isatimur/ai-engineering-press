from _gap_dsl import *

EY = "CHAPTER 5  ·  CONTEXT IS INFRASTRUCTURE"

start_ids_after(9600)


def ch05_fig6():
    e = []
    header(e, EY, "The Misranked Matter Note",
           "The fluent answer cited a public explainer. The governing answer sat in a note nothing told it to prefer.")
    e.append(box(44, 180, 300, 66, ORNG_S, ORNG_F))
    e.append(T("REQUEST", 44, 190, 12, ORNG_S, "center", 300))
    e.append(T("“trace the support for this\nclient's long-standing deduction”", 44, 208, 13, ORNG_T, "center", 300))
    e.append(arr(194, 246, 194, 270, NEU_S))
    e.append(box(44, 272, 300, 74, BLUE_S, BLUE_F))
    e.append(T("FLAT SIMILARITY RANKING", 44, 284, 13, BLUE_S, "center", 300))
    e.append(T("ranks on wording overlap alone —\nno source type · no matter scope", 44, 304, 12, "#1e3a5f", "center", 300))
    e.append(arr(344, 309, 398, 309, NEU_S))

    e.append(box(402, 180, 478, 118, RED_S, RED_F))
    e.append(T("①  RANKED FIRST   ·   looks decisive", 414, 190, 13, RED_T))
    e.append(T("Public explainer   (public web article)", 414, 216, 15, INK))
    e.append(T("wording ≈ matches the query almost perfectly", 414, 244, 12, RED_S))
    e.append(T("✗  wrong jurisdiction · not written for this client", 414, 268, 12, RED_S))

    e.append(T("▲  ranking inverted — the governing note is buried below", 402, 304, 12, RED_S, "center", 478))

    e.append(box(402, 328, 478, 118, GREEN_S, GREEN_F))
    e.append(T("②  RANKED BELOW   ·   nothing marked it authoritative", 414, 338, 13, GREEN_T))
    e.append(T("Matter note — senior attorney", 414, 364, 15, GREEN_T))
    e.append(T("the governing position · this client · this jurisdiction", 414, 392, 12, GREEN_S))
    e.append(T("✓  governing — the system had no way to prefer it", 414, 416, 12, GREEN_S))

    e.append(box(44, 470, 836, 66, GREEN_S, "#f0fdf4", sw=1))
    e.append(T("FIX — type the knowledge topology", 60, 480, 14, GREEN_T))
    e.append(T("source typing (internal precedent > public background)  ·  access boundaries per matter  ·  provenance on every answer",
               60, 504, 13, GREEN_S))
    e.append(box(44, 548, 836, 44, BLUE_F, "#eff6ff", sw=1))
    e.append(T("The remedy is not a smarter model — it's a topology the retrieval can rank by.", 60, 561, 16, BLUE_S))
    e.append(T("— Chapter 5, rendered scene: Hargrove's misranked matter note  (book case, not a corpus quote)",
               44, 604, 12, CITE))
    save("ch05-fig6-misranked-matter-note.excalidraw", e)


def ch05_fig7():
    e = []
    header(e, EY, "90% of the Cost Is Input",
           "The bill is dominated by what you feed the model, not by what it writes back.")
    e.append(box(44, 190, 748, 72, AMBER_S, AMBER_F))
    e.append(T("INPUT   ·   90%", 44, 206, 20, AMBER_T, "center", 748))
    e.append(T("files · search results · context you send in", 44, 238, 12, AMBER_S, "center", 748))
    e.append(box(792, 190, 88, 72, GREEN_S, GREEN_F))
    e.append(T("OUTPUT", 792, 208, 11, GREEN_T, "center", 88))
    e.append(T("10%", 792, 226, 16, GREEN_T, "center", 88))
    e.append(T("token spend per turn — the two are not the same size", 44, 270, 11, GREY))

    e.append(box(44, 300, 520, 118, DARK_S, DARK_F, sw=1))
    e.append(T("index a codebase, retrieve only the relevant slices:", 60, 314, 12.5, "#e2e8f0"))
    e.append(T("  paste whole files          input = 100%", 60, 340, 12.5, "#fca5a5"))
    e.append(T("  index + retrieve slices    input =   6%   (−94%)", 60, 362, 12.5, "#86efac"))
    e.append(T("  best case · one repo · smart agents already save some", 60, 388, 11.5, "#94a3b8"))

    e.append(box(584, 300, 296, 118, NEU_S, "#f8fafc", sw=1))
    e.append(T("“Just use a cheaper model”?", 598, 312, 13, INK))
    e.append(T("Model      ≈ 30% of the bill.", 598, 338, 13, NEU_T))
    e.append(T("What you feed it ≈ 70%.", 598, 360, 13, NEU_T))
    e.append(T("→ model choice is the smaller lever", 598, 388, 12, RED_S))

    e.append(T("“90% of your AI cost is input … only 10% is output.”  — Rajkumar Sakthivel, Tesco · corpus video #792",
               44, 434, 13, CITE))
    e.append(T("exact split varies by workload (output-heavy tasks invert it); the direction is robust.", 44, 458, 11, GREY))
    e.append(box(44, 498, 836, 48, BLUE_F, "#eff6ff", sw=1))
    e.append(T("Fix what you feed the model before you optimize which model.", 60, 513, 17, BLUE_S))
    save("ch05-fig7-cost-is-mostly-input.excalidraw", e)


def ch05_fig8():
    e = []
    header(e, EY, "Context Quality Is Measured Downstream",
           "A clever retrieval trace proves nothing. Only the work improving does.")
    e.append(box(44, 176, 420, 300, GREEN_S, "#f0fdf4", sw=1))
    e.append(T("THE ACCEPTANCE TEST", 60, 188, 14, GREEN_T))
    e.append(T("any context change must make the system…", 60, 212, 12, GREEN_S))
    items = [
        "✓  complete real tasks more accurately",
        "✓  cite better evidence",
        "✓  reduce review burden",
        "✓  waste fewer tokens for the same result",
        "✓  feel trustworthy, not more theatrical",
    ]
    for i, it in enumerate(items):
        e.append(T(it, 60, 244 + i * 44, 14, GREEN_T))

    e.append(T("SCORE THE TWO STAGES SEPARATELY", 490, 188, 13, TITLE))
    e.append(box(490, 214, 390, 70, BLUE_S, BLUE_F, sw=1))
    e.append(T("①  RETRIEVAL  —  recall on the context layer", 504, 226, 13, BLUE_S))
    e.append(T("did the governing passage reach the\nassembled working set at all?", 504, 246, 12, "#1e3a5f"))
    e.append(arr(685, 286, 685, 300, NEU_S))
    e.append(box(490, 302, 390, 62, PURP_S, PURP_F, sw=1))
    e.append(T("②  GENERATION", 504, 312, 13, PURP_T))
    e.append(T("did the model then use it correctly?", 504, 334, 12, PURP_S))
    e.append(box(490, 382, 390, 84, RED_S, RED_F, sw=1))
    e.append(T("Score only the final answer and a", 504, 392, 12, RED_T))
    e.append(T("context-assembly bug looks exactly like", 504, 412, 12, RED_T))
    e.append(T("the model getting dumber — the upgrade", 504, 432, 12, RED_T))
    e.append(T("gets wasted on a retrieval problem.", 504, 452, 12, RED_T))

    e.append(box(44, 498, 836, 48, BLUE_F, "#eff6ff", sw=1))
    e.append(T("Evals tell you if the architecture helps; observability tells you where assembly failed.", 60, 513, 16, BLUE_S))
    e.append(T("— Chapter 5, paired with Chapter 4 (evals + observability); book framing, not a single corpus quote",
               44, 560, 12, CITE))
    save("ch05-fig8-acceptance-test.excalidraw", e)


def ch05_fig9():
    e = []
    header(e, EY, "A Better Model Amplifies Both",
           "Capability raises the return on good context and the cost of bad context.")
    e.append(box(52, 286, 170, 96, PURP_S, PURP_F))
    e.append(T("STRONGER", 52, 308, 17, PURP_T, "center", 170))
    e.append(T("MODEL", 52, 330, 17, PURP_T, "center", 170))
    e.append(T("capability ↑", 52, 356, 12, PURP_S, "center", 170))
    e.append(arr(222, 320, 358, 246, GREEN_S, sw=4))
    e.append(arr(222, 350, 358, 424, RED_S, sw=4))

    e.append(box(360, 196, 500, 104, GREEN_S, GREEN_F))
    e.append(T("GOOD context   →   RETURN ↑", 376, 210, 16, GREEN_T))
    e.append(T("does more with the right evidence, tools and state", 376, 240, 13, GREEN_S))
    e.append(T("the payoff of precise assembly grows", 376, 266, 12, GREEN_S))
    e.append(box(360, 372, 500, 104, RED_S, RED_F))
    e.append(T("BAD context   →   COST ↑", 376, 386, 16, RED_T))
    e.append(T("generates more persuasive nonsense, faster", 376, 416, 13, RED_S))
    e.append(T("the penalty of sloppy assembly grows too", 376, 442, 12, RED_S))

    e.append(box(44, 498, 816, 48, BLUE_F, "#eff6ff", sw=1))
    e.append(T("A better model is a reason to invest MORE in context, not less.", 60, 513, 17, BLUE_S))
    e.append(T("— Chapter 5, the amplification rule (book framing; no single corpus source)", 44, 560, 12, CITE))
    save("ch05-fig9-amplification-rule.excalidraw", e)


if __name__ == "__main__":
    ch05_fig6()
    ch05_fig7()
    ch05_fig8()
    ch05_fig9()
