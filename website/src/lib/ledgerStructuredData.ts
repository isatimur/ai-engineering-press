import { BOOK, SITE_ORIGIN } from '../data/book';
import { ledgerStats, listEventLedgers, type EventLedger } from './eventLedgers';

export const ledgersIndexJsonLd = () => {
  const ledgers = listEventLedgers();
  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'Fact-checked event ledgers',
    description:
      'Source-anchored claim ledgers from the AI Engineer practitioner corpus — every claim links to the exact second of the talk.',
    url: `${SITE_ORIGIN}/ledgers`,
    isPartOf: {
      '@type': 'Book',
      name: BOOK.title,
      url: `${SITE_ORIGIN}/`,
    },
    hasPart: ledgers.map((ledger) => ({
      '@type': 'CreativeWork',
      name: ledger.title,
      url: `${SITE_ORIGIN}/ledgers/${ledger.slug}`,
    })),
  };
};

export const eventLedgerJsonLd = (ledger: EventLedger) => {
  const stats = ledgerStats(ledger);
  return {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: ledger.title,
    description: `${stats.claims} source-anchored claims · ${ledger.subtitle}`,
    url: `${SITE_ORIGIN}/ledgers/${ledger.slug}`,
    author: { '@type': 'Organization', name: 'claims-ledger' },
    isPartOf: {
      '@type': 'CollectionPage',
      name: 'Fact-checked event ledgers',
      url: `${SITE_ORIGIN}/ledgers`,
    },
    citation: ledger.claims.flatMap((claim) =>
      claim.anchors.map((anchor) => ({
        '@type': 'CreativeWork',
        name: anchor.label,
        url: `https://www.youtube.com/watch?v=${anchor.video_id}&t=${anchor.start_seconds}s`,
      })),
    ),
  };
};
