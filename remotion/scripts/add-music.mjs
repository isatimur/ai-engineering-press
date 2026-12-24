#!/usr/bin/env node
import { execFileSync } from 'node:child_process';
import { existsSync, renameSync } from 'node:fs';
import { join } from 'node:path';

const ROOT = join(import.meta.dirname, '..');

const seconds = (file) =>
  parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file], { encoding: 'utf8' }));

export const addMusic = (book, mp4) => {
  const track = join(ROOT, 'public', 'music', `book${book}.m4a`);
  if (!existsSync(track)) throw new Error(`no track for book ${book}: ${track}`);
  const video = seconds(mp4);
  const tempo = Math.min(1, Math.max(0.5, 30.5 / video)).toFixed(4);
  const fadeOut = (video - 1.8).toFixed(2);
  const tmp = mp4.replace(/\.mp4$/, '.music.tmp.mp4');
  execFileSync('ffmpeg', [
    '-loglevel', 'error', '-y', '-i', mp4, '-i', track,
    '-filter_complex',
    `[1:a]atempo=${tempo},atrim=0:${video},afade=t=in:d=0.6,afade=t=out:st=${fadeOut}:d=1.8,loudnorm=I=-18:TP=-1.5:LRA=11,aresample=48000[a]`,
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ac', '2',
    '-movflags', '+faststart', '-shortest', tmp,
  ]);
  renameSync(tmp, mp4);
};

export const addMusicUnderVoice = (book, mp4, voice) => {
  const track = join(ROOT, 'public', 'music', `book${book}.m4a`);
  for (const file of [track, voice]) if (!existsSync(file)) throw new Error(`missing audio: ${file}`);
  const video = seconds(mp4);
  const fadeOut = (video - 1.8).toFixed(2);
  const tmp = mp4.replace(/\.mp4$/, '.music.tmp.mp4');
  execFileSync('ffmpeg', [
    '-loglevel', 'error', '-y', '-i', mp4, '-i', track, '-i', track, '-i', voice,
    '-filter_complex',
    [
      '[1:a][2:a]acrossfade=d=3[loop]',
      `[loop]atrim=0:${video},afade=t=in:d=0.6,afade=t=out:st=${fadeOut}:d=1.8,loudnorm=I=-24:TP=-3:LRA=11,aresample=48000[bed]`,
      '[3:a]aresample=48000,asplit=2[voice][key]',
      '[bed][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[low]',
      '[low][voice]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=0[a]',
    ].join(';'),
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ac', '2',
    '-movflags', '+faststart', '-shortest', tmp,
  ]);
  renameSync(tmp, mp4);
};

if (import.meta.url === `file://${process.argv[1]}`) {
  const [book, ...files] = process.argv.slice(2);
  if (!/^[123]$/.test(book ?? '') || files.length === 0) {
    console.error('usage: add-music.mjs <1|2|3> <file.mp4> [...]');
    process.exit(1);
  }
  for (const f of files) {
    addMusic(book, f);
    console.log(`music: ${f}`);
  }
}
