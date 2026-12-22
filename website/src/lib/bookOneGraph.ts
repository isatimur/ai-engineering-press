import evidence from '../evidence.json';
import type { EvidenceIndex } from '../EvidenceRail';
import { chapters } from '../data/bookChapters';
import { graphUrl, readChapterUrl } from './chapterLinks';
import { createEvidenceGraphApi } from './evidenceGraph';
import type { GraphBook } from './graphBooks';

export const evidenceOne = evidence as EvidenceIndex;

export const bookOneGraph: GraphBook = {
  api: createEvidenceGraphApi(evidenceOne, chapters),
  graphUrl,
  chapterUrl: readChapterUrl,
  hasRedThread: true,
};
