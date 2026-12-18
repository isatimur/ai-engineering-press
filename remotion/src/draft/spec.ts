export type Term = { term: string; definition: string };

export type ExplainerSpec = {
  id: string;
  bookTitle: string;
  url: string;
  chapter: number;
  chapterTitle: string;
  cover: string;
  backdrops: [string, string, string];
  hook: string;
  title: { lead: string; accent: string };
  intro: { kicker: string; line: string };
  terms: [Term, Term, Term];
  punch: { lead: string; accent: string; line: string };
  quote: { text: string; speaker: string; claimId: string; at: string };
  stats: { kicker: string; items: [[string, string], [string, string]]; line: string };
};
