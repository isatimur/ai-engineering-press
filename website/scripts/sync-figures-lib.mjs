
import { readFile, writeFile, mkdir, stat } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join, resolve } from 'node:path';

async function fileHash(path) {
  return createHash('sha256').update(await readFile(path)).digest('hex');
}

async function copyIfDifferent(src, dst) {
  if (existsSync(dst)) {
    const [a, b] = await Promise.all([stat(src), stat(dst)]);
    if (a.size === b.size && (await fileHash(src)) === (await fileHash(dst))) return false;
  }
  await mkdir(dirname(dst), { recursive: true });
  await writeFile(dst, await readFile(src));
  return true;
}

function findFolder(repoRoot, folder) {
  let dir = repoRoot;
  for (let i = 0; i < 5; i++) {
    const candidate = join(dir, folder, 'figures.json');
    if (existsSync(candidate)) return dirname(candidate);
    const parent = resolve(dir, '..');
    if (parent === dir) break;
    dir = parent;
  }
  return null;
}

export async function syncFigures({ repoRoot, websiteRoot, folder, dataName, log }) {
  const root = findFolder(repoRoot, folder);
  if (!root) {
    log(`${folder}/figures.json not found - skipping figure sync (using committed copies)`);
    return;
  }
  const specSrc = join(root, 'figures.json');
  const spec = JSON.parse(await readFile(specSrc, 'utf8'));
  let copied = 0;
  let kept = 0;
  for (const fig of spec.figures) {
    const src = join(root, fig.file);
    if (!existsSync(src)) throw new Error(`figure ${fig.id}: ${fig.file} not found in ${folder}/`);
    (await copyIfDifferent(src, join(websiteRoot, 'public', folder, fig.file))) ? copied++ : kept++;
  }
  (await copyIfDifferent(specSrc, join(websiteRoot, 'src', 'data', dataName))) ? copied++ : kept++;
  log(`figures done. copied=${copied} kept=${kept} -> public/${folder}/ (${spec.figures.length} figures)`);
}
