import { Fragment } from 'react';
import type { ChapterWithText } from '../../data/bookChapters';
import { MarkdownBlock } from '../text/MarkdownBlock';
import { InlineIllustration } from './InlineIllustration';
import { type PlacedFigure, normaliseHeading, stripWikilinks } from '../../data/bookFigures';

export const SecondBookArticle = ({
  chapter,
  figures = [],
}: {
  chapter: ChapterWithText;
  figures?: PlacedFigure[];
}) => {
  const chapterNo = parseInt(chapter.number, 10);
  let figureCount = 0;
  const rawBlocks = chapter.content
    .split(/\n{2,}/)
    .map((b) => b.trim())
    .filter(Boolean);

  const blocks =
    rawBlocks[0]?.startsWith('# ') && !rawBlocks[0].startsWith('## ')
      ? rawBlocks.slice(1)
      : rawBlocks;

  return (
    <div className="book-reader-prose">
      <div className="mb-12 border-b border-[var(--color-border)] pb-8 font-mono text-[10px] uppercase tracking-[0.15em] text-[var(--color-ink-muted)]">
        <span>CHAPTER {chapter.number}</span>
        <span className="mx-3">/</span>
        <span>{chapter.wordCount.toLocaleString('en-US')} words</span>
        <span className="mx-3">/</span>
        <span>{chapter.status}</span>
      </div>
      {blocks.map((block, index) => {
        const heading = /^#{2,3} /.test(block) ? normaliseHeading(block) : null;
        const fig = heading ? figures.find((f) => f.sectionHeading === heading) : undefined;
        if (fig) figureCount += 1;
        return (
          <Fragment key={`${chapter.number}-${index}`}>
            <MarkdownBlock block={stripWikilinks(block)} />
            {fig && (
              <InlineIllustration
                fig={{ src: fig.src, title: fig.title }}
                label={`Figure ${chapterNo}.${figureCount}`}
                alwaysVisible
              />
            )}
          </Fragment>
        );
      })}
    </div>
  );
};
