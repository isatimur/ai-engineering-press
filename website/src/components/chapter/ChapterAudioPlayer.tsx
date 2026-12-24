import { DRAFT_NARRATION_CREDIT, type ChapterAudio } from '../../data/draftAudio';

export const ChapterAudioPlayer = ({ audio, title }: { audio: ChapterAudio; title: string }) => (
  <section aria-label="Listen to this chapter" className="border-y border-[var(--color-border)] py-4 mb-6">
    <p className="font-mono text-[10px] uppercase tracking-widest text-[var(--color-ink-muted)] mb-3">
      Listen · {Math.round(audio.durationSeconds / 60)} min · {DRAFT_NARRATION_CREDIT}
    </p>
    <audio key={audio.src} controls preload="none" src={audio.src} aria-label={`Audio of ${title}`} className="w-full" />
  </section>
);
