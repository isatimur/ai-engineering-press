#!/usr/bin/env node
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { SCENE_DURATIONS } from '../src/draft/spec.ts';

const ROOT = join(import.meta.dirname, '..');
const FPS = 30;
const MODEL = 'eleven_v4';
const VOICE_GEORGE = 'JBFqnCBsd6RMkjVDRZzb';
const LEAD_IN_SECONDS = 0.35;
const TAIL_SECONDS = 0.4;

const name = process.argv[2];
if (!/^book[23]-\d\d$/.test(name ?? '')) {
  console.error('usage: ELEVENLABS_API_KEY=... narrate-explainer.mjs <book2-03>');
  process.exit(1);
}

const { spec } = await import(pathToFileURL(join(ROOT, 'src', 'draft', 'specs', `${name}.ts`)).href);
if (!spec.narration) throw new Error(`${name} has no narration`);
const scenes = Object.keys(SCENE_DURATIONS).map((scene) => spec.narration[scene]);
const script = scenes.map((s) => s.line).join('\n\n');

const recordTake = async () => {
  const cache = join(ROOT, 'out', 'narration', `${name}.json`);
  if (existsSync(cache)) {
    const saved = JSON.parse(readFileSync(cache, 'utf8'));
    if (saved.script === script) return saved;
  }
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) throw new Error('ELEVENLABS_API_KEY is not set');
  const response = await fetch(
    `https://api.elevenlabs.io/v1/text-to-speech/${VOICE_GEORGE}/with-timestamps?output_format=mp3_44100_128`,
    {
      method: 'POST',
      headers: { 'xi-api-key': key, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: script, model_id: MODEL }),
    },
  );
  if (!response.ok) throw new Error(`ElevenLabs answered ${response.status}`);
  const take = { script, ...(await response.json()) };
  mkdirSync(join(ROOT, 'out', 'narration'), { recursive: true });
  writeFileSync(cache, JSON.stringify(take));
  return take;
};

const take = await recordTake();
const raw = join(ROOT, 'out', 'narration', `${name}.raw.mp3`);
writeFileSync(raw, Buffer.from(take.audio_base64, 'base64'));

const { characters, character_start_times_seconds: starts, character_end_times_seconds: ends } = take.alignment;
const spoken = characters.join('');
const filters = [];
const tooLong = [];
let cursor = 0;
let sceneStart = 0;
scenes.forEach(({ frames, line }, i) => {
  const at = spoken.indexOf(line, cursor);
  if (at < 0) throw new Error(`line not found in the recording: ${line}`);
  cursor = at + line.length;
  const from = Math.max(0, starts[at] - 0.05);
  const to = ends[cursor - 1] + 0.1;
  const needed = Math.ceil((LEAD_IN_SECONDS + to - from + TAIL_SECONDS) * FPS);
  if (needed > frames) tooLong.push(`${line} needs ${needed} frames, has ${frames}`);
  const delay = Math.round((sceneStart + LEAD_IN_SECONDS) * 1000);
  filters.push(`[0:a]atrim=${from}:${to},asetpts=PTS-STARTPTS,aresample=48000,adelay=${delay}:all=1[s${i}]`);
  sceneStart += frames / FPS;
});
if (tooLong.length) throw new Error(`scenes too short:\n${tooLong.join('\n')}`);

const labels = scenes.map((_, i) => `[s${i}]`).join('');
filters.push(`${labels}amix=inputs=${scenes.length}:normalize=0,apad=whole_dur=${sceneStart},loudnorm=I=-16:TP=-2[a]`);
const out = join(ROOT, 'public', 'narration', `${name}.m4a`);
mkdirSync(join(ROOT, 'public', 'narration'), { recursive: true });
execFileSync('ffmpeg', [
  '-loglevel', 'error', '-y', '-i', raw, '-filter_complex', filters.join(';'),
  '-map', '[a]', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-t', String(sceneStart), out,
]);
console.log(`${out}: ${sceneStart} s, ${script.length} characters`);
