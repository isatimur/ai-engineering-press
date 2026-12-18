export const SCENE_DURATIONS = {
  hook: 90,
  titleCard: 90,
  frameworkIntro: 60,
  assistant: 75,
  copilot: 75,
  delegate: 105,
  loopShift: 90,
  quote: 150,
  stats: 120,
  outro: 150,
} as const;

export const TOTAL_DURATION_IN_FRAMES = Object.values(SCENE_DURATIONS).reduce(
  (sum, d) => sum + d,
  0,
);
