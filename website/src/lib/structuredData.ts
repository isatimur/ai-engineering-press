import { BOOK, SITE_ORIGIN, PRESS_ORIGIN, absoluteUrl } from '../data/book';
import { chapters, chapterPath, type BookChapter } from '../data/bookChapters';
import { bookDefinitionEntries, whatIsThisBookAnswer } from '../data/geo';
import type { ChapterVideo } from '../data/chapterVideos';
import type { EventLedger } from './eventLedgers';
import { listEventLedgers, ledgerStats } from './eventLedgers';
import { LIBRARY } from '../data/library';
import { BOOK_RU, ruChapters, ruChapterPath } from '../data/bookChaptersRu';
import type { ConceptDiagram } from './manifest';


const author = () => BOOK.authors.map((name) => ({ '@type': 'Person', name }));

const pressRef = () => ({ '@type': 'Organization', name: 'AI Engineer Press', url: `${PRESS_ORIGIN}/` });

const RU_READER_PATH = '/ru/read';

const bookRef = () => ({ '@type': 'Book', name: BOOK.title, url: `${SITE_ORIGIN}/` });
const ruBookRef = () => ({ '@type': 'Book', name: BOOK_RU, inLanguage: 'ru', url: absoluteUrl(RU_READER_PATH) });

export const bookJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'Book',
  name: BOOK.title,
  alternativeName: BOOK.subtitle,
  author: author(),
  description: BOOK.subtitle,
  abstract: whatIsThisBookAnswer(),
  keywords: chapters.map((c) => c.title),
  url: `${SITE_ORIGIN}/`,
  image: absoluteUrl(BOOK.coverImage),
  inLanguage: 'en',
  publisher: pressRef(),
  ...(ruChapters.length ? { workTranslation: ruBookRef() } : {}),
  genre: BOOK.category,
  bookFormat: 'https://schema.org/EBook',
  isAccessibleForFree: true,
  citation: {
    '@type': 'CreativeWork',
    name: 'claims-ledger',
    description: 'The open-source claim/source-anchor grammar this book is built on.',
    url: 'https://github.com/isatimur/claims-ledger',
  },
  hasPart: chapters.map((c, i) => ({
    '@type': 'Chapter',
    position: i + 1,
    name: c.title,
    url: absoluteUrl(chapterPath(c)),
  })),
});

export const whatIsThisBookJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'FAQPage',
  mainEntity: bookDefinitionEntries().map(({ question, answer }) => ({
    '@type': 'Question',
    name: question,
    acceptedAnswer: { '@type': 'Answer', text: answer },
  })),
});

export const aboutTheMethodJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'Article',
  headline: `The Method behind ${BOOK.title}`,
  description:
    'A reproducible research-and-writing machine: source-anchored claims, chapter-by-chapter ' +
    'judge scoring, and a public, machine-readable evidence layer.',
  url: `${SITE_ORIGIN}/`,
  author: author(),
  isPartOf: {
    '@type': 'Book',
    name: BOOK.title,
    url: `${SITE_ORIGIN}/`,
  },
});

export const chapterJsonLd = (chapter: BookChapter, index: number) => ({
  '@context': 'https://schema.org',
  '@type': 'Chapter',
  name: chapter.title,
  description: chapter.promise,
  url: absoluteUrl(chapterPath(chapter)),
  position: index + 1,
  author: author(),
  inLanguage: 'en',
  isPartOf: {
    '@type': 'Book',
    name: BOOK.title,
    url: `${SITE_ORIGIN}/`,
  },
  ...(ruChapters.some((r) => r.number === chapter.number)
    ? { workTranslation: { '@type': 'Chapter', inLanguage: 'ru', url: absoluteUrl(ruChapterPath(chapter)) } }
    : {}),
});

export const ledgersIndexJsonLd = () => {
  const ledgers = listEventLedgers();
  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'Fact-checked event ledgers',
    description:
      'Source-anchored claim ledgers from the AI Engineer practitioner corpus — every claim links to the exact second of the talk.',
    url: `${SITE_ORIGIN}/ledgers`,
    isPartOf: {
      '@type': 'Book',
      name: BOOK.title,
      url: `${SITE_ORIGIN}/`,
    },
    hasPart: ledgers.map((ledger) => ({
      '@type': 'CreativeWork',
      name: ledger.title,
      url: `${SITE_ORIGIN}/ledgers/${ledger.slug}`,
    })),
  };
};

export const eventLedgerJsonLd = (ledger: EventLedger) => {
  const stats = ledgerStats(ledger);
  return {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: ledger.title,
    description: `${stats.claims} source-anchored claims · ${ledger.subtitle}`,
    url: `${SITE_ORIGIN}/ledgers/${ledger.slug}`,
    author: { '@type': 'Organization', name: 'claims-ledger' },
    isPartOf: {
      '@type': 'CollectionPage',
      name: 'Fact-checked event ledgers',
      url: `${SITE_ORIGIN}/ledgers`,
    },
    citation: ledger.claims.flatMap((claim) =>
      claim.anchors.map((anchor) => ({
        '@type': 'CreativeWork',
        name: anchor.label,
        url: `https://www.youtube.com/watch?v=${anchor.video_id}&t=${anchor.start_seconds}s`,
      })),
    ),
  };
};

export const chapterVideoJsonLd = (chapter: BookChapter, video: ChapterVideo) => ({
  '@context': 'https://schema.org',
  '@type': 'VideoObject',
  name: `${chapter.title} — explainer`,
  description: video.description,
  thumbnailUrl: absoluteUrl(video.poster),
  contentUrl: absoluteUrl(video.src),
  uploadDate: video.uploadDate,
  duration: `PT${video.durationSeconds}S`,
  width: video.width,
  height: video.height,
  isPartOf: {
    '@type': 'Chapter',
    name: chapter.title,
    url: absoluteUrl(chapterPath(chapter)),
  },
});

export const booksCollectionJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'ItemList',
  name: 'Books — AI Engineer Press',
  url: `${PRESS_ORIGIN}/books`,
  itemListElement: LIBRARY.map((book, i) => ({
    '@type': 'ListItem',
    position: i + 1,
    url: absoluteUrl(book.href),
    name: book.title,
  })),
});

export const pressJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'Organization',
  name: 'AI Engineer Press',
  url: `${PRESS_ORIGIN}/`,
  description:
    'An independent imprint publishing books on AI engineering, written in the open from a corpus of conference talks.',
  founder: author(),
  publishingPrinciples: `${SITE_ORIGIN}/quality`,
});

export const breadcrumbJsonLd = (chapter: BookChapter) => ({
  '@context': 'https://schema.org',
  '@type': 'BreadcrumbList',
  itemListElement: [
    { '@type': 'ListItem', position: 1, name: 'Home', item: `${SITE_ORIGIN}/` },
    { '@type': 'ListItem', position: 2, name: 'The Book', item: `${SITE_ORIGIN}/read` },
    {
      '@type': 'ListItem',
      position: 3,
      name: chapter.title,
      item: absoluteUrl(chapterPath(chapter)),
    },
  ],
});

export const ruBookJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'Book',
  name: BOOK_RU,
  url: absoluteUrl(RU_READER_PATH),
  inLanguage: 'ru',
  author: author(),
  publisher: pressRef(),
  image: absoluteUrl(BOOK.coverImage),
  bookFormat: 'https://schema.org/EBook',
  isAccessibleForFree: true,
  translationOfWork: bookRef(),
  hasPart: ruChapters.map((c) => ({
    '@type': 'Chapter',
    position: Number(c.number),
    name: c.title,
    url: absoluteUrl(ruChapterPath(c)),
  })),
});

export const ruChapterJsonLd = (chapter: BookChapter, index: number) => ({
  '@context': 'https://schema.org',
  '@type': 'Chapter',
  name: chapter.title,
  description: chapter.promise,
  url: absoluteUrl(ruChapterPath(chapter)),
  position: index + 1,
  author: author(),
  inLanguage: 'ru',
  isPartOf: ruBookRef(),
  translationOfWork: {
    '@type': 'Chapter',
    inLanguage: 'en',
    url: absoluteUrl(chapterPath(chapter)),
  },
});

export const ruBreadcrumbJsonLd = (chapter: BookChapter) => ({
  '@context': 'https://schema.org',
  '@type': 'BreadcrumbList',
  itemListElement: [
    { '@type': 'ListItem', position: 1, name: BOOK_RU, item: absoluteUrl(RU_READER_PATH) },
    { '@type': 'ListItem', position: 2, name: chapter.title, item: absoluteUrl(ruChapterPath(chapter)) },
  ],
});

export const conceptJsonLd = (concept: Pick<ConceptDiagram, 'id' | 'title' | 'summary'>) => {
  const url = absoluteUrl(`/visual-guide/concepts/${concept.id}`);
  return [
    {
      '@context': 'https://schema.org',
      '@type': 'DefinedTerm',
      name: concept.title,
      description: concept.summary,
      url,
      inDefinedTermSet: {
        '@type': 'DefinedTermSet',
        name: `${BOOK.title}: Visual Guide`,
        url: absoluteUrl('/visual-guide'),
      },
    },
    {
      '@context': 'https://schema.org',
      '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Visual Guide', item: absoluteUrl('/visual-guide') },
        { '@type': 'ListItem', position: 2, name: concept.title, item: url },
      ],
    },
  ];
};
