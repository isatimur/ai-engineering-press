import { chapters, type ChapterWithText } from './bookChapters';
import { hasRu, ruWordCount } from './ruEdition';
import { inlineFigsForChapter, type InlineDiagram } from '../lib/manifest';
import ruTitles from './diagram-titles-ru.json';

const files = import.meta.glob('../content/ru/chapter-*.md', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

const PROMISE_RU: Record<string, string> = {
  '01': 'Главный переход — не удобнее чат, а надёжное делегированное исполнение.',
  '02': 'Почему основы, суждение, ремесло и ограничения становятся ценнее.',
  '03': 'Как подготовленная среда делает агентов полезными и не пропускает халтуру.',
  '04': 'Доверие в продакшене дают циклы измерений, а не ощущения.',
  '05': 'Поиск, память и слои знаний как полноценная часть архитектуры.',
  '06': 'Надёжные агенты, воспроизведение и снимки, и почему автономии нужна архитектура.',
  '07': 'Делегированным полномочиям нужны границы, журнал аудита и настоящий контроль.',
  '08': 'Что голос, задержка и очерёдность реплик говорят о продакшен-ИИ.',
  '09': 'Как меняются команды и стимулы, когда ИИ становится частью штата.',
  '10': 'Принципы, которые переживут смену инструментов: контекст, оценки, контроль и вкус.',
};

const titleFrom = (md: string, fallback: string) => {
  const h1 = md.match(/^#\s+(.+)$/m)?.[1];
  return h1 ? h1.replace(/^Глава\s+\d+\s*[—–-]\s*/, '').trim() : fallback;
};

export const ruChapters: ChapterWithText[] = chapters.filter(hasRu).map((c) => {
  const content = files[`../content/ru/chapter-${c.number}.md`];
  return {
    ...c,
    title: titleFrom(content, c.title),
    seoTitle: undefined,
    promise: PROMISE_RU[c.number] ?? c.promise,
    content,
    wordCount: ruWordCount(c),
  };
});

export const ruChapterByParam = (param: string): ChapterWithText | undefined =>
  ruChapters.find((c) => `${c.number}-${c.slug}` === param);

export const ruFigSrc = (sourceFile: string): string =>
  `/diagrams/ru/${sourceFile.replace(/\.excalidraw$/, '.ru.png')}`;

const RU_TITLES = ruTitles as Record<string, string>;

export const ruInlineFigs = (chapter: string): InlineDiagram[] =>
  inlineFigsForChapter(chapter)
    .filter((f) => f.sourceFile in RU_TITLES)
    .map((f) => ({ ...f, src: ruFigSrc(f.sourceFile), title: RU_TITLES[f.sourceFile] }));

export const ruOverview = (chapter: string): { src: string; title: string } | undefined => {
  const n = Number(chapter);
  const key = Object.keys(RU_TITLES).find((k) => new RegExp(`^\\d\\d-chapter${n}-`).test(k));
  return key ? { src: ruFigSrc(key), title: RU_TITLES[key] } : undefined;
};
