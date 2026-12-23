import { chapters, type ChapterWithText } from './bookChapters';

const texts = import.meta.glob('../content/chapter-*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

export const chaptersWithText: ChapterWithText[] = chapters.map((c) => ({
  ...c,
  content: texts[`../content/chapter-${c.number}.md`],
}));
