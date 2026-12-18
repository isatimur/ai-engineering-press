
export const SAMPLE = {
  claimId: 'claims#4',
  lead: { videoId: 'am_oeAoUhew', start: '00:24:40.799' },
};

export function indexClaims(evidence) {
  const claims = new Map();
  for (const [chapter, list] of Object.entries(evidence)) {
    for (const c of list) {
      let entry = claims.get(c.claim_id);
      if (!entry) {
        entry = { id: c.claim_id, text: c.text, support: c.support_level, chapters: new Set(), anchors: new Map() };
        claims.set(c.claim_id, entry);
      }
      entry.chapters.add(Number(chapter));
      for (const a of c.anchors) entry.anchors.set(`${a.video_id}@${a.start}`, a);
    }
  }
  return claims;
}

export function buildSample(evidence) {
  const entry = indexClaims(evidence).get(SAMPLE.claimId);
  if (!entry) throw new Error(`sample claim ${SAMPLE.claimId} is not in evidence.json`);
  const anchors = [...entry.anchors.values()].map((a) => ({
    label: a.label,
    videoId: a.video_id,
    start: a.start,
    end: a.end,
    startSeconds: a.start_seconds,
    confidence: a.confidence,
    quote: a.quote,
  }));
  const lead = anchors.findIndex((a) => a.videoId === SAMPLE.lead.videoId && a.start === SAMPLE.lead.start);
  if (lead < 0) throw new Error(`lead anchor ${SAMPLE.lead.videoId} ${SAMPLE.lead.start} is not on ${SAMPLE.claimId}`);
  anchors.unshift(...anchors.splice(lead, 1));
  return {
    claimId: entry.id,
    number: Number(entry.id.split('#')[1]),
    text: entry.text,
    support: entry.support,
    chapters: [...entry.chapters].sort((x, y) => x - y),
    anchors,
  };
}

export function buildWeb(evidence) {
  const claims = [...indexClaims(evidence).values()];
  const chapterNumbers = Object.keys(evidence).map(Number).sort((x, y) => x - y);
  const pair = new Map();
  for (const c of claims) {
    const chs = [...c.chapters].sort((x, y) => x - y);
    for (let i = 0; i < chs.length; i++) {
      for (let j = i + 1; j < chs.length; j++) {
        const key = `${chs[i]}-${chs[j]}`;
        pair.set(key, (pair.get(key) ?? 0) + 1);
      }
    }
  }
  return {
    claims: claims.length,
    shared: claims.filter((c) => c.chapters.size > 1).length,
    chapters: chapterNumbers.map((n) => ({
      n,
      claims: claims.filter((c) => c.chapters.has(n)).length,
    })),
    links: [...pair.entries()]
      .map(([key, shared]) => {
        const [a, b] = key.split('-').map(Number);
        return { a, b, shared };
      })
      .sort((x, y) => x.a - y.a || x.b - y.b),
  };
}

export const PANEL_MODELS = ['DeepSeek Chat', 'Llama 3.3 70B', 'Qwen 2.5 72B'];

const DIM_LABELS = {
  humanness: 'Reads as human',
  usefulness: 'Useful to a practitioner',
  evidence_density: 'Evidence density',
  claim_defensibility: 'Claims hold up',
};

export function buildPanel(scores) {
  const dims = scores.run.dims
    .filter((d) => (scores.run.coverage[d]?.total ?? 0) > 0)
    .map((d) => ({
      id: d,
      label: DIM_LABELS[d] ?? d,
      score: scores.book[d],
      paragraphs: scores.run.coverage[d].total,
    }));
  return { models: PANEL_MODELS, runId: scores.run.run_id, dims };
}

export function buildExplainer({ book1, book2, scores }) {
  const webs = [];
  if (Object.keys(book1).length) webs.push({ book: 1, ...buildWeb(book1) });
  if (Object.keys(book2).length) webs.push({ book: 2, ...buildWeb(book2) });
  return { sample: buildSample(book1), webs, panel: buildPanel(scores) };
}
