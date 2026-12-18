import chapter01 from '../content-2/chapter-01.md?raw';
import chapter02 from '../content-2/chapter-02.md?raw';
import chapter03 from '../content-2/chapter-03.md?raw';
import chapter04 from '../content-2/chapter-04.md?raw';
import chapter05 from '../content-2/chapter-05.md?raw';
import chapter06 from '../content-2/chapter-06.md?raw';
import chapter07 from '../content-2/chapter-07.md?raw';
import chapter08 from '../content-2/chapter-08.md?raw';
import type { BookChapter } from './bookChapters';

const countWords = (content: string) => content.trim().split(/\s+/).filter(Boolean).length;

export const BOOK_TWO_TITLE = 'The Model Layer & The Long Tail';

export const BOOK_TWO_SUBTITLE = 'Training, Inference, and the Domains Beyond Text';

export const BOOK_TWO_COVER = '/covers/the-model-layer-and-the-long-tail.png';
export const BOOK_TWO_COVER_600 = '/covers/the-model-layer-and-the-long-tail-600w.webp';

export const chaptersTwo: BookChapter[] = [
  {
    number: '01',
    slug: 'the-turn-to-rl',
    title: 'Training and the Turn to RL',
    promise: 'Why the center of gravity in model-building moved from pre-training to post-training — and reinforcement learning above all.',
    status: 'Drafting',
    content: chapter01,
    wordCount: countWords(chapter01),
  },
  {
    number: '02',
    slug: 'inference-economics',
    title: 'Inference Economics',
    promise: 'Why serving a model, not training it, is where the cost, the latency, and most AI engineering careers actually live.',
    status: 'Drafting',
    content: chapter02,
    wordCount: countWords(chapter02),
  },
  {
    number: '03',
    slug: 'frontier-models',
    title: 'Building Frontier Models',
    promise: 'Why building a frontier model became its own engineering culture, and why the frontier is now crowded rather than a two-lab race.',
    status: 'Drafting',
    content: chapter03,
    wordCount: countWords(chapter03),
  },
  {
    number: '04',
    slug: 'beyond-text',
    title: 'Beyond Text: Models for Speech, Media, Perception, and Action',
    seoTitle: 'Beyond Text',
    promise: 'How speech, media, recommendation, driving, and embodiment models are all converging on the same LLM-shaped design.',
    status: 'Drafting',
    content: chapter04,
    wordCount: countWords(chapter04),
  },
  {
    number: '05',
    slug: 'robotics',
    title: 'Robotics and the Physical World',
    promise: 'Why robotics is not "agents plus a body" — the physical world adds constraints the standard harness never has to handle.',
    status: 'Drafting',
    content: chapter05,
    wordCount: countWords(chapter05),
  },
  {
    number: '06',
    slug: 'high-stakes-domains',
    title: 'Regulated and High-Stakes Domains',
    promise: 'Why finance, legal, insurance, and medicine need a different engineering posture, not just a smarter general model.',
    status: 'Drafting',
    content: chapter06,
    wordCount: countWords(chapter06),
  },
  {
    number: '07',
    slug: 'creative-and-games',
    title: 'Creative, Education, and Games',
    promise: 'Why creative, educational, and game applications keep the model in a narrow lane while structured systems hold the ground truth.',
    status: 'Drafting',
    content: chapter07,
    wordCount: countWords(chapter07),
  },
  {
    number: '08',
    slug: 'what-the-edges-teach',
    title: 'What the Edges Teach',
    promise: 'What the model layer and the long tail say together: capability consolidates, accountability does not, and the constraints were never compensation for a weak model.',
    status: 'Drafting',
    content: chapter08,
    wordCount: countWords(chapter08),
  },
];

export const chaptersTwoWordCount = chaptersTwo.reduce((sum, c) => sum + c.wordCount, 0);

export const chapterTwoPath = (c: BookChapter): string => `/second-book/${c.slug}`;

export const chapterTwoParam = (c: BookChapter): string => c.slug;

export const chapterTwoByParam = (param: string): BookChapter | undefined =>
  chaptersTwo.find((c) => c.slug === param);
