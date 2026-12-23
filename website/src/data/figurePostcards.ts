export type PostcardBook = 'book1' | 'book2' | 'book3';

export type PostcardBar = { label: string; text: string; hot?: boolean };

export type PostcardFigure = {
  value: string;
  text: string;
  hot?: boolean;
  basis: string[];
};

export type Postcard = {
  book: PostcardBook;
  bookNo: 1 | 2 | 3;
  chapter: string;
  bookTitle: string;
  riddle: string;
  art: {
    wide: string;
    tall: string;
    alt: string;
  };
  back: {
    kicker: string;
    headline: [string, string];
    bars: PostcardBar[];
    barNote: PostcardFigure;
    stats: PostcardFigure[];
    sources: string;
  };
  quote: { text: string; by: string };
  stamp: {
    title: string[];
    cover: string;
    position: string;
    size: string;
  };
  postmarkRing: string;
  address: { to: string; from: string; at: string };
  theme?: { accent?: string; ink?: string; paper?: string; rule?: string };
};

export const postcardFor = (postcards: Postcard[], chapter: string): Postcard | undefined =>
  postcards.find((p) => p.chapter === chapter.padStart(2, '0'));
