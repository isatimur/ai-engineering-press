import { bookThree } from '../data/draftBookThree';
import { DraftBookChapterPage } from './DraftBookChapterPage';
import { DraftBookGraphPage } from './DraftBookGraphPage';
import { DraftBookFiguresPage } from './DraftBookFiguresPage';

export const ThirdBookChapterDetail = () => <DraftBookChapterPage book={bookThree} />;
export const ThirdBookGraph = () => <DraftBookGraphPage book={bookThree} />;
export const ThirdBookFigures = () => <DraftBookFiguresPage book={bookThree} />;

export const thirdBookChapterStaticPaths = (): string[] =>
  bookThree.chapters.map((c) => `third-book/${c.slug}`);
