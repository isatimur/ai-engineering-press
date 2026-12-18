export type BookFigure = {
  id: string;
  chapter: string;
  kind: 'opener' | 'inline';
  title: string;
  file: string;
  sectionHeading?: string;
  claimIds: string[];
  sources: string[];
  reviewed: boolean;
};

export type PlacedFigure = { sectionHeading: string; title: string; src: string };

export type FigureBook = {
  figures: BookFigure[];
  src: (fig: BookFigure) => string;
  opener: (chapter: string) => BookFigure | undefined;
  inline: (chapter: string) => PlacedFigure[];
};

export const stripWikilinks = (text: string): string =>
  text.replace(/\[\[[^\]|]+\|([^\]]+)\]\]/g, '$1').replace(/\[\[([^\]|]+)\]\]/g, '$1');

export const normaliseHeading = (text: string): string =>
  stripWikilinks(text).replace(/^#+\s*/, '').replace(/\s+/g, ' ').trim();

export const createFigureBook = (figures: BookFigure[], publicFolder: string): FigureBook => {
  const src = (fig: BookFigure) => `/${publicFolder}/${fig.file}`;
  return {
    figures,
    src,
    opener: (chapter) => figures.find((f) => f.chapter === chapter && f.kind === 'opener'),
    inline: (chapter) =>
      figures
        .filter((f) => f.chapter === chapter && f.kind === 'inline' && f.sectionHeading)
        .map((f) => ({ sectionHeading: f.sectionHeading as string, title: f.title, src: src(f) })),
  };
};
