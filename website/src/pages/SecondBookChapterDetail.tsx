import { bookTwo } from '../data/draftBookTwo';
import { DraftBookChapterPage } from './DraftBookChapterPage';
import { DraftBookGraphPage } from './DraftBookGraphPage';
import { DraftBookFiguresPage } from './DraftBookFiguresPage';

export const SecondBookChapterDetail = () => <DraftBookChapterPage book={bookTwo} />;
export const SecondBookGraph = () => <DraftBookGraphPage book={bookTwo} />;
export const SecondBookFigures = () => <DraftBookFiguresPage book={bookTwo} />;

export const secondBookChapterStaticPaths = (): string[] =>
  bookTwo.chapters.map((c) => `second-book/${c.slug}`);
