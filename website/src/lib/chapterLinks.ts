import { chapters, chapterPath, type BookChapter } from '../data/bookChapters';

export type ExperienceSurface = 'read' | 'graph' | 'experience';

export const chapterByNumber = (chapterNumber: string): BookChapter | undefined =>
  chapters.find((c) => c.number === chapterNumber.padStart(2, '0'));

export const readChapterUrl = (chapterNumber: string): string => {
  const ch = chapterByNumber(chapterNumber);
  return ch ? chapterPath(ch) : '/read';
};

export const graphUrl = (chapterNumber?: string): string =>
  chapterNumber
    ? `/read/graph?chapter=${chapterNumber.padStart(2, '0')}`
    : '/read/graph';

export const experienceUrl = (chapterNumber?: string): string => {
  if (!chapterNumber) return '/experience';
  const n = parseInt(chapterNumber, 10);
  return Number.isFinite(n) && n >= 1 && n <= chapters.length
    ? `/experience#ch-${n}`
    : '/experience';
};

export const parseExperienceHash = (hash: string): number | null => {
  const match = hash.match(/^#ch-(\d{1,2})$/i);
  if (!match) return null;
  const n = parseInt(match[1], 10);
  return Number.isFinite(n) && n >= 1 && n <= chapters.length ? n : null;
};
