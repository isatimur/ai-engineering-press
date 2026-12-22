from _gap_dsl import *

start_ids_after(9000)


def ch10_fig4():
    e = []
    header(e, "CHAPTER 10  ·  WHAT ENDURES",
           "Intelligence Has to Be Situated",
           "A model can be brilliant in isolation and still fail as a worker. The environment carries part of the thinking.")

    lx, lw = 44, 400
    e.append(box(lx, 172, lw, 264, RED_S, "#fff5f5", sw=2))
    e.append(T("MODEL ALONE  ·  no prepared environment", lx, 186, 14, RED_T, "center", lw))
    e.append(box(lx + 110, 236, 180, 60, PURP_S, PURP_F))
    e.append(T("the model", lx + 110, 256, 17, PURP_T, "center", 180))
    e.append(T("brilliant in isolation", lx, 306, 12, GREY, "center", lw))
    e.append(T("✗ no repo    ✗ no specs    ✗ no validations\n✗ no memory    ✗ no runtime    ✗ no review",
               lx, 344, 12, RED_S, "center", lw))
    e.append(T("→ eloquent answer, unreliable worker", lx, 400, 13, RED_T, "center", lw))

    e.append(arr(450, 300, 480, 300, ORNG_S, sw=3))
    e.append(T("situate\nit", 444, 262, 12, ORNG_S, "center", 44))

    rx, rw = 486, 440
    e.append(box(rx, 172, rw, 264, GREEN_S, "#f0fdf4", sw=2))
    e.append(T("MODEL + PREPARED ENVIRONMENT", rx, 186, 14, GREEN_T, "center", rw))
    e.append(box(rx + 150, 214, 140, 44, PURP_S, PURP_F))
    e.append(T("the model", rx + 150, 226, 15, PURP_T, "center", 140))
    e.append(T("the environment carries part of the thinking  ↓", rx, 266, 11, GREEN_S, "center", rw))
    chips = ["prepared repo", "specs", "validations", "retrieval",
             "memory", "runtime", "permissions", "review"]
    cw, ch, gap = 98, 30, 8
    x0 = rx + 14
    for i, c in enumerate(chips):
        col, row = i % 4, i // 4
        cx = x0 + col * (cw + gap)
        cy = 286 + row * (ch + 8)
        e.append(box(cx, cy, cw, ch, GREEN_S, GREEN_F, sw=1))
        e.append(T(c, cx, cy + 7, 11, GREEN_T, "center", cw))
    e.append(T("→ intelligence becomes situated → dependable work", rx, 404, 13, GREEN_T, "center", rw))

    by = 456
    e.append(box(44, by, 882, 46, BLUE_F, "#eff6ff", sw=1))
    e.append(T('"Instead of micromanaging, I\'m scaffolding and providing context."  — Eric Hou, Augment Code  ·  corpus video #190',
               64, by + 14, 15, BLUE_S))
    e.append(T("What endures is not prompt cleverness but environment design — weak environments are now punished faster.",
               44, 512, 13, GREY))

    save("ch10-fig4-situated-intelligence.excalidraw", e)


if __name__ == "__main__":
    ch10_fig4()
