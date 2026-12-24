import type { ExplainerSpec } from '../spec';

export const spec: ExplainerSpec = {
  id: 'Book2Chapter03',
  bookTitle: 'The Model Layer & The Long Tail',
  url: 'aiepress.com/second-book',
  chapter: 3,
  chapterTitle: 'Building Frontier Models',
  cover: 'book2-ch01/cover.jpg',
  backdrops: ['draft/book2-ch03.jpg', 'draft/book2-ch03.jpg', 'book2-ch01/verify.jpg'],
  hook: 'The model you build on will be retired one day.',
  title: { lead: 'Labs ship something significant every week.', accent: 'Build to switch.' },
  intro: { kicker: 'A lab does not improve everything at once', line: 'It looks for the one weakness that holds its best system back, and works on that.' },
  terms: [
    { term: 'Open weights', definition: 'The weights are free and the service is not.' },
    { term: 'Benchmarks', definition: 'Labs train toward the tests that people watch.' },
    { term: 'Lock-in', definition: 'A model you keep because nobody knows what would break.' },
  ],
  punch: {
    lead: 'Take fifty real cases',
    accent: 'from your product.',
    line: 'Include the ones that went wrong, and write down what a good answer looks like.',
  },
  quote: {
    text: "Our approach: we look for root nodes. We're not going to waste time on the leaves.",
    speaker: 'Raia Hadsell, DeepMind',
    claimId: 'claims#15',
    at: '00:03:57.200',
  },
  stats: {
    kicker: 'More than one significant release a week',
    items: [
      ['30', 'significant model releases in six months'],
      ['3×', 'the output tokens after one upgrade at Notion'],
    ],
    line: 'An upgrade at the same price per token can still triple the bill.',
  },
  narration: {
    hook: { frames: 120, line: 'The model you build on will be retired one day.' },
    titleCard: { frames: 180, line: 'Labs ship something significant every week. Build to switch.' },
    intro: { frames: 225, line: 'A lab does not improve everything at once. It looks for the one weakness that holds its best system back.' },
    term1: { frames: 165, line: 'Open weights. The weights are free, and the service is not.' },
    term2: { frames: 170, line: 'Benchmarks. Labs train toward the tests that people watch.' },
    term3: { frames: 165, line: 'Lock-in. A model you keep because nobody knows what would break.' },
    punch: { frames: 180, line: 'Take fifty real cases from your product. Include the ones that went wrong.' },
    quote: { frames: 240, line: "Raia Hadsell, at DeepMind: we look for root nodes. We're not going to waste time on the leaves." },
    stats: { frames: 195, line: 'After one upgrade at Notion, the model used three times as many output tokens.' },
    outro: { frames: 150, line: 'Read chapter three free, at A I E press dot com.' },
  },
};
