
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { build } from 'esbuild';
import { wordCountModule } from './word-count.mjs';

const websiteRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const log = (...a) => console.log('[gen-catalog]', ...a);

const wordCounts = {
  name: 'word-counts',
  setup(b) {
    b.onResolve({ filter: /\.md\?words$/ }, (args) => ({
      path: resolve(args.resolveDir, args.path.replace(/\?words$/, '')),
      namespace: 'word-counts',
    }));
    b.onLoad({ filter: /.*/, namespace: 'word-counts' }, (args) => ({
      contents: wordCountModule(args.path),
    }));
  },
};

const outDir = mkdtempSync(join(tmpdir(), 'gen-catalog-'));
const outFile = join(outDir, 'catalog.mjs');
let catalog;
let pressLlms;
try {
  await build({
    entryPoints: [resolve(websiteRoot, 'src/lib/catalog.ts')],
    bundle: true,
    platform: 'node',
    format: 'esm',
    outfile: outFile,
    plugins: [wordCounts],
    logLevel: 'warning',
  });
  const mod = await import(pathToFileURL(outFile).href);
  catalog = mod.buildCatalog();
  pressLlms = mod.pressLlmsTxt(catalog);
} finally {
  rmSync(outDir, { recursive: true, force: true });
}

if (!catalog?.books?.length) throw new Error('gen-catalog: buildCatalog() returned no books');
for (const book of catalog.books) {
  if (book.chapters.length === 0 && book.maturity !== 'early') {
    throw new Error(`gen-catalog: ${book.id} has no chapters — is it missing from BOOK_SOURCES?`);
  }
}

writeFileSync(resolve(websiteRoot, 'public/catalog.json'), `${JSON.stringify(catalog, null, 2)}\n`);
writeFileSync(resolve(websiteRoot, 'public/llms-press.txt'), pressLlms);

const chapterCount = catalog.books.reduce((n, b) => n + b.chapters.length, 0);
const videoCount = catalog.books.reduce((n, b) => n + b.chapters.filter((c) => c.video).length, 0);
log(`wrote public/catalog.json: ${catalog.books.length} books, ${chapterCount} chapters, ${videoCount} videos`);
log('wrote public/llms-press.txt');
