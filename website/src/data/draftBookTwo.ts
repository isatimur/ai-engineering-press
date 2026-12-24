import { BOOK_TWO_TITLE, chaptersTwo, chapterTwoPath } from './bookChaptersTwo';
import evidenceTwo from '../evidence-2.json';
import type { EvidenceIndex } from '../EvidenceRail';
import { figuresTwo } from './figuresTwo';
import { bookTwoVideos } from './chapterVideos';
import { bookTwoRecordings } from './draftAudio';
import { createDraftBook } from './draftBooks';
import { BOOK2_POSTCARDS } from './postcards/book2';

const texts = import.meta.glob('../content-2/chapter-*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

export const bookTwo = createDraftBook({
  key: 'book2',
  title: BOOK_TWO_TITLE,
  label: 'Second Book (Draft)',
  chapters: chaptersTwo,
  textOf: (chapterNumber) => texts[`../content-2/chapter-${chapterNumber}.md`],
  chapterPath: chapterTwoPath,
  evidence: evidenceTwo as EvidenceIndex,
  figures: figuresTwo,
  postcards: BOOK2_POSTCARDS,
  videos: bookTwoVideos,
  recordings: bookTwoRecordings,
  libraryId: 'the-model-layer-and-the-long-tail',
  theme: { accent: '#0F6B63', paper: '#EDF3F0', ink: '#0E1F1C' },
  description:
    'Part I is the model layer: why model-building moved from pre-training to post-training and ' +
    'reinforcement learning, why serving a model is where the cost and the latency live, and why the ' +
    'frontier is now crowded rather than a two-lab race. Part II is the long tail: speech, media, ' +
    'perception and action converging on one LLM-shaped design; robotics, where the physical world adds ' +
    'constraints the standard harness never has to handle; regulated domains, which need a different ' +
    'engineering posture; and creative, education and game work, which keeps the model in a narrow lane ' +
    'while structured systems hold the ground truth. The last chapter puts the two ' +
    'together: capability consolidates, accountability does not.',
});
