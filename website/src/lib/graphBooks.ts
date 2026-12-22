import type { EvidenceGraphApi } from './evidenceGraph';

export type GraphBook = {
  api: EvidenceGraphApi;
  graphUrl: (chapterNumber?: string) => string;
  chapterUrl: (chapterNumber: string) => string;
  hasRedThread?: boolean;
};
