export type ChapterAudio = {
  chapterSlug: string;
  src: string;
  durationSeconds: number;
};

export const DRAFT_NARRATION_CREDIT = 'AI narration · ElevenLabs (George)';

export const bookTwoRecordings: ChapterAudio[] = [
  { chapterSlug: 'the-turn-to-rl', src: '/audiobook-2/ch-01.mp3', durationSeconds: 1165 },
  { chapterSlug: 'inference-economics', src: '/audiobook-2/ch-02.mp3', durationSeconds: 1062 },
  { chapterSlug: 'frontier-models', src: '/audiobook-2/ch-03.mp3', durationSeconds: 983 },
  { chapterSlug: 'beyond-text', src: '/audiobook-2/ch-04.mp3', durationSeconds: 718 },
  { chapterSlug: 'robotics', src: '/audiobook-2/ch-05.mp3', durationSeconds: 665 },
  { chapterSlug: 'high-stakes-domains', src: '/audiobook-2/ch-06.mp3', durationSeconds: 1053 },
  { chapterSlug: 'creative-and-games', src: '/audiobook-2/ch-07.mp3', durationSeconds: 636 },
  { chapterSlug: 'what-the-edges-teach', src: '/audiobook-2/ch-08.mp3', durationSeconds: 761 },
];
