
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const websiteRoot = resolve(__dirname, '..');
const repoRoot = resolve(websiteRoot, '..');

const log = (...a) => console.log('[gen-data]', ...a);

const scriptsDir = join(repoRoot, '99_Meta', 'scripts');
if (!existsSync(scriptsDir)) {
  log(`repo scripts dir not found (${scriptsDir}) — using committed artifacts`);
  process.exit(0);
}

function findPython() {
  for (const bin of ['python3', 'python']) {
    const probe = spawnSync(bin, ['--version'], { encoding: 'utf8' });
    if (probe.status === 0) return bin;
  }
  return null;
}

const python = findPython();
if (!python) {
  log('no python interpreter available — using committed artifacts');
  process.exit(0);
}

const generators = [
  join(scriptsDir, 'build_versions.py'),
];

for (const script of generators) {
  if (!existsSync(script)) {
    log(`skip (not present yet): ${script}`);
    continue;
  }
  const r = spawnSync(python, [script], { cwd: repoRoot, encoding: 'utf8' });
  if (r.stdout) process.stdout.write(r.stdout);
  if (r.status !== 0) {
    log(`generator exited ${r.status}; keeping committed artifact`);
    if (r.stderr) log(r.stderr.trim().split('\n').slice(-3).join(' | '));
  }
}

process.exit(0);
