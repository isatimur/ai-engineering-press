export const SCENE_DURATIONS = {
  hook: 90,
  titleCard: 90,
  intro: 60,
  term1: 75,
  term2: 75,
  term3: 105,
  punch: 90,
  quote: 150,
  stats: 120,
  outro: 150,
};

export type SceneName = keyof typeof SCENE_DURATIONS;

export type Narration = Record<SceneName, { frames: number; line: string }>;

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
  narration?: Narration;
};

export const sceneDurations = ({ narration }: ExplainerSpec) => {
  const durations = { ...SCENE_DURATIONS };
  if (narration) for (const scene of Object.keys(durations) as SceneName[]) durations[scene] = narration[scene].frames;
  return durations;
};

export const totalFrames = (spec: ExplainerSpec) => Object.values(sceneDurations(spec)).reduce((sum, d) => sum + d, 0);
