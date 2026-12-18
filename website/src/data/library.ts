import { BOOK, authorsLine, publicUrl } from './book';
import { chapters } from './bookChapters';
import {
  chaptersTwo,
  chaptersTwoWordCount,
  BOOK_TWO_TITLE,
  BOOK_TWO_SUBTITLE,
  BOOK_TWO_COVER_600,
} from './bookChaptersTwo';
import {
  chaptersThree,
  BOOK_THREE_TITLE,
  BOOK_THREE_SUBTITLE,
  BOOK_THREE_COVER_600,
} from './bookChaptersThree';
import { totalWordCount } from '../lib/readingStats';
import stats from './stats.json';

export const PLANNED_CHAPTERS = 12;
export const CLASSIFIED_TALKS = 133;

export type LibraryEntry = {
  id: string;
  title: string;
  blurb: string;
  subtitle: string;
  spineColor: string;
  href: string;
  cover: string;
  status: string;
  measure: string;
  maturity: 'published' | 'drafting' | 'early';
  author: string;
  year: number;
};

const PRESS_YEAR = 2026;

export const AUTHOR_BIO =
  `${authorsLine} wrote ${BOOK.title} and runs the Lab: a public project that produces source-backed ` +
  'books on AI engineering by running research-and-writing loops over a corpus of practitioner talks ' +
  'from the AI Engineer channel. The work is built in public and open source.';

const bookThreeStatus = (): string => {
  if (chaptersThree.length === 0) return 'In design';
  if (chaptersThree.length < PLANNED_CHAPTERS) return 'Drafting';
  return 'First draft';
};

export const LIBRARY: LibraryEntry[] = [
  {
    id: BOOK.id,
    title: BOOK.title,
    blurb: BOOK.subtitle,
    subtitle: BOOK.subtitle,
    spineColor: BOOK.spineColor,
    href: publicUrl('/'),
    cover: '/covers/from-copilot-to-colleague-600w.webp',
    status: 'Published',
    measure: `${chapters.length} chapters · ${totalWordCount.toLocaleString()} words`,
    maturity: 'published',
    author: authorsLine,
    year: PRESS_YEAR,
  },
  {
    id: 'the-model-layer-and-the-long-tail',
    title: BOOK_TWO_TITLE,
    blurb:
      'An early, source-anchored draft on how AI engineering is reshaping training, inference, and the long tail of domains beyond text.',
    subtitle: BOOK_TWO_SUBTITLE,
    spineColor: '#2B3936',
    href: publicUrl('/second-book'),
    cover: BOOK_TWO_COVER_600,
    status: 'Drafting',
    measure:
      `${chaptersTwo.length} chapters · ${chaptersTwoWordCount.toLocaleString()} words · ` +
      `${stats.book2.claims.total} claims · ${stats.book2.anchors.total} anchors`,
    maturity: 'drafting',
    author: authorsLine,
    year: PRESS_YEAR,
  },
  {
    id: 'the-shape-of-the-work',
    title: BOOK_THREE_TITLE,
    blurb:
      'Spec-driven development and the software factory: what happens to the lifecycle when writing the code stops being the constraint.',
    subtitle: BOOK_THREE_SUBTITLE,
    spineColor: '#3A322B',
    href: publicUrl('/third-book'),
    cover: BOOK_THREE_COVER_600,
    status: bookThreeStatus(),
    measure:
      `${chaptersThree.length} of ${PLANNED_CHAPTERS} chapters · ` +
      `${CLASSIFIED_TALKS} talks classified · spec published`,
    maturity: 'early',
    author: authorsLine,
    year: PRESS_YEAR,
  },
];

export const libraryNeighbours = (
  id: string,
): { prev?: LibraryEntry; next?: LibraryEntry } => {
  const i = LIBRARY.findIndex((b) => b.id === id);
  if (i < 0) return {};
  return { prev: LIBRARY[i - 1], next: LIBRARY[i + 1] };
};

export const libraryEntry = (id: string): LibraryEntry | undefined => LIBRARY.find((b) => b.id === id);

export const LIBRARY_SUBTITLES = {
  two: BOOK_TWO_SUBTITLE,
  three: BOOK_THREE_SUBTITLE,
};
