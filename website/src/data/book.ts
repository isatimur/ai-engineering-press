export const BOOK_ORIGIN = 'https://fromcopilottocolleague.com';
export const PRESS_ORIGIN = 'https://aiepress.com';

export const SITE_ORIGIN = BOOK_ORIGIN;

export const PRESS_HOME_PATH = '/press';

export const PRESS_PATH_PREFIXES = [PRESS_HOME_PATH, '/books', '/second-book', '/third-book'];

export const isPressPath = (path: string): boolean =>
  PRESS_PATH_PREFIXES.some((p) => path === p || path.startsWith(`${p}/`));

export const publicUrl = (path: string): string => {
  if (path === PRESS_HOME_PATH) return `${PRESS_ORIGIN}/`;
  return `${isPressPath(path) ? PRESS_ORIGIN : BOOK_ORIGIN}${path}`;
};

export const absoluteUrl = (urlOrPath: string): string =>
  urlOrPath.startsWith('http') ? urlOrPath : publicUrl(urlOrPath);

export type Book = {
  id: string;
  title: string;
  subtitle: string;
  authors: string[];
  coverImage: string;
  spineColor: string;
  category: string;
};

export const BOOK: Book = {
  id: 'from-copilot-to-colleague',
  title: 'From Copilot to Colleague',
  subtitle: 'How AI Engineering Turns Models into Dependable Systems',
  authors: ['Timur Isachenko'],
  coverImage: '/covers/from-copilot-to-colleague.png',
  spineColor: '#3B2F20',
  category: 'AI Engineering',
};

export const authorsLine = BOOK.authors.join(' & ');

export const authorsSpineLine = BOOK.authors.map((a) => a.split(' ').slice(-1)[0]).join(' \u00b7 ');
