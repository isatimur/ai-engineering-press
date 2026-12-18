# Design notes: website/src (components, context, data, EvidenceRail)

These reasons were moved out of code comments on 2026-12-18.

- website/src/components/chapter/AssessmentCta.tsx — The call to action is a component, not chapter markdown. This keeps the source-anchored prose, llms.txt and read exports free of marketing copy.
- website/src/components/chapter/ChapterArticle.tsx:allowFigure — The practical checklist is the chapter's last section, so one split point is enough. Figures match headings by occurrence order. A chapter whose figure count equals its heading count would otherwise drop a full illustration into the checklist callout.
- website/src/components/chapter/SecondBookArticle.tsx — It does not reuse ChapterArticle. ChapterArticle reads book 1 only lookups (evidence.json, the diagram manifest) keyed by chapter number. Books 2 and 3 reuse the "01".."NN" numbers, so reuse would render book 1 claim markers and diagrams on their pages.
- website/src/components/chapter/FigureFlip.css — The `.pc--reduced` class comes from usePrefersReducedMotion. The media query covers the first paint, before that hook runs.
- website/src/components/Book3D.tsx — On touch screens the first tap opens the cover and the second follows the link. A reader sees inside before leaving the page.
- website/src/components/PressShelf.tsx — Cover images carry width and height so the row cannot reflow when they load. Links are absolute because they leave this site.
- website/src/components/Seo.tsx — The twitter:card is always summary_large_image. Twitter/X needs a hosted player iframe for a player card, which this site lacks, and an mp4 link renders nothing.
- website/src/components/text/InlineText.tsx — Only http(s), site-internal and fragment hrefs become links. Any other scheme (javascript:, data:) renders as plain text, so chapter markdown cannot inject a script link.
- website/src/components/chapter/FullBookReader.tsx:computeActive — A figure switches when its anchor passes 35% of the viewport height. The anchors are zero-height markers that ChapterArticle puts before each heading that owns a figure.
- website/src/components/JsonLd.tsx — Every "<" is escaped to its unicode form so no string field can close the script tag early.
- website/src/components/press/useReveal.ts — The server HTML is the finished state, so crawlers, no-JS readers and reduced-motion readers see every layer. The hook sets a DOM attribute, not React state, so the first client render matches the server render.
- website/src/components/press/TitleMarquee.tsx:LOOP_SECONDS — Keep it in step with `.press-marquee-track` in index.css.
- website/src/components/draft/DraftBookIndexLinks.tsx — The bookmark is read after mount, so prerendered HTML never depends on one reader's storage. There is no Subscribe row because the site has no subscribe path.
- website/src/context/AudiobookContext.tsx — Refs hold current values because the audio event handlers mount once. The audio element is created on the client only, never during SSG.
- website/src/data/book.ts — One build serves two sites: book 1 at its own domain, the press and books 2 and 3 at aiepress.com. vercel.json routes each host. The press path list must stay in step with vercel.json.
- website/src/data/bookChapters.test.ts — The book-3 check passes vacuously while the track is empty. Keep it. It fires when someone registers a chapter without syncing its content, as nearly happened with book 2 Chapter 8.
- website/src/data/bookChaptersTwo.ts, bookChaptersThree.ts — Each book keeps its own chapter array, so book 1 `chapters.length` assumptions (gen-llms.mjs, readingStats.ts) stay true.
- website/src/data/bookChaptersTwo.ts, bookChaptersThree.ts:chapters — scripts/gen-sitemap.mjs parses the file with /number: '(\d+)',\s*slug: '([^']+)'/g. Keep `number` first, then `slug`, each in single quotes. Never import a content file that does not exist yet, or the build fails. Add a chapter by writing it in public/drafting-N/, running the sync script, then adding the import and entry.
- website/src/data/bookChaptersTwo.ts, bookChaptersThree.ts — The public title is interim and unconfirmed. It matches the reader page h1 so both agree. A retitle means a new cover.
- website/src/data/bookChaptersTwo.ts, bookChaptersThree.ts:subtitle — scripts/compose-cover.sh reads the cover subtitle from here, so the printed words have a checkable source and the cover and page cannot drift apart.
- website/src/data/bookChaptersThree.ts:title — The title comes from the working title in docs/superpowers/specs/2026-11-15-third-book-design.md. "Book Three (Foundations)" named the build track, not the book, and showed on the public /books page.
- website/src/data/bookFigures.ts — Figures for books 2 and 3 are kept apart from book 1 lib/manifest.ts, because every book numbers chapters "01".."NN". Inline figures are placed by section heading, not position, so a figure stays with its section when sections move.
- website/src/data/bookFigures.test.tsx — The checks run against committed files because scripts/sync-figures-lib.mjs skips in CI.
- website/src/data/chapterVideos.ts:draftVideos — draftVideos.json is written by remotion `npm run render:explainers:draft` from remotion/src/draft/specs/. Edit the specs, not the JSON.
- website/src/EvidenceRail.tsx:evidenceData — "Open in graph" links go to /read/graph, which knows only book 1 chapters. A caller that passes custom evidenceData should also pass showGraphLink={false}.
