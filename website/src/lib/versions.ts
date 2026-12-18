import versionsRaw from '../data/versions.json';

export type VersionSource = 'git' | 'snapshot';

export type ChapterVersion = {
  version_id: string;
  source: VersionSource;
  ref: string | null;
  date: string;
  status: string;
  wordCount: number;
  message: string;
  corpus_snapshot_hash: string | null;
  content_ref: string;
};

export type ChapterVersions = {
  current_version_id: string;
  versions: ChapterVersion[];
};

export type VersionsManifest = {
  schema_version: number;
  source_mode: string;
  chapters: Record<string, ChapterVersions>;
};

export const versions = versionsRaw as VersionsManifest;

const contentLoaders = import.meta.glob('../data/versions/**/*.md', {
  query: '?raw',
  import: 'default',
}) as Record<string, () => Promise<string>>;

export const chapterNumbers = (): string[] => Object.keys(versions.chapters).sort();

export const versionsForChapter = (chapterNumber: string): ChapterVersion[] => {
  const padded = String(parseInt(chapterNumber, 10)).padStart(2, '0');
  return versions.chapters[padded]?.versions ?? [];
};

export const loadVersionContent = async (contentRef: string): Promise<string> => {
  const key = `../data/versions/${contentRef}`;
  const loader = contentLoaders[key];
  if (!loader) {
    throw new Error(`version content not found: ${contentRef}`);
  }
  return loader();
};
