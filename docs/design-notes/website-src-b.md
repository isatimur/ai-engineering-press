# Design notes: website/src (data, hooks, lib, pages, routes, CSS)

These reasons were moved out of code comments on 2026-12-18.

## Data

- website/src/data/colophon.ts:FONTS — The list follows the order that index.css declares the fonts. colophon.test.ts reads index.css, so the list cannot drift from the fonts the page uses.
- website/src/data/colophon.ts — Book 2 anchors are all source anchors. Book 3 also anchors claims in artifacts (commits, runs, files). stats.json counts those apart.
- website/src/data/draftBooks.ts:DraftBook — Books 2 and 3 share one set of pages (pages/DraftBook*.tsx). They differ only in this record.
- website/src/data/draftBooks.ts:description — Write each landing description only from the chapters' own promises. Rewrite it when a chapter's promise changes.
- website/src/data/draftBooks.ts:evidence casts — JSON imports widen `kind` to string. build_evidence.py emits only the four ADR-0003 kinds, so the cast is safe.
- website/src/data/draftBooks.ts:colours — bookTheme.test.ts checks every text pair against WCAG AA.
- website/src/data/figurePostcards.ts — A postcard back is a claim in miniature. Every number, quote and source comes from the chapter markdown, figures or Claims Ledger. figurePostcards.test.tsx checks each quote and each `basis` line verbatim.
- website/src/data/figurePostcards.ts:book 1 colours — Book 1 has no accent variable. The house pink is too pale for text, so the accent is that pink deepened to pass WCAG AA.
- website/src/data/geo.ts — The "what is this book" definition lives here once. The visible DefinitionBlock and the FAQPage JSON-LD both read it, so the page text and the schema text cannot drift. Numbers come from stats.json, never by hand.
- website/src/data/library.ts — Two pages show the three books (catalogue and /books). They once carried separate copies, so a book could read "Drafting" on one and "First draft" on the other. LIBRARY defines each book once.
- website/src/data/library.ts:maturity — Maturity derives from chapter counts, so a label cannot disagree with the book.
- website/src/data/library.ts:book 3 scope — The 12 chapters and 133 talks are stated, not derived. They were verified against 99_Meta/third-book-classification.json on 2026-11-16. Re-check them when that classification is re-run.
- website/src/data/library.ts:url — Book 1 and the other two live on different domains. Use an absolute URL, or a relative link opens the wrong site.
- website/src/data/library.ts:status line — An empty track must not print "0 chapters · 0 words". That reads as broken, not early.
- website/src/data/spadeHeroVideos.ts — The hero videos were generated with the OpenArt MCP on 2026-07-14.

## Lib

- website/src/lib/audio.ts — Adapted from isatimur/bookshelf@c2a5909 (audio.ts). ScrollAudioFeedback gives a low-cost paper tick on demand.
- website/src/lib/bookTheme.ts — Each colour pair a page prints text in must pass WCAG AA (4.5:1). bookTheme.test.ts checks it.
- website/src/lib/catalog.ts — The module is read-only. It derives from library.ts, the chapter files and chapterVideos.ts. scripts/gen-catalog.mjs bundles it into public/catalog.json.
- website/src/lib/catalog.ts:catalogue output — The file has no build timestamp on purpose. It is committed, and a date would change it on every build.
- website/src/lib/catalog.ts:watch row — A book with no rendered video is skipped, never faked.
- website/src/lib/diff.ts — An adjacent removed and added block pairs into one `changed` block. The UI can then show an in-place edit.
- website/src/lib/evidenceGraph.ts — Each book gets its own graph cache, so one book's graph never serves another.
- website/src/lib/graphBooks.ts — The module is type-only on purpose. Importing it pulls no book's data into another book's bundle.
- website/src/lib/glossaryMatch.ts — It uses matchAll to avoid stateful regex `lastIndex` bugs across renders.
- website/src/lib/hashText.ts — The djb2 hash is non-cryptographic. Collisions are tolerable because it only keys paragraph highlights.
- website/src/lib/judgeScores.ts:stale chapters — A chapter whose text postdates its scoring run shows its last numbers but stays out of the book-level average.
- website/src/lib/judgeScores.ts:usefulness — `usefulness` stays the honest all-paragraph floor. `usefulness_substantive` drops headings and short connective bridges.
- website/src/lib/judgeScores.ts:judge_prompt_versions — They let a reader tell a score change from a rubric change. Runs before the field existed have none.
- website/src/lib/judgeScores.test.ts — Per chapter, a substantive score can dip below raw. So the test asserts the lift only book-wide, and asserts only the count invariant per chapter.
- website/src/lib/middleware.test.ts — middleware.ts keeps its own copy of the press paths, because it runs at the edge outside the app bundle. The test catches the two lists drifting apart.
- website/src/lib/middleware.test.ts — Preview deployments run on vercel.app hosts and pass everything through. These tests are the only place real-domain routing runs before it ships.
- website/src/lib/pressExplainer.test.ts — The tests hold press-explainer.json to its sources, so the page cannot show a quote or count the ledger lacks.
- website/src/lib/readingProgress.ts and draftProgress.ts — Storage can be unavailable (private mode, SSR). The bookmark is optional, so failures are swallowed.
- website/src/lib/search.ts — Both data sources are already in the bundle, so the index builds in memory on first use. There is no fetch, build step or dependency.
- website/src/lib/search.ts:search — A multi-term query needs every term somewhere in title or body. Title and term hits rank above phrase hits, then per-term frequency.
- website/src/lib/structuredData.ts:itemList — The press list was hand-written for two books and went stale when book 3 shipped. It builds from LIBRARY now.
- website/src/lib/structuredData.ts:imprint — The homepage subject is the publisher, not one Book. The featured book is named through the collection.
- website/src/lib/structuredData.test.ts — An old test pinned the list at length 2 and kept passing after book 3 shipped. Asserting against LIBRARY means a fourth book cannot be left out.
- website/src/lib/structuredData.test.ts — A prefix match must be a whole segment. /bookshelf is not /books.
- website/src/lib/versions.ts — Version prose loads through lazy importers, so it is fetched only when a diff opens and never bloats the initial bundle.
- website/src/lib/homeRoute.test.tsx — aiepress.com serves press.html at "/". The router must pick the same page, or it hydrates book 1's homepage over the press markup.

## Hooks, pages, routes

- website/src/hooks/useEscToCatalogue.ts — Esc returns to the catalogue only when bare, not while typing, and not when an open dialog (the figure lightbox) owns Esc.
- website/src/routes.tsx:"/" — "/" is two pages. On aiepress.com the middleware serves press.html at "/" but the address stays "/". The router must pick the press page there, or it hydrates book 1's homepage over the press markup (React #418). The build has no window and renders book 1.
- website/src/routes.tsx:getStaticPaths — It returns paths relative to the root route ('/'), per vite-react-ssg.
- website/src/routes.tsx:draft books — Books 2 and 3 are not in the top nav, but the Catalogue links to them with a visible card, so the routes are public. Static graph and figures routes come before `:slug` so they are not read as chapter slugs.
- website/src/pages/Books.tsx:cover — Width and height are set on the element, not only in CSS, so the row does not reflow when the image arrives. The 600w WebP is served because the cover renders at 112px.
- website/src/pages/Books.tsx:reversed card — It needs opacity, not an ink colour, to stay legible.
- website/src/pages/Catalogue.tsx — This is book 1's own homepage. The press front door is /press, which aiepress.com serves at "/".
- website/src/pages/Quality.tsx — If a judge rubric changes mid-window, the delta mixes prose change with a moving ruler. Missing judge_prompt_versions reads as "unknown", not "unchanged", so a shift is never hidden.
- website/src/pages/RuChapterDetail.tsx — Every Book 1 chapter ends with a practical checklist: its last `##` section.
- website/src/pages/SecondBookReader.tsx — It does not reuse book 1's FullBookReader. That component is wired to book-1-only infrastructure (opener diagrams, audiobook player, judge scorecards). See programs/second_book_website_wiring.md.
- website/src/pages/ThirdBookReader.tsx — The rail reads evidence-3.json, written by build_evidence.py from claims-3/. The chapter list is generated by website/scripts/sync-third-book.mjs from 99_Meta/third-book-classification.json. It is not hand-maintained.
- website/src/pages/BookExcerpt.tsx — Motion is CSS only, using `animation-timeline: view()`. Browsers without scroll timelines show every figure at rest. An IntersectionObserver drives the counter, and reduced motion gives a plain stack.
- website/src/pages/BookExcerpt.css — A section's cover range is 320svh (220 tall plus 100 viewport). The stage pins at about 31% to 69% of it. The figure arrives just before the pin and leaves just after. Before hydration the hook cannot know the motion preference, so the media query covers first paint.
- website/src/pages/Versions.tsx — The `eslint-disable-line react-hooks/exhaustive-deps` directive stays in code.

## CSS

- website/src/index.css:press-marquee — The track holds four equal copies, so sliding by half its width loops without a seam.
- website/src/index.css:hiw-layer — The markup is the finished state. useReveal sets data-reveal="armed" after hydration to hide the parts, then "in" to play them. Without JS, or with reduced motion, nothing is hidden.
