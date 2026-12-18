# Design notes: remotion

These reasons were moved out of code comments on 2026-12-18.

- remotion/remotion.config.ts — The sandbox has google-chrome-stable at a fixed path, so Remotion uses it and downloads no Chromium. `REMOTION_BROWSER_EXECUTABLE` overrides the path. Remotion falls back to its bundled browser if the path does not exist.
- remotion/scripts/render-draft-explainers.mjs — On a Mac, set `REMOTION_BROWSER_EXECUTABLE` to Chrome. Expect about 6 minutes per video. Remotion's defaults (swangle, concurrency above 1) fail there.
- remotion/scripts/render-draft-explainers.mjs:uploadDate — An unchanged cut keeps its first publish date. Only a forced or new render gets the new date.
- remotion/scripts/render-draft-explainers.mjs, remotion/scripts/render-og-cards-draft.mjs — A doc comment in the chapter data may show an example entry. The real entry for a number comes later in the file, so the last match per number wins.
- remotion/scripts/add-music.mjs:tempo — The generated tracks resolve about 30.5 s in. The tempo stretches that point to the end of the video.
- remotion/scripts/check-explainer-specs.mjs — The check fails (exit 1) only on quote problems. Other lines are listed with whether they appear verbatim in the chapter text.
- remotion/src/chapter01/durations.ts, remotion/src/chapter02/durations.ts — Scene frame budgets live in one place. `<Composition durationInFrames>` in Root.tsx and the `<Series.Sequence>` calls then cannot drift apart. Chapter 2 keeps its own pacing and is not forced to match chapter 1.
- remotion/src/draft/spec.ts:ExplainerSpec — Every string comes from the chapter text, except `quote`, which is an evidence anchor's own words (fillers and stutters removed only). The video then says nothing the book and its ledger do not.
- remotion/src/draft/Explainer.tsx:DraftExplainer — Scene components get stable identities through `useMemo`. Without it, the preview remounts every scene on each frame.
- remotion/src/draft/Explainer.tsx — A short turn stays on one line, so it never breaks as "not prompted / in."
- remotion/src/ogcard/chapters.ts — The data duplicates website/src/data/bookChapters.ts (number, title, promise). It is not imported because this is a separate npm project with no dependency on the website build. Keep it in sync by hand.
- remotion/src/ogcard/OgCard.tsx:OgCard — The card is a legible social preview at 1200x630. It is deliberately not the dense whiteboard-style chapter diagram, which turns to noise at thumbnail size.
- remotion/src/theme.ts — Tokens come from the live site (website/src/data/book.ts and Catalogue.tsx dark theme), so the video and the book look like the same object. No new palette is invented for video.
- remotion/src/theme.ts:FPS — Every composition in the series uses one frame rate. Keep it uniform across chapters.
- remotion/src/shared/primitives.tsx — The series wrapper holds the wiring every `ChapterNN.tsx` needs (progress rail over the `<Series>`). It lives here so it cannot drift between chapters.
