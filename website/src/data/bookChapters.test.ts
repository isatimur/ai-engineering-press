import { describe, it, expect } from 'vitest';
import { chapters, chapterPath, chapterParam, chapterByParam, ogCardPath } from './bookChapters';
import { chaptersWithText } from './bookText';
import { ruChapters } from './bookChaptersRu';
import { bookTwo } from './draftBookTwo';
import { bookThree } from './draftBookThree';

const countWords = (text: string) => text.trim().split(/\s+/).filter(Boolean).length;

describe('chapter text', () => {
  it.each([
    ['book 1', chaptersWithText],
    ['book 1 in Russian', ruChapters],
    ['book 2', bookTwo.chapters],
    ['book 3', bookThree.chapters],
  ])('%s has text and a matching word count for every chapter', (_, bookChapters) => {
    expect(bookChapters.length).toBeGreaterThan(0);
    for (const c of bookChapters) {
      expect(c.wordCount).toBeGreaterThan(0);
      expect(c.wordCount).toBe(countWords(c.content));
    }
  });
});

describe('ogCardPath', () => {
  it('points at a per-chapter PNG under /og/', () => {
    for (const c of chapters) {
      expect(ogCardPath(c)).toBe(`/og/chapter-${c.number}.png`);
    }
  });
});

describe('chapterPath / chapterParam / chapterByParam', () => {
  it('round-trips every chapter through its param', () => {
    for (const c of chapters) {
      expect(chapterByParam(chapterParam(c))).toBe(c);
      expect(chapterPath(c)).toBe(`/read/${chapterParam(c)}`);
    }
  });
});
