import type { DraftBook } from './draftBooks';
import { libraryEntry } from './library';
import stats from './stats.json';

export const TYPEFACES = ['EB Garamond', 'Inter', 'Space Mono'] as const;

type BookStats = {
  claims: { total: number };
  anchors: { total: number };
  source_anchors?: { total: number };
};

export type ColophonRow = { label: string; value: string };

export const talksCited = (book: DraftBook): number => {
  const ids = new Set<string>();
  for (const claims of Object.values(book.evidence)) {
    for (const claim of claims) {
      for (const anchor of claim.anchors ?? []) {
        if (anchor.video_id) ids.add(anchor.video_id);
      }
    }
  }
  return ids.size;
};

const anchorsLine = (s: BookStats): string =>
  s.source_anchors
    ? `${(s.source_anchors.total + s.anchors.total).toLocaleString('en-US')} ` +
      `(${s.source_anchors.total} source · ${s.anchors.total} artifact)`
    : s.anchors.total.toLocaleString('en-US');

export const colophonFor = (book: DraftBook): ColophonRow[] => {
  const s = (stats as unknown as Record<string, BookStats>)[book.key];
  const words = book.chapters.reduce((sum, c) => sum + c.wordCount, 0);
  return [
    { label: 'Words', value: words.toLocaleString('en-US') },
    { label: 'Talks cited', value: talksCited(book).toLocaleString('en-US') },
    { label: 'Claims', value: s.claims.total.toLocaleString('en-US') },
    { label: 'Anchors', value: anchorsLine(s) },
    { label: 'Typefaces', value: TYPEFACES.join(', ') },
    { label: 'Last updated', value: stats.generated_at.slice(0, 10) },
    { label: 'Status', value: libraryEntry(book.libraryId)?.status ?? 'Drafting' },
  ];
};
