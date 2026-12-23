import type { BookChapter } from './bookChapters';

const translatedChapters = import.meta.glob('../content/ru/chapter-*.md', {
  query: '?words',
  import: 'default',
  eager: true,
}) as Record<string, number>;

export const BOOK_RU = 'От напарника к коллеге';

export const ruChapterPath = (c: Pick<BookChapter, 'number' | 'slug'>): string =>
  `/ru/read/${c.number}-${c.slug}`;

export const ruWordCount = (c: Pick<BookChapter, 'number'>): number =>
  translatedChapters[`../content/ru/chapter-${c.number}.md`] ?? 0;

export const hasRu = (c: Pick<BookChapter, 'number'>): boolean => ruWordCount(c) > 0;

export const hasRuEdition = Object.keys(translatedChapters).length > 0;
