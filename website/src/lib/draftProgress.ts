const keyFor = (bookKey: string) => `${bookKey}:reader:last-chapter`;

export const saveDraftLastChapter = (bookKey: string, slug: string): void => {
  try {
    localStorage.setItem(keyFor(bookKey), slug);
  } catch {
  }
};

export const loadDraftLastChapter = (bookKey: string): string | null => {
  try {
    return localStorage.getItem(keyFor(bookKey));
  } catch {
    return null;
  }
};
