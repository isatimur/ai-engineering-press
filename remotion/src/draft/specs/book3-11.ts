import type { ExplainerSpec } from '../spec';

export const spec: ExplainerSpec = {
  id: 'Book3Chapter11',
  bookTitle: 'The Shape of the Work',
  url: 'aiepress.com/third-book',
  chapter: 11,
  chapterTitle: 'The Factory and Its Discontents',
  cover: 'draft/book3-cover.jpg',
  backdrops: ['draft/book3-ch11.jpg', 'draft/book3-ch11.jpg', 'draft/book3-close.jpg'],
  hook: 'Which corners can go dark?',
  title: { lead: 'Turn off', accent: 'one light.' },
  intro: {
    kicker: 'Two agents worked for three weeks',
    line: 'They reviewed each other. Nothing crashed. Then somebody opened the code.',
  },
  terms: [
    { term: 'The promise', definition: 'One sentence about what must stay true.' },
    { term: 'The check', definition: 'One that the agent did not write and cannot edit.' },
    { term: 'The reader', definition: 'One named person who reads a sample of what went through.' },
  ],
  punch: {
    lead: 'A factory can keep a promise',
    accent: 'you know how to check.',
    line: 'It cannot choose the promise.',
  },
  quote: {
    text: 'The owner gets to set the level, but the confidence to raise it comes from watching the work.',
    speaker: 'Luke Alvoeiro, Factory',
    claimId: 'claims#46',
    at: '00:09:49.600',
  },
  stats: {
    kicker: 'One study counted both',
    items: [
      ['2,450%', 'more lines of code'],
      ['30%', 'more releases'],
    ],
    line: 'Volume can hide how well a factory works.',
  },
};
