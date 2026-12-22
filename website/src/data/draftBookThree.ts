import { BOOK_THREE_TITLE, chaptersThree, chapterThreePath } from './bookChaptersThree';
import evidenceThree from '../evidence-3.json';
import type { EvidenceIndex } from '../EvidenceRail';
import { figuresThree } from './figuresThree';
import { bookThreeVideos } from './chapterVideos';
import { createDraftBook } from './draftBooks';
import { BOOK3_POSTCARDS } from './postcards/book3';

const texts = import.meta.glob('../content-3/chapter-*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

export const bookThree = createDraftBook({
  key: 'book3',
  title: BOOK_THREE_TITLE,
  label: 'Third Book (Draft)',
  chapters: chaptersThree,
  textOf: (chapterNumber) => texts[`../content-3/chapter-${chapterNumber}.md`],
  chapterPath: chapterThreePath,
  evidence: evidenceThree as EvidenceIndex,
  figures: figuresThree,
  postcards: BOOK3_POSTCARDS,
  videos: bookThreeVideos,
  libraryId: 'the-shape-of-the-work',
  theme: { accent: '#C2410C', paper: '#F7F1EA', ink: '#21160F' },
  description:
    'This book starts from one reframe: code generation was never the bottleneck. It follows the ' +
    'lifecycle once writing the code stops being the constraint — intent before specification, what a ' +
    'specification is for, plans sized to the context, and the two mechanisms through which a spec ' +
    'actually binds an agent. Then it turns to the gates: a judge that nearly doubled a benchmark score, ' +
    'gates that never object, and thirty commits that deployed nothing while every indicator said ' +
    'success. It ends at the review wall, the factory metaphor, and how much process a team really needs.',
});
