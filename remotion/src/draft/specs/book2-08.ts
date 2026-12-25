import type { ExplainerSpec } from '../spec';

export const spec: ExplainerSpec = {
  id: 'Book2Chapter08',
  bookTitle: 'The Model Layer & The Long Tail',
  url: 'aiepress.com/second-book',
  chapter: 8,
  chapterTitle: 'What the Edges Teach',
  cover: 'book2-ch01/cover.jpg',
  backdrops: ['draft/book2-ch08.jpg', 'draft/book2-ch08.jpg', 'book2-ch01/verify.jpg'],
  hook: 'The model got better. Which rules can go?',
  title: { lead: 'Delete the rules about how.', accent: 'Keep the ones about who.' },
  intro: {
    kicker: 'Capability consolidates; accountability does not',
    line: 'Smarter models did not need the help, so the guardrails came out.',
  },
  terms: [
    {
      term: 'How to do the job',
      definition: 'Test without the rule at each model change. Delete it when nothing gets worse.',
    },
    {
      term: 'Who answers',
      definition: 'Keep the rule, however good the model gets.',
    },
    {
      term: 'Not checked yet',
      definition: 'Keep it for now, and build the check. Then open the lowest-risk lane.',
    },
  ],
  punch: {
    lead: 'You test the model.',
    accent: 'Test the review too.',
    line: 'Slip a known wrong answer into the reviewers’ queue now and then.',
  },
  quote: {
    text: 'The person who makes the decision owns the consequence.',
    speaker: 'Michele Grant, Leading at Scale',
    claimId: 'claims#54',
    at: '00:09:11.000',
  },
  stats: {
    kicker: 'A person in the loop is not enough',
    items: [
      ['50%', 'of false AI warnings accepted by trained reviewers at Duolingo'],
      ['71%', 'rejected, once they had to find their own evidence'],
    ],
    line: 'The model and the people had stayed the same.',
  },
};
