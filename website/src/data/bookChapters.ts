import words01 from '../content/chapter-01.md?words';
import words02 from '../content/chapter-02.md?words';
import words03 from '../content/chapter-03.md?words';
import words04 from '../content/chapter-04.md?words';
import words05 from '../content/chapter-05.md?words';
import words06 from '../content/chapter-06.md?words';
import words07 from '../content/chapter-07.md?words';
import words08 from '../content/chapter-08.md?words';
import words09 from '../content/chapter-09.md?words';
import words10 from '../content/chapter-10.md?words';

export type ChapterStatus = 'Drafting' | 'Starter' | 'Outlined';

export type BookChapter = {
  number: string;
  slug: string;
  title: string;
  seoTitle?: string;
  promise: string;
  status: ChapterStatus;
  wordCount: number;
};

export type ChapterWithText = BookChapter & { content: string };

export const chapters: BookChapter[] = [
  {
    number: '01',
    slug: 'the-shift',
    title: 'The Shift: From Assistant to Delegate',
    seoTitle: 'From Assistant to Delegate',
    promise: 'Why the important transition is not better chat UX, but reliable delegated work.',
    status: 'Drafting',
    wordCount: words01,
  },
  {
    number: '02',
    slug: 'taste',
    title: 'Taste Still Matters When Code Gets Cheap',
    seoTitle: 'Why Taste Still Matters',
    promise: 'Why fundamentals, judgment, craft, and constraint become more valuable.',
    status: 'Drafting',
    wordCount: words02,
  },
  {
    number: '03',
    slug: 'harnesses',
    title: 'Harnesses, Specs, and Codebases Agents Can Actually Use',
    seoTitle: 'Harnesses for Agent-Ready Code',
    promise: 'How prepared environments make coding agents useful without accepting slop.',
    status: 'Drafting',
    wordCount: words03,
  },
  {
    number: '04',
    slug: 'evals',
    title: 'Evals Are the Control System',
    promise: 'Why production trust comes from measurement loops, not vibes.',
    status: 'Drafting',
    wordCount: words04,
  },
  {
    number: '05',
    slug: 'context',
    title: 'Context Is Infrastructure',
    promise: 'Retrieval, memory, and knowledge layers as first-class system design.',
    status: 'Drafting',
    wordCount: words05,
  },
  {
    number: '06',
    slug: 'runtimes',
    title: 'Runtimes, State, and the Human Control Plane',
    seoTitle: 'Runtimes and the Control Plane',
    promise: 'Durable agents, replay vs snapshot, and why autonomy needs architecture.',
    status: 'Drafting',
    wordCount: words06,
  },
  {
    number: '07',
    slug: 'security',
    title: 'Security, Identity, and High-Stakes Trust',
    seoTitle: 'Security, Identity, and Trust',
    promise: 'Why delegated authority needs boundaries, audit trails, and real controls.',
    status: 'Drafting',
    wordCount: words07,
  },
  {
    number: '08',
    slug: 'realtime',
    title: 'Realtime, Voice, and the Cost of Being Interruptible',
    seoTitle: 'Realtime and Interruptibility',
    promise: 'What voice, latency, and turn-taking reveal about production AI.',
    status: 'Drafting',
    wordCount: words08,
  },
  {
    number: '09',
    slug: 'ai-native-org',
    title: 'The AI-Native Organization',
    promise: 'How teams and incentives change when AI becomes part of the workforce.',
    status: 'Drafting',
    wordCount: words09,
  },
  {
    number: '10',
    slug: 'what-endures',
    title: 'What Endures',
    promise: 'The principles that survive tool churn: context, evals, control, and taste.',
    status: 'Drafting',
    wordCount: words10,
  },
];

export const chapterPath = (c: BookChapter): string => `/read/${c.number}-${c.slug}`;

export const ogCardPath = (c: BookChapter): string => `/og/chapter-${c.number}.png`;

export const chapterParam = (c: BookChapter): string => `${c.number}-${c.slug}`;

export const chapterByParam = (param: string): BookChapter | undefined =>
  chapters.find((c) => chapterParam(c) === param);
