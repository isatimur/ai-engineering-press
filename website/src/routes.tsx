import type { RouteRecord } from 'vite-react-ssg';
import { Outlet, ScrollRestoration } from 'react-router-dom';
import { Catalogue } from './pages/Catalogue';
import { VisualGuide } from './pages/VisualGuide';
import { Reader } from './pages/Reader';
import { Versions } from './pages/Versions';
import { Quality } from './pages/Quality';
import { Search } from './pages/Search';
import { Assess } from './pages/Assess';
import { Enterprise } from './pages/Enterprise';
import { Workshop } from './pages/Workshop';
import { ChapterDetail } from './pages/ChapterDetail';
import { RuChapterDetail, RuReader } from './pages/RuChapterDetail';
import { ruChapters, ruChapterPath } from './data/bookChaptersRu';
import { Books } from './pages/Books';
import { Press } from './pages/Press';
import { EvidenceGraphPage } from './pages/EvidenceGraphPage';
import { EvidenceReference } from './pages/EvidenceReference';
import { LedgersIndexPage } from './pages/LedgersIndexPage';
import { EventLedgerPage } from './pages/EventLedgerPage';
import { eventLedgerSlugs } from './lib/eventLedgers';
import { ConceptDetail } from './pages/ConceptDetail';
import { MapDetail } from './pages/MapDetail';
import { chapters, chapterParam } from './data/bookChapters';
import { SpadeHero } from './pages/SpadeHero';
import { manifest } from './lib/manifest';
import { SecondBookReader } from './pages/SecondBookReader';
import {
  SecondBookChapterDetail,
  SecondBookFigures,
  SecondBookGraph,
  secondBookChapterStaticPaths,
} from './pages/SecondBookChapterDetail';
import { ThirdBookReader } from './pages/ThirdBookReader';
import {
  ThirdBookChapterDetail,
  ThirdBookFigures,
  ThirdBookGraph,
  thirdBookChapterStaticPaths,
} from './pages/ThirdBookChapterDetail';

import { BookOneExcerpt, SecondBookExcerpt, ThirdBookExcerpt } from './pages/BookExcerpt';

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

export const homeFor = (hostname: string | undefined) =>
  hostname === PRESS_HOST ? <Press /> : <Catalogue />;

const Home = () => homeFor(typeof window === 'undefined' ? undefined : window.location.hostname);

export const routes: RouteRecord[] = [
  {
    path: '/',
    element: <Root />,
    children: [
      { index: true, element: <Home /> },
      { path: 'visual-guide', element: <VisualGuide /> },
      {
        path: 'visual-guide/concepts/:slug',
        element: <ConceptDetail />,
        getStaticPaths: () => manifest.concepts.map((c) => `visual-guide/concepts/${c.id}`),
      },
      {
        path: 'visual-guide/maps/:slug',
        element: <MapDetail />,
        getStaticPaths: () => manifest.maps.map((m) => `visual-guide/maps/${m.id}`),
      },
      { path: 'read', element: <Reader /> },
      { path: 'excerpt', element: <BookOneExcerpt /> },
      { path: 'books', element: <Books /> },
      { path: 'press', element: <Press /> },
      { path: 'read/graph', element: <EvidenceGraphPage /> },
      { path: 'evidence', element: <EvidenceReference /> },
      { path: 'ledgers', element: <LedgersIndexPage /> },
      {
        path: 'ledgers/:slug',
        element: <EventLedgerPage />,
        getStaticPaths: () => eventLedgerSlugs().map((slug) => `ledgers/${slug}`),
      },
      {
        path: 'read/:slug',
        element: <ChapterDetail />,
        getStaticPaths: () => chapters.map((c) => `read/${chapterParam(c)}`),
      },
      { path: 'ru/read', element: <RuReader /> },
      {
        path: 'ru/read/:slug',
        element: <RuChapterDetail />,
        getStaticPaths: () => ruChapters.map((c) => ruChapterPath(c).slice(1)),
      },
      { path: 'second-book', element: <SecondBookReader /> },
      { path: 'second-book/graph', element: <SecondBookGraph /> },
      { path: 'second-book/figures', element: <SecondBookFigures /> },
      { path: 'second-book/excerpt', element: <SecondBookExcerpt /> },
      {
        path: 'second-book/:slug',
        element: <SecondBookChapterDetail />,
        getStaticPaths: secondBookChapterStaticPaths,
      },
      { path: 'third-book', element: <ThirdBookReader /> },
      { path: 'third-book/graph', element: <ThirdBookGraph /> },
      { path: 'third-book/figures', element: <ThirdBookFigures /> },
      { path: 'third-book/excerpt', element: <ThirdBookExcerpt /> },
      {
        path: 'third-book/:slug',
        element: <ThirdBookChapterDetail />,
        getStaticPaths: thirdBookChapterStaticPaths,
      },
      { path: 'versions', element: <Versions /> },
      { path: 'quality', element: <Quality /> },
      { path: 'search', element: <Search /> },
      { path: 'assess', element: <Assess /> },
      { path: 'enterprise', element: <Enterprise /> },
      { path: 'workshop', element: <Workshop /> },
      { path: 'spade-hero', element: <SpadeHero /> },
      { path: '*', element: <Catalogue /> },
    ],
  },
];
