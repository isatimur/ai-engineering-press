import { Link } from 'react-router-dom';
import { readChapterUrl } from '../../lib/chapterLinks';
import { ExperienceLink, GraphLink } from './ExperienceLink';

export const RedThreadLinks = ({ chapterNumber }: { chapterNumber: string }) => (
  <div className="flex flex-wrap gap-2 font-mono text-[10px] uppercase tracking-[0.15em]">
    <Link
      to={readChapterUrl(chapterNumber)}
      className="border border-[var(--color-border)] px-3 py-1.5 hover:bg-[var(--color-ink)] hover:text-[var(--color-paper)] transition-colors"
    >
      Read chapter
    </Link>
    <GraphLink chapterNumber={chapterNumber} />
    <ExperienceLink chapterNumber={chapterNumber} />
  </div>
);
