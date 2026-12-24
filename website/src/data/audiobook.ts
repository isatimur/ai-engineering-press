export type AudiobookTrack = {
  number: string;
  src: string;
  approxSeconds: number;
};

export const AUDIOBOOK: AudiobookTrack[] = [
  { number: '01', src: '/audiobook/ch-01.mp3', approxSeconds: 1076 },
  { number: '02', src: '/audiobook/ch-02.mp3', approxSeconds: 1221 },
  { number: '03', src: '/audiobook/ch-03.mp3', approxSeconds: 1292 },
  { number: '04', src: '/audiobook/ch-04.mp3', approxSeconds: 1459 },
  { number: '05', src: '/audiobook/ch-05.mp3', approxSeconds: 1324 },
  { number: '06', src: '/audiobook/ch-06.mp3', approxSeconds: 1609 },
  { number: '07', src: '/audiobook/ch-07.mp3', approxSeconds: 1315 },
  { number: '08', src: '/audiobook/ch-08.mp3', approxSeconds: 1143 },
  { number: '09', src: '/audiobook/ch-09.mp3', approxSeconds: 1184 },
  { number: '10', src: '/audiobook/ch-10.mp3', approxSeconds: 739 },
];

export const PLAYBACK_SPEEDS = [1, 1.25, 1.5, 1.75, 2] as const;

export const NARRATION_CREDIT = 'AI narration · Microsoft Edge TTS (Ryan)';

export const formatClock = (seconds: number): string => {
  if (!Number.isFinite(seconds) || seconds < 0) seconds = 0;
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = Math.floor(seconds % 60);
  const mm = m.toString().padStart(2, '0');
  const ss = s.toString().padStart(2, '0');
  return h > 0 ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
};
