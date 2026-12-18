# Design: Chinese and Hindi editions of Book 1

Status: agreed 2026-12-18, not started.

## Decisions

- **Languages, in order:** Simplified Chinese (`zh-Hans`), then Hindi (`hi`). Traditional Chinese (`zh-Hant`) can follow later.
- **Scope:** Book 1 only, as with the Russian edition. Books 2 and 3 are still changing.
- **Translation:** an LLM translates. Each page says "machine translation" until a native speaker reviews it, and the label is removed per chapter after review.
- **Hosting:** global, as today. No China-specific hosting. Baidu ignores hreflang; that is accepted.

## Why a refactor comes first

The Russian edition is wired by hand: `bookChaptersRu.ts`, `RuChapterDetail.tsx`, `seoRu.test.ts`, Russian-only JSON-LD in `structuredData.ts`, `ru` branches in `Seo.tsx`, `LangSwitch.tsx`, `routes.tsx`, `gen-sitemap.mjs`, `gen-llms.mjs` and `sync-diagrams.mjs`. Copying that for two more languages would mean three parallel copies of every page and generator.

## Plan

1. **Language registry, no new content (one PR).**
   - One registry of editions: code, hreflang, edition title, content folder, reader path, and whether the translation has been reviewed.
   - `/:lang/read` and `/:lang/read/:slug` routes; one chapter page and one reader that take the language.
   - hreflang, JSON-LD, `LangSwitch`, the sitemap and `llms.txt` all read the registry.
   - Proof: Russian pages render the same HTML as before (compare the built `dist/ru/` before and after), and the existing Russian tests pass unchanged.
2. **Glossary.** Fix the Chinese and Hindi terms for the canonical vocabulary in `CONTEXT.md` (Claim, Support level, Source Anchor) and the book's recurring terms (agent, harness, eval) before translating any chapter.
3. **Chinese edition.** Ten chapters in `website/src/content/zh/`, figures translated as #149 and #153 did for Russian, a CJK web font loaded only on `/zh` pages.
4. **Hindi edition.** The same steps, with a Devanagari font.

## Translation gate

The prose gate reads English only. Each translated chapter must pass a new check against its English source:
- the same headings, in order;
- the same figure markers and claim links;
- every glossary term rendered with its fixed translation.

Include a negative control: a chapter with a dropped heading and a wrong term must fail.
