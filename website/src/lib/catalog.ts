import { BOOK, BOOK_ORIGIN, PRESS_ORIGIN, publicUrl } from '../data/book';
import { LIBRARY, type LibraryEntry } from '../data/library';
import { chapters, chapterPath, type BookChapter } from '../data/bookChapters';
import { chaptersTwo, chapterTwoPath } from '../data/bookChaptersTwo';
import { chaptersThree, chapterThreePath } from '../data/bookChaptersThree';
import { chapterVideos, bookTwoVideos, bookThreeVideos, type ChapterVideo } from '../data/chapterVideos';

export type BookSource = {
  chapters: BookChapter[];
  chapterPath: (c: BookChapter) => string;
  videos: ChapterVideo[];
};

export const BOOK_SOURCES: Record<string, BookSource> = {
  [BOOK.id]: { chapters, chapterPath, videos: chapterVideos },
  'the-model-layer-and-the-long-tail': {
    chapters: chaptersTwo,
    chapterPath: chapterTwoPath,
    videos: bookTwoVideos,
  },
  'the-shape-of-the-work': {
    chapters: chaptersThree,
    chapterPath: chapterThreePath,
    videos: bookThreeVideos,
  },
};

export const formatDuration = (seconds: number): string => {
  const s = Math.max(0, Math.round(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};

export const readHref = (book: LibraryEntry, source: BookSource | undefined): string => {
  const first = source?.chapters[0];
  return first ? publicUrl(source.chapterPath(first)) : book.href;
};

export type WatchTile = {
  bookId: string;
  bookTitle: string;
  chapterNumber: string;
  chapterTitle: string;
  href: string;
  poster: string;
  width: number;
  height: number;
  duration: string;
};

export const watchTiles = (
  library: LibraryEntry[] = LIBRARY,
  sources: Record<string, BookSource> = BOOK_SOURCES,
): WatchTile[] =>
  library.flatMap((book) => {
    const source = sources[book.id];
    if (!source) return [];
    const chapter = source.chapters.find((c) => source.videos.some((v) => v.chapterSlug === c.slug));
    if (!chapter) return [];
    const video = source.videos.find((v) => v.chapterSlug === chapter.slug)!;
    return [
      {
        bookId: book.id,
        bookTitle: book.title,
        chapterNumber: chapter.number,
        chapterTitle: chapter.title,
        href: publicUrl(source.chapterPath(chapter)),
        poster: video.poster,
        width: video.width,
        height: video.height,
        duration: formatDuration(video.durationSeconds),
      },
    ];
  });

const assetUrl = (path: string): string => (path.startsWith('http') ? path : `${PRESS_ORIGIN}${path}`);

export type CatalogChapter = {
  number: string;
  slug: string;
  title: string;
  promise: string;
  status: string;
  wordCount: number;
  url: string;
  video: { url: string; poster: string; durationSeconds: number } | null;
};

export type CatalogBook = {
  id: string;
  title: string;
  subtitle: string;
  blurb: string;
  status: string;
  maturity: LibraryEntry['maturity'];
  measure: string;
  url: string;
  readUrl: string;
  cover: string;
  chapters: CatalogChapter[];
};

export type Catalog = {
  name: string;
  url: string;
  description: string;
  books: CatalogBook[];
};

export const pressLlmsTxt = (catalog: Catalog): string => {
  const book = (b: CatalogBook) =>
    [
      `## ${b.title}: ${b.subtitle}`,
      '',
      `${b.blurb === b.subtitle ? '' : `${b.blurb} `}Status: ${b.status} (${b.measure}).`,
      '',
      `- [${b.title}](${b.url}): the book's home page.`,
      ...b.chapters.map((c) => `- [Chapter ${Number(c.number)}: ${c.title}](${c.url}): ${c.promise}`),
    ].join('\n');
  return `# ${catalog.name}

> An independent imprint publishing books on AI engineering, written in the open from a corpus of conference talks. Every claim links to its source.

${catalog.books.map(book).join('\n\n')}

## Reference

- [Catalogue (JSON)](${PRESS_ORIGIN}/catalog.json): every book, chapter, URL, status and explainer video.
- [${BOOK.title}, the complete book as markdown](${BOOK_ORIGIN}/llms-full.txt)
- [Sitemap](${PRESS_ORIGIN}/sitemap.xml)
`;
};

export const buildCatalog = (
  library: LibraryEntry[] = LIBRARY,
  sources: Record<string, BookSource> = BOOK_SOURCES,
): Catalog => ({
  name: 'AI Engineer Press',
  url: `${PRESS_ORIGIN}/`,
  description:
    'Every book from AI Engineer Press, with its chapters, their URLs and status, and the explainer video for each chapter that has one.',
  books: library.map((book) => {
    const source = sources[book.id];
    return {
      id: book.id,
      title: book.title,
      subtitle: book.subtitle,
      blurb: book.blurb,
      status: book.status,
      maturity: book.maturity,
      measure: book.measure,
      url: book.href,
      readUrl: readHref(book, source),
      cover: assetUrl(book.cover),
      chapters: (source?.chapters ?? []).map((c) => {
        const video = source!.videos.find((v) => v.chapterSlug === c.slug);
        return {
          number: c.number,
          slug: c.slug,
          title: c.title,
          promise: c.promise,
          status: c.status,
          wordCount: c.wordCount,
          url: publicUrl(source!.chapterPath(c)),
          video: video
            ? { url: assetUrl(video.src), poster: assetUrl(video.poster), durationSeconds: video.durationSeconds }
            : null,
        };
      }),
    };
  }),
});
