# Design notes: SEO, GEO and the Russian edition

These reasons were moved out of code comments on 2026-12-18.

- middleware.ts (repo root) — Vercel runs Routing Middleware only from the project's Root Directory. This project has none set, so Vercel builds from the repo root (see vercel.json) and never ran website/middleware.ts. Before this file existed, aiepress.com served book 1's homepage, robots.txt and sitemap, and no cross-domain redirect ran. The routing logic and its tests stay in website/; website/src/lib/middleware.test.ts checks that the root file re-exports it.
- website/src/components/Seo.tsx:hreflangLinks — Each language version gets an hreflang link, plus x-default. English is the original edition, so x-default points at it.
- website/src/pages/RuChapterDetail.tsx — /ru/read sets no hreflang. Its English twin, /read, is noindex, and hreflang must not point at a page search engines are told to drop.
- website/src/pages/RuChapterDetail.tsx:ruChapterTitleTag — Search results cut titles near 60 characters. A long chapter title drops the book suffix instead of being cut mid-word.
- website/src/data/geo.ts:chapterMetaDescription — The description is the chapter's promise, then the book it belongs to. The promise alone runs 60–80 characters, half of what a search snippet shows.
- website/src/lib/structuredData.ts:conceptJsonLd — The DefinedTerm description is the summary printed under the page's H1, so the schema says what the page says. The same rule holds for all SEO metadata here: every value comes from data the page already shows.
- website/src/lib/catalog.ts:pressLlmsTxt — aiepress.com's llms.txt is built from the catalogue, so it cannot drift from catalog.json or the press homepage. Book 1's own llms.txt, with the full text, stays on fromcopilottocolleague.com. scripts/gen-catalog.mjs writes it to public/llms-press.txt, and the middleware serves it as /llms.txt on aiepress.com.
- website/src/lib/catalog.ts:buildCatalog — catalog.json carries no build timestamp. The file is committed, and a date would change it on every build.
