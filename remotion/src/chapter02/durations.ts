export const SCENE_DURATIONS = {
  hook: 90,
  titleCard: 90,
  frameworkIntro: 60,
  criterion: 75,
  reviewer: 75,
  taste: 105,
  tripwire: 90,
  quote: 150,
  scarceSkills: 120,
  outro: 150,
} as const;

export const TOTAL_DURATION_IN_FRAMES = Object.values(SCENE_DURATIONS).reduce(
  (sum, d) => sum + d,
  0,
);
