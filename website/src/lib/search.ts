
import type { ChapterWithText } from '../data/bookChapters';
import { chapterPath } from '../data/bookChapters';
import type { GlossaryTerm } from '../data/glossary';

export type MatchRange = { start: number; end: number };

export type SearchRecord = {
  kind: 'chapter' | 'glossary';
  title: string;
  section?: string;
  text: string;
  chapterNumber?: string;
  href: string;
};

export type SearchResult = SearchRecord & {
  score: number;
  snippet: string;
  matches: MatchRange[];
};

export function markdownToText(md: string): string {
  return md
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/^\s*[-*+]\s+/gm, '')
    .replace(/^\s*>\s?/gm, '')
    .replace(/(\*\*|__)(.*?)\1/g, '$2')
    .replace(/(\*|_)(.*?)\1/g, '$2')
    .replace(/\s+/g, ' ')
    .trim();
}

const isHeading = (line: string) => /^#{1,6}\s+/.test(line);
const headingText = (line: string) => line.replace(/^#{1,6}\s+/, '').trim();

const ABOUT_THE_LAB_PATH = '/#about-the-lab';

export function buildSearchIndex(
  chapters: ChapterWithText[],
  glossary: GlossaryTerm[],
): SearchRecord[] {
  const records: SearchRecord[] = [];

  for (const c of chapters) {
    const href = chapterPath(c);
    let section: string | undefined;
    for (const block of c.content.split(/\n{2,}/)) {
      const trimmed = block.trim();
      if (!trimmed) continue;
      const firstLine = trimmed.split('\n')[0];
      if (isHeading(firstLine)) {
        const h = headingText(firstLine);
        section = /^chapter\b/i.test(h) ? undefined : h;
        const rest = trimmed.split('\n').slice(1).join('\n').trim();
        if (!rest) continue;
        const text = markdownToText(rest);
        if (text) records.push({ kind: 'chapter', title: c.title, section, text, chapterNumber: c.number, href });
        continue;
      }
      const text = markdownToText(trimmed);
      if (text.length < 12) continue;
      records.push({ kind: 'chapter', title: c.title, section, text, chapterNumber: c.number, href });
    }
  }

  for (const term of glossary) {
    const chapter = chapters.find((c) => c.number === term.chapterRef);
    records.push({
      kind: 'glossary',
      title: term.display[0],
      text: `${term.display.join(' ')} ${term.definition}`,
      href: chapter ? chapterPath(chapter) : ABOUT_THE_LAB_PATH,
    });
  }

  return records;
}

const tokenize = (q: string): string[] =>
  (q.toLowerCase().match(/[a-z0-9]+/gi) ?? []).map((t) => t.toLowerCase());

const SNIPPET_RADIUS = 90;

function makeSnippet(text: string, terms: string[]): { snippet: string; matches: MatchRange[] } {
  const lower = text.toLowerCase();
  let first = -1;
  for (const t of terms) {
    const i = lower.indexOf(t);
    if (i !== -1 && (first === -1 || i < first)) first = i;
  }
  if (first === -1) {
    const snippet = text.length > SNIPPET_RADIUS * 2 ? text.slice(0, SNIPPET_RADIUS * 2).trimEnd() + '…' : text;
    return { snippet, matches: [] };
  }
  let start = Math.max(0, first - SNIPPET_RADIUS);
  let end = Math.min(text.length, first + SNIPPET_RADIUS);
  if (start > 0) { const s = text.indexOf(' ', start); if (s !== -1 && s < first) start = s + 1; }
  if (end < text.length) { const e = text.lastIndexOf(' ', end); if (e > first) end = e; }
  let snippet = text.slice(start, end).trim();
  const prefix = start > 0 ? '…' : '';
  const suffix = end < text.length ? '…' : '';
  snippet = prefix + snippet + suffix;

  const sLower = snippet.toLowerCase();
  const matches: MatchRange[] = [];
  for (const t of terms) {
    let from = 0;
    let i: number;
    while ((i = sLower.indexOf(t, from)) !== -1) {
      matches.push({ start: i, end: i + t.length });
      from = i + t.length;
    }
  }
  matches.sort((a, b) => a.start - b.start);
  return { snippet, matches };
}

export function search(index: SearchRecord[], query: string, limit = 20): SearchResult[] {
  const terms = [...new Set(tokenize(query))];
  if (terms.length === 0) return [];
  const phrase = query.trim().toLowerCase();

  const scored: SearchResult[] = [];
  for (const rec of index) {
    const haystack = rec.text.toLowerCase();
    const titleHay = `${rec.title} ${rec.section ?? ''}`.toLowerCase();

    let score = 0;
    let matchedTerms = 0;
    for (const t of terms) {
      const inTitle = titleHay.includes(t);
      const bodyCount = haystack.split(t).length - 1;
      if (inTitle) score += 8;
      if (bodyCount > 0) { score += 2 + Math.min(bodyCount, 4); matchedTerms++; }
      else if (inTitle) matchedTerms++;
    }
    if (matchedTerms === 0) continue;
    if (terms.length > 1 && matchedTerms < terms.length) continue;
    if (phrase.length > 2 && haystack.includes(phrase)) score += 12;
    if (phrase.length > 2 && titleHay.includes(phrase)) score += 10;
    if (rec.kind === 'glossary') score += 1;

    const { snippet, matches } = makeSnippet(rec.text, terms);
    scored.push({ ...rec, score, snippet, matches });
  }

  scored.sort((a, b) => b.score - a.score || a.text.length - b.text.length);
  return scored.slice(0, limit);
}
