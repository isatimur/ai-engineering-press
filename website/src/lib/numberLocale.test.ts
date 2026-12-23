import { describe, expect, it } from 'vitest';

const sources = import.meta.glob<string>(['../**/*.{ts,tsx}', '!../**/*.test.{ts,tsx}'], {
  query: '?raw',
  import: 'default',
  eager: true,
});

describe('number formatting', () => {
  it('names a locale, so the prerendered page matches the reader’s browser', () => {
    const unpinned = Object.entries(sources)
      .filter(([, code]) => /\.toLocale(Date|Time)?String\(\s*(\)|undefined)/.test(code))
      .map(([file]) => file);
    expect(Object.keys(sources).length).toBeGreaterThan(50);
    expect(unpinned).toEqual([]);
  });
});
