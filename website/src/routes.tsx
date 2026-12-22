import type { RouteRecord } from 'vite-react-ssg';
import { Outlet, ScrollRestoration } from 'react-router-dom';
import { RouteError } from './components/RouteError';
import { SettingsProvider, AppLayout } from './context/SettingsContext';
import { GlossaryProvider } from './context/GlossaryProvider';
import { PRESS_ORIGIN } from './data/book';

const PRESS_HOST = new URL(PRESS_ORIGIN).hostname;

const Root = () => (
  <SettingsProvider>
    <AppLayout>
      <GlossaryProvider>
        <Outlet />
      </GlossaryProvider>
      <ScrollRestoration />
    </AppLayout>
  </SettingsProvider>
);

const onPressHost = () => typeof window !== 'undefined' && window.location.hostname === PRESS_HOST;

const loadPress = () => import('./pages/Press').then((m) => ({ Component: m.Press }));

const loadVersions = () => import('./pages/Versions').then((m) => ({ Component: m.Versions }));

const withoutPreloadLinks =
  <Page,>(load: () => Promise<Page>) =>
  () =>
    load();

export const routes: RouteRecord[] = [
  {
    path: '/',
    element: <Root />,
    errorElement: <RouteError />,
    children: [
      {
        index: true,
        lazy: () =>
          onPressHost() ? loadPress() : import('./pages/Catalogue').then((m) => ({ Component: m.Catalogue })),
      },
      { path: 'visual-guide', lazy: () => import('./pages/VisualGuide').then((m) => ({ Component: m.VisualGuide })) },
      {
        path: 'visual-guide/concepts/:slug',
        lazy: () =>
          import('./pages/ConceptDetail').then((m) => ({
            Component: m.ConceptDetail,
            getStaticPaths: m.conceptStaticPaths,
          })),
      },
      {
        path: 'visual-guide/maps/:slug',
        lazy: () =>
          import('./pages/MapDetail').then((m) => ({ Component: m.MapDetail, getStaticPaths: m.mapStaticPaths })),
      },
      { path: 'read', lazy: () => import('./pages/Reader').then((m) => ({ Component: m.Reader })) },
      { path: 'excerpt', lazy: () => import('./pages/BookExcerpt').then((m) => ({ Component: m.BookOneExcerpt })) },
      { path: 'books', lazy: () => import('./pages/Books').then((m) => ({ Component: m.Books })) },
      { path: 'press', lazy: () => import('./pages/Press').then((m) => ({ Component: m.Press })) },
      {
        path: 'read/graph',
        lazy: () => import('./pages/EvidenceGraphPage').then((m) => ({ Component: m.EvidenceGraphPage })),
      },
      {
        path: 'evidence',
        lazy: () => import('./pages/EvidenceReference').then((m) => ({ Component: m.EvidenceReference })),
      },
      {
        path: 'ledgers',
        lazy: () => import('./pages/LedgersIndexPage').then((m) => ({ Component: m.LedgersIndexPage })),
      },
      {
        path: 'ledgers/:slug',
        lazy: () =>
          import('./pages/EventLedgerPage').then((m) => ({
            Component: m.EventLedgerPage,
            getStaticPaths: m.eventLedgerStaticPaths,
          })),
      },
      {
        path: 'read/:slug',
        lazy: () =>
          import('./pages/ChapterDetail').then((m) => ({
            Component: m.ChapterDetail,
            getStaticPaths: m.chapterStaticPaths,
          })),
      },
      { path: 'ru/read', lazy: () => import('./pages/RuChapterDetail').then((m) => ({ Component: m.RuReader })) },
      {
        path: 'ru/read/:slug',
        lazy: () =>
          import('./pages/RuChapterDetail').then((m) => ({
            Component: m.RuChapterDetail,
            getStaticPaths: m.ruChapterStaticPaths,
          })),
      },
      {
        path: 'second-book',
        lazy: () => import('./pages/SecondBookReader').then((m) => ({ Component: m.SecondBookReader })),
      },
      {
        path: 'second-book/graph',
        lazy: () => import('./pages/SecondBookChapterDetail').then((m) => ({ Component: m.SecondBookGraph })),
      },
      {
        path: 'second-book/figures',
        lazy: () => import('./pages/SecondBookChapterDetail').then((m) => ({ Component: m.SecondBookFigures })),
      },
      {
        path: 'second-book/excerpt',
        lazy: () => import('./pages/BookExcerpt').then((m) => ({ Component: m.SecondBookExcerpt })),
      },
      {
        path: 'second-book/:slug',
        lazy: () =>
          import('./pages/SecondBookChapterDetail').then((m) => ({
            Component: m.SecondBookChapterDetail,
            getStaticPaths: m.secondBookChapterStaticPaths,
          })),
      },
      {
        path: 'third-book',
        lazy: () => import('./pages/ThirdBookReader').then((m) => ({ Component: m.ThirdBookReader })),
      },
      {
        path: 'third-book/graph',
        lazy: () => import('./pages/ThirdBookChapterDetail').then((m) => ({ Component: m.ThirdBookGraph })),
      },
      {
        path: 'third-book/figures',
        lazy: () => import('./pages/ThirdBookChapterDetail').then((m) => ({ Component: m.ThirdBookFigures })),
      },
      {
        path: 'third-book/excerpt',
        lazy: () => import('./pages/BookExcerpt').then((m) => ({ Component: m.ThirdBookExcerpt })),
      },
      {
        path: 'third-book/:slug',
        lazy: () =>
          import('./pages/ThirdBookChapterDetail').then((m) => ({
            Component: m.ThirdBookChapterDetail,
            getStaticPaths: m.thirdBookChapterStaticPaths,
          })),
      },
      { path: 'versions', lazy: withoutPreloadLinks(loadVersions) },
      { path: 'quality', lazy: () => import('./pages/Quality').then((m) => ({ Component: m.Quality })) },
      { path: 'search', lazy: () => import('./pages/Search').then((m) => ({ Component: m.Search })) },
      { path: 'assess', lazy: () => import('./pages/Assess').then((m) => ({ Component: m.Assess })) },
      { path: 'enterprise', lazy: () => import('./pages/Enterprise').then((m) => ({ Component: m.Enterprise })) },
      { path: 'workshop', lazy: () => import('./pages/Workshop').then((m) => ({ Component: m.Workshop })) },
      { path: 'spade-hero', lazy: () => import('./pages/SpadeHero').then((m) => ({ Component: m.SpadeHero })) },
      { path: '*', lazy: () => import('./pages/Catalogue').then((m) => ({ Component: m.Catalogue })) },
    ],
  },
];
