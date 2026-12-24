import type { BookChapter, ChapterWithText } from './bookChapters';
import type { EvidenceIndex } from '../EvidenceRail';
import type { FigureBook } from './bookFigures';
import type { Postcard } from './figurePostcards';
import { createEvidenceGraphApi } from '../lib/evidenceGraph';
import type { ChapterVideo } from './chapterVideos';
import type { ChapterAudio } from './draftAudio';
import type { GraphBook } from '../lib/graphBooks';
import type { BookTheme } from '../lib/bookTheme';

export type DraftBook = {
  key: 'book2' | 'book3';
  title: string;
  label: string;
  indexPath: string;
  chapters: ChapterWithText[];
  byParam: (param: string) => ChapterWithText | undefined;
  chapterPath: (c: BookChapter) => string;
  evidence: EvidenceIndex;
  figures: FigureBook;
  postcards: Postcard[];
  graph: GraphBook;
  ogCard: (c: BookChapter) => string;
  video: (c: BookChapter) => ChapterVideo | undefined;
  videos: ChapterVideo[];
  audio: (c: BookChapter) => ChapterAudio | undefined;
  libraryId: string;
  theme: BookTheme;
  description: string;
};

export const DRAFT_BOOK_PATHS: Record<string, string> = {
  'the-model-layer-and-the-long-tail': '/second-book',
  'the-shape-of-the-work': '/third-book',
};

type DraftBookSource = Omit<DraftBook, 'indexPath' | 'chapters' | 'byParam' | 'graph' | 'ogCard' | 'video' | 'audio'> & {
  chapters: BookChapter[];
  textOf: (chapterNumber: string) => string;
  recordings?: ChapterAudio[];
};

export const createDraftBook = ({ textOf, recordings = [], ...source }: DraftBookSource): DraftBook => {
  const { chapterPath, evidence, videos } = source;
  const indexPath = DRAFT_BOOK_PATHS[source.libraryId];
  const chapters = source.chapters.map((c) => ({ ...c, content: textOf(c.number) }));
  return {
    ...source,
    indexPath,
    chapters,
    byParam: (param) => chapters.find((c) => c.slug === param),
    graph: {
      api: createEvidenceGraphApi(evidence, chapters),
      graphUrl: (n) => (n ? `${indexPath}/graph?chapter=${n.padStart(2, '0')}` : `${indexPath}/graph`),
      chapterUrl: (n) => {
        const ch = chapters.find((c) => c.number === n.padStart(2, '0'));
        return ch ? chapterPath(ch) : indexPath;
      },
    },
    ogCard: (c) => `/og${indexPath}/chapter-${c.number}.png`,
    video: (c) => videos.find((v) => v.chapterSlug === c.slug),
    audio: (c) => recordings.find((r) => r.chapterSlug === c.slug),
    videos: chapters.flatMap((c) => videos.filter((v) => v.chapterSlug === c.slug)),
  };
};
