#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from html import unescape
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
TRANSCRIPT_DIR = ROOT / "99_Meta" / "transcripts"
BATCH_DIR = ROOT / "99_Meta" / "batches"
VIDEO_DIR = ROOT / "01_Videos"
THEME_DIR = ROOT / "02_Themes"
META_DIR = ROOT / "99_Meta"
BOOK_IDEAS_DIR = ROOT / "05_Book_Ideas"
CORPUS_STATS_PATH = META_DIR / "Corpus Stats.md"
VIDEO_INVENTORY_PATH = META_DIR / "Video Inventory.md"
INVENTORY_DEFAULT = "/tmp/ai-engineer-videos.jsonl"


@dataclass
class Video:
    id: str
    title: str
    url: str
    description: str
    duration_string: str
    duration_seconds: int | None
    playlist_index: int | None
    view_count: int | None


@dataclass
class NoteRecord:
    note_name: str
    title: str
    playlist_index: int
    themes: list[str]
    transcript_status: str
    summary: str


THEME_RULES = [
    ("Coding Agents", ["coding agent", "claude code", "copilot", "cursor", "windsurf", "code mode", "code quality", "spec-driven", "software engineering", "ide", "developer workflow", "refactor", "code review", "legacy code"]),
    ("Agent Architecture", ["agent", "orchestration", "workflow", "durable", "autonomy", "planning", "subagent", "multi-agent", "agent swarm", "stateful"]),
    ("Evals & Reliability", ["eval", "benchmark", "judge", "reliability", "quality", "measurement", "verify", "observability", "test driven", "metrics"]),
    ("MCP & Tooling", ["mcp", "model context protocol", "tool calling", "tools", "skill", "runtime", "sdk"]),
    ("Voice & Realtime", ["voice", "realtime", "audio", "speech", "latency", "interrupt", "tts"]),
    ("RAG & Retrieval", ["rag", "retrieval", "search", "knowledge graph", "graphrag", "memory", "context engineering", "context window"]),
    ("Models & Inference", ["model", "inference", "gemma", "gemini", "rl", "reasoning", "fine-tuning", "quantization", "open model", "serving", "gpu"]),
    ("Org Design & Leadership", ["leadership", "manager", "cto", "company", "team", "roi", "agile", "enterprise", "org", "product", "adoption"]),
    ("Security & Guardrails", ["security", "guardrail", "sandbox", "oauth", "auth", "trustworthy", "secure", "privacy", "compliance", "red team"]),
]


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")[:90]


def safe_yaml(value: str) -> str:
    value = value.replace('"', '\\"')
    return f'"{value}"'


def load_inventory(path: Path, limit: int | None = None) -> list[Video]:
    videos: list[Video] = []
    with path.open() as f:
        for line in f:
            row = json.loads(line)
            videos.append(
                Video(
                    id=row["id"],
                    title=row.get("title") or row["id"],
                    url=row.get("webpage_url") or row.get("url") or f"https://www.youtube.com/watch?v={row['id']}",
                    description=row.get("description") or "",
                    duration_string=row.get("duration_string") or "",
                    duration_seconds=int(row["duration"]) if row.get("duration") else None,
                    playlist_index=row.get("playlist_index"),
                    view_count=row.get("view_count"),
                )
            )
            if limit and len(videos) >= limit:
                break
    return videos


def ensure_dirs() -> None:
    for path in [TRANSCRIPT_DIR / "raw", TRANSCRIPT_DIR / "plain", BATCH_DIR, VIDEO_DIR, THEME_DIR, BOOK_IDEAS_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


class TranscriptFetchBlocked(RuntimeError):
    pass


_TRANSIENT = (
    "http error 429",
    "too many requests",
    "http error 403",
    "http error 5",
    "temporary failure",
    "timed out",
    "connection reset",
    "unable to download video subtitles",
)


def _is_transient(stderr: str) -> bool:
    low = (stderr or "").lower()
    return any(sig in low for sig in _TRANSIENT)


_NO_SUBTITLES = (
    "has no subtitles",
    "there are no subtitles",
    "no subtitles for the requested languages",
    "requested subtitles are not available",
)


def _says_no_subtitles(stderr: str) -> bool:
    low = (stderr or "").lower()
    return any(sig in low for sig in _NO_SUBTITLES)


def fetch_transcript(video: Video) -> tuple[str, Path | None, Path | None]:
    raw_base = TRANSCRIPT_DIR / "raw" / video.id
    existing_vtt = list(raw_base.parent.glob(f"{video.id}*.vtt"))
    if not existing_vtt:
        cmd = [
            shutil.which("yt-dlp") or "yt-dlp",
            "--skip-download",
            "--write-auto-subs",
            "--sub-langs",
            "en,en-orig",
            "--sub-format",
            "vtt",
            "--sleep-requests", os.environ.get("INGEST_SLEEP_REQUESTS", "2"),
            "--sleep-subtitles", os.environ.get("INGEST_SLEEP_SUBTITLES", "3"),
            "--retries", "2",
            "--extractor-retries", "1",
            "--retry-sleep", "exp=3:20",
            "--output",
            str(raw_base) + ".%(ext)s",
            video.url,
        ]
        attempts = int(os.environ.get("INGEST_ATTEMPTS", "2"))
        for attempt in range(1, attempts + 1):
            proc = run(cmd, cwd=ROOT)
            if proc.returncode == 0 or not _is_transient(proc.stderr):
                break
            if attempt < attempts:
                wait = 10 * attempt
                print(f"[ingest] {video.id}: transient failure, waiting {wait}s "
                      f"(attempt {attempt}/{attempts})")
                time.sleep(wait)
        if proc.returncode != 0:
            if _says_no_subtitles(proc.stderr):
                return "unavailable", None, None
            tail = (proc.stderr or "").strip().splitlines()
            blocked = (f"{video.id}: captions not retrievable right now"
                       + (f" ({tail[-1][:160]})" if tail else ""))
            if _is_transient(proc.stderr) and os.environ.get("INGEST_AUDIO_FALLBACK") == "1":
                print(f"[ingest] {video.id}: captions rate-limited; transcribing audio")
                transcribe_audio(video, raw_base.parent / f"{video.id}.en.vtt", blocked)
            else:
                raise TranscriptFetchBlocked(blocked + ". No note written; re-run this batch later.")
        existing_vtt = list(raw_base.parent.glob(f"{video.id}*.vtt"))
    preferred = None
    for suffix in [".en-orig.vtt", ".en.vtt"]:
        candidate = raw_base.parent / f"{video.id}{suffix}"
        if candidate.exists():
            preferred = candidate
            break
    if not preferred:
        raise TranscriptFetchBlocked(
            f"{video.id}: yt-dlp reported success but wrote no .en/.en-orig "
            f"subtitle file. Treating as retryable, not as 'no captions'. "
            f"No note written; re-run this batch later."
        )
    if preferred.name.endswith(".en-orig.vtt"):
        transcript_status = "auto_en_orig"
    elif WHISPER_MARK in preferred.read_text(errors="ignore")[:400]:
        transcript_status = "whisper"
    else:
        transcript_status = "auto_en"
    plain_path = TRANSCRIPT_DIR / "plain" / f"{video.id}.txt"
    if not plain_path.exists():
        plain_text = vtt_to_text(preferred.read_text(errors="ignore"))
        plain_path.write_text(plain_text)
    return transcript_status, preferred, plain_path


WHISPER_MODEL = os.environ.get("INGEST_WHISPER_MODEL", "mlx-community/whisper-large-v3-turbo")
WHISPER_MARK = "NOTE transcript_source: whisper"
MIN_WHISPER_WORDS = 300


def _vtt_ts(seconds: float) -> str:
    h, rem = divmod(max(seconds, 0.0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def whisper_vtt(segments: list[dict], model: str) -> str:
    out = ["WEBVTT", "", f"{WHISPER_MARK} ({model}, local, from the talk's audio)", ""]
    for seg in segments:
        words = [w for w in seg.get("words") or [] if w.get("word", "").strip()]
        if not words:
            continue
        out.append(f"{_vtt_ts(seg['start'])} --> {_vtt_ts(seg['end'])}")
        out.append("".join(f"<{_vtt_ts(w['start'])}><c>{w['word']}</c>" for w in words))
        out.append("")
    return "\n".join(out)


def looks_like_a_talk(segments: list[dict]) -> bool:
    words = [w["word"].strip().lower() for s in segments for w in s.get("words") or []]
    if len(words) < MIN_WHISPER_WORDS:
        return False
    texts = [s.get("text", "").strip().lower() for s in segments if s.get("text", "").strip()]
    run = longest = 1
    for a, b in zip(texts, texts[1:]):
        run = run + 1 if a == b else 1
        longest = max(longest, run)
    return longest < 8


def transcribe_audio(video: Video, vtt_path: Path, blocked: str) -> Path:
    def fail(why: str) -> TranscriptFetchBlocked:
        return TranscriptFetchBlocked(f"{blocked}; audio fallback failed: {why}. "
                                      "No note written; re-run this batch later.")
    try:
        import mlx_whisper
    except ImportError:
        raise fail("mlx_whisper is not installed") from None
    with tempfile.TemporaryDirectory() as tmp:
        proc = run([shutil.which("yt-dlp") or "yt-dlp", "-f", "bestaudio[ext=m4a]/bestaudio",
                    "--sleep-requests", os.environ.get("INGEST_SLEEP_REQUESTS", "2"),
                    "--retries", "2", "--extractor-retries", "1",
                    "-o", str(Path(tmp) / "audio.%(ext)s"), video.url])
        audio = sorted(Path(tmp).glob("audio.*"))
        if proc.returncode != 0 or not audio:
            tail = (proc.stderr or "").strip().splitlines()
            raise fail(tail[-1][:160] if tail else "no audio file")
        try:
            result = mlx_whisper.transcribe(str(audio[0]), path_or_hf_repo=WHISPER_MODEL,
                                            language="en", word_timestamps=True,
                                            condition_on_previous_text=False)
        except Exception as exc:
            raise fail(f"transcription error: {exc}") from None
    segments = result.get("segments") or []
    if not looks_like_a_talk(segments):
        raise fail("transcript too short or looping")
    vtt_path.write_text(whisper_vtt(segments, WHISPER_MODEL), encoding="utf-8")
    return vtt_path


def vtt_to_text(vtt: str) -> str:
    lines = []
    seen = set()
    for raw_line in vtt.splitlines():
        line = raw_line.strip()
        if not line or line == "WEBVTT" or line.startswith("Kind:") or line.startswith("Language:"):
            continue
        if line.startswith("NOTE"):
            continue
        if "-->" in line:
            continue
        if re.match(r"^\d+$", line):
            continue
        line = re.sub(r"<\d{2}:\d{2}:\d{2}\.\d{3}><c>", " ", line)
        line = re.sub(r"<\d{2}:\d{2}\.\d{3}><c>", " ", line)
        line = re.sub(r"</?c>", "", line)
        line = re.sub(r"<[^>]+>", "", line)
        line = unescape(line)
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        if line in seen:
            continue
        seen.add(line)
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def first_paragraph(description: str) -> str:
    text = description.replace("\r", "")
    text = re.sub(r"https?://\S+", "", text)
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    candidates: list[str] = []
    for block in blocks:
        if re.search(r"speaker info|timestamps|follow|subscribe|chapters", block, re.I):
            continue
        if block.startswith("-"):
            continue
        candidates.append(block)
    if not candidates:
        candidates = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("-")]
    return candidates[0] if candidates else ""


def summarize(video: Video, transcript_text: str | None) -> str:
    desc = first_paragraph(video.description)
    title = video.title
    speaker_hint = ""
    m = re.search(r"[—-]\s*([^,]+)", title)
    if m:
        speaker_hint = m.group(1).strip()

    summary = []
    if speaker_hint:
        summary.append(f"{speaker_hint} shares a practical take on {re.sub(r'\s*[—-].*$', '', title).strip().rstrip('.')}.")
    else:
        summary.append(f"A practical talk on {re.sub(r'\s*[—-].*$', '', title).strip().rstrip('.')}.")

    if desc:
        desc_sentence = re.split(r"(?<=[.!?])\s+", desc.strip())[0].strip()
        if len(desc_sentence) > 220:
            desc_sentence = desc_sentence[:217].rstrip() + "..."
        summary.append(desc_sentence)

    if transcript_text:
        low = transcript_text.lower()[:4000]
        cues = []
        cue_map = [
            ("agent", "focuses on agent design and orchestration"),
            ("eval", "emphasizes evaluation and measurement"),
            ("mcp", "touches MCP and tool integration"),
            ("voice", "includes voice / realtime system concerns"),
            ("inference", "covers model serving or inference tradeoffs"),
            ("production", "keeps returning to production-grade engineering"),
            ("enterprise", "frames the problem through enterprise constraints"),
            ("code", "connects the topic back to software engineering practice"),
        ]
        for needle, phrase in cue_map:
            if needle in low and phrase not in cues:
                cues.append(phrase)
        if cues:
            summary.append("Key angle: " + "; ".join(cues[:2]) + ".")
    return " ".join(summary)


def transcript_excerpt(transcript_text: str | None, max_chars: int = 700) -> str:
    if not transcript_text:
        return "Transcript unavailable."
    text = re.sub(r"\s+", " ", transcript_text).strip()
    excerpt = text[:max_chars].rsplit(" ", 1)[0].strip()
    return excerpt + ("..." if len(text) > len(excerpt) else "")


def detect_themes(video: Video, transcript_text: str | None) -> list[str]:
    hay = f"{video.title}\n{video.description}\n{transcript_text or ''}".lower()
    themes = [name for name, needles in THEME_RULES if any(n in hay for n in needles)]
    return themes[:3] or ["General AI Engineering"]


_NOTE_NUMBER = re.compile(r"^(\d+)-")


def next_note_number(video_dir: Path) -> int:
    numbers = [int(m.group(1)) for p in video_dir.glob("*.md")
               if (m := _NOTE_NUMBER.match(p.name))]
    return max(numbers, default=0) + 1


def number_at_write_time(video: Video, video_dir: Path) -> Video:
    nxt = next_note_number(video_dir)
    if video.playlist_index is not None and video.playlist_index > nxt:
        return replace(video, playlist_index=nxt)
    return video


def write_note(video: Video, transcript_status: str, plain_path: Path | None) -> Path:
    transcript_text = plain_path.read_text(errors="ignore") if plain_path and plain_path.exists() else None
    themes = detect_themes(video, transcript_text)
    slug = slugify(video.title)
    note_path = VIDEO_DIR / f"{video.playlist_index:03d}-{video.id}-{slug}.md"
    transcript_rel = plain_path.relative_to(ROOT).as_posix() if plain_path and plain_path.exists() else ""
    summary = summarize(video, transcript_text)
    excerpt = transcript_excerpt(transcript_text)

    content = f"""---
video_id: {video.id}
playlist_index: {video.playlist_index}
title: {safe_yaml(video.title)}
channel: "AI Engineer"
url: {safe_yaml(video.url)}
duration: {safe_yaml(video.duration_string)}
duration_seconds: {video.duration_seconds if video.duration_seconds is not None else 'null'}
view_count: {video.view_count if video.view_count is not None else 'null'}
transcript_status: {transcript_status}
transcript_path: {safe_yaml(transcript_rel)}
themes:
"""
    for theme in themes:
        content += f"  - {safe_yaml(theme)}\n"
    content += f"""ingested_at: {datetime.now(timezone.utc).replace(microsecond=0).isoformat()}
source_inventory: {safe_yaml(INVENTORY_DEFAULT)}
summary: {safe_yaml(summary)}
---

# {video.title}

## Summary
{summary}

## Why it matters
- Helps map the current AI engineering landscape into reusable patterns, tradeoffs, and case studies.
- Useful as raw material for theme synthesis and future book chapters.

## Metadata
- Video: {video.url}
- Duration: {video.duration_string}
- Playlist index: {video.playlist_index}
- Transcript status: `{transcript_status}`

## Theme hooks
"""
    for theme in themes:
        content += f"- [[{theme}]]\n"
    content += f"""

## Transcript excerpt
> {excerpt}

## Transcript notes
"""
    if transcript_rel:
        content += f"- Full cleaned transcript: [[{transcript_rel}]]\n"
    else:
        content += "- Transcript not available during ingestion.\n"
    if video.description.strip():
        desc = first_paragraph(video.description)
        if desc:
            content += f"- Description cue: {desc.strip()}\n"
    content += "\n## Book angles\n"
    for theme in themes:
        content += f"- Could support a chapter/section on **{theme}**.\n"

    note_path.write_text(content)
    return note_path


def parse_frontmatter(text: str) -> dict[str, object]:
    if not text.startswith("---\n"):
        return {}
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    lines = match.group(1).splitlines()
    data: dict[str, object] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if re.match(r"^[A-Za-z0-9_]+:\s*$", line):
            key = line[:-1]
            items = []
            i += 1
            while i < len(lines) and re.match(r"^\s+-\s+", lines[i]):
                item = re.sub(r"^\s+-\s+", "", lines[i]).strip()
                if item.startswith('"') and item.endswith('"'):
                    item = item[1:-1].replace('\\"', '"')
                items.append(item)
                i += 1
            data[key] = items
            continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if m:
            key, value = m.groups()
            value = value.strip()
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1].replace('\\"', '"')
            elif re.fullmatch(r"-?\d+", value):
                value = int(value)
            data[key] = value
        i += 1
    return data


def load_existing_notes() -> list[NoteRecord]:
    records: list[NoteRecord] = []
    for path in sorted(VIDEO_DIR.glob("*.md")):
        text = path.read_text(errors="ignore")
        fm = parse_frontmatter(text)
        idx = fm.get("playlist_index")
        title = str(fm.get("title") or path.stem)
        if not isinstance(idx, int):
            continue
        themes = [str(t) for t in fm.get("themes", [])] if isinstance(fm.get("themes"), list) else []
        summary = str(fm.get("summary") or "")
        transcript_status = str(fm.get("transcript_status") or "unknown")
        records.append(
            NoteRecord(
                note_name=path.stem,
                title=title,
                playlist_index=idx,
                themes=themes or ["General AI Engineering"],
                transcript_status=transcript_status,
                summary=summary,
            )
        )
    return sorted(records, key=lambda r: r.playlist_index)


def build_theme_map_from_records(records: list[NoteRecord]) -> dict[str, list[NoteRecord]]:
    theme_to_notes: dict[str, list[NoteRecord]] = {}
    for record in records:
        for theme in record.themes:
            theme_to_notes.setdefault(theme, []).append(record)
    return dict(sorted(theme_to_notes.items()))


def transcript_status_summary(records: list[NoteRecord]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        counts[record.transcript_status] = counts.get(record.transcript_status, 0) + 1
    return dict(sorted(counts.items()))


def record_text(record: NoteRecord) -> str:
    return f"{record.title} {record.summary} {' '.join(record.themes)}".lower()


def top_speakers(records: list[NoteRecord], limit: int = 12) -> list[tuple[str, int]]:
    counts = Counter()
    for r in records:
        m = re.search(r"[—-]\s*([^,|]+)", r.title)
        if not m:
            continue
        speaker = m.group(1).strip()
        if len(speaker) < 2:
            continue
        counts[speaker] += 1
    return counts.most_common(limit)


def strongest_theme_examples(theme_to_notes: dict[str, list[NoteRecord]], theme: str, limit: int = 5) -> list[NoteRecord]:
    notes = theme_to_notes.get(theme, [])
    return sorted(notes, key=lambda r: (-(len(r.summary)), r.playlist_index))[:limit]


def write_theme_notes(theme_to_notes: dict[str, list[NoteRecord]]) -> None:
    for theme, notes in theme_to_notes.items():
        path = THEME_DIR / f"{theme}.md"
        theme_counter = Counter()
        for record in notes:
            for other_theme in record.themes:
                if other_theme != theme:
                    theme_counter[other_theme] += 1
        lines = [f"# {theme}", "", "## Corpus coverage", "", f"- Total tagged videos: {len(notes)}", ""]
        lines += ["## Cross-video synthesis", ""]
        lines.append(f"- This theme appears across {len(notes)} talks, suggesting it is a durable pillar rather than a one-off trend.")
        if theme_counter:
            related = ", ".join(f"{name} ({count})" for name, count in theme_counter.most_common(3))
            lines.append(f"- Most common adjacent themes: {related}.")
        example_titles = "; ".join(f"#{r.playlist_index} {r.title}" for r in notes[:3])
        lines.append(f"- Representative talks: {example_titles}.")
        lines += ["", "## Seed videos", ""]
        for record in notes:
            lines.append(f"- [[{record.note_name}|#{record.playlist_index} — {record.title}]]")
        lines += ["", "## Notes", "", "- Use this note as the landing page for future hand-written synthesis and chapter extraction."]
        path.write_text("\n".join(lines) + "\n")


def write_batch_file(videos: list[Video], notes: list[Path], batch_name: str) -> Path:
    path = BATCH_DIR / f"{batch_name}.md"
    lines = [f"# Batch: {batch_name}", "", f"Videos ingested: {len(videos)}", ""]
    for video, note in zip(videos, notes):
        lines.append(f"- [[{note.stem}|#{video.playlist_index} — {video.title}]]")
    lines.append("")
    path.write_text("\n".join(lines))
    return path


BATCH_RANGE_RE = re.compile(r"-(\d+)-(\d+)$")
INDEX_BATCH_COUNT_RE = re.compile(r"^- Video notes created in this batch: (\d+)$", re.M)
INDEX_RECENT_RE = re.compile(r"^## Recent notes$(.*)\Z", re.M | re.S)


def _batch_section(
    all_records: list[NoteRecord],
    batch_notes: list[Path],
    batch_name: str,
    index_path: Path,
) -> tuple[int, list[str]]:

    def entry(record: NoteRecord) -> str:
        return f"- [[{record.note_name}|#{record.playlist_index} — {record.title}]]"

    hit = BATCH_RANGE_RE.search(batch_name)
    if hit:
        low, high = int(hit.group(1)), int(hit.group(2))
        inside = sorted(
            (r for r in all_records if low <= r.playlist_index <= high),
            key=lambda r: r.playlist_index,
        )
        return len(inside), [entry(r) for r in inside]

    stems = {p.stem for p in batch_notes}
    created = [r for r in all_records if r.note_name in stems]
    if created:
        return len(created), [entry(r) for r in created]

    if index_path.exists():
        text = index_path.read_text()
        prior = INDEX_BATCH_COUNT_RE.search(text)
        if prior:
            block = INDEX_RECENT_RE.search(text)
            kept = block.group(1).splitlines() if block else []
            return int(prior.group(1)), [ln for ln in kept if ln.startswith("- ")]
    return 0, []


def update_index(all_records: list[NoteRecord], batch_notes: list[Path], batch_name: str) -> None:
    index_path = META_DIR / "AI Engineer KB Index.md"
    batch_count, recent_entries = _batch_section(
        all_records, batch_notes, batch_name, index_path
    )
    lines = [
        "# AI Engineer KB Index",
        "",
        "- [[Channel Overview]]",
        "- [[Video Inventory]]",
        "- [[Theme Map]]",
        "- [[Book Outline Seeds]]",
        "- [[../06_Output_Playbooks/00_README|Output Playbooks]]",
        "",
        "## Ingestion",
        f"- [[batches/{batch_name}|Latest batch: {batch_name}]]",
        f"- Total video notes in corpus: {len(all_records)}",
        f"- Video notes created in this batch: {batch_count}",
        "",
        "## Themes",
    ]
    theme_files = sorted(p.stem for p in THEME_DIR.glob("*.md"))
    for theme in theme_files:
        lines.append(f"- [[{theme}]]")
    lines += [
        "",
        "## Output system",
        "- [[../06_Output_Playbooks/Topic-to-Output Matrix|Topic-to-Output Matrix]]",
        "- [[../06_Output_Playbooks/YouTube Episode Pipeline|YouTube Episode Pipeline]]",
        "- [[../06_Output_Playbooks/Book Production Map|Book Production Map]]",
        "- [[../06_Output_Playbooks/Research Pack Template|Research Pack Template]]",
    ]
    lines += ["", "## Recent notes", ""]
    lines += recent_entries
    index_path.write_text("\n".join(lines) + "\n")


def update_theme_map(theme_to_notes: dict[str, list[NoteRecord]]) -> None:
    path = META_DIR / "Theme Map.md"
    lines = ["# Theme Map", ""]
    for theme, notes in theme_to_notes.items():
        lines.append(f"## [[{theme}]]")
        lines.append("")
        lines.append(f"- Corpus count: {len(notes)}")
        for record in notes[:8]:
            lines.append(f"- [[{record.note_name}|#{record.playlist_index} — {record.title}]]")
        lines.append("")
    path.write_text("\n".join(lines) + "\n")


def update_book_outline(theme_to_notes: dict[str, list[NoteRecord]]) -> None:
    path = BOOK_IDEAS_DIR / "Book Outline Seeds.md"
    lines = [
        "# Book Outline Seeds",
        "",
        "## Possible sections",
        "",
        "1. Why fundamentals still matter in the age of AI coding",
        "2. Agents as systems: architecture, orchestration, and human control",
        "3. Evaluations, reliability, and production quality",
        "4. MCP, tool use, and the emerging agent runtime layer",
        "5. Org design: how teams, leaders, and companies adapt",
        "6. Security, guardrails, and the cost of unsafe autonomy",
        "7. Retrieval, memory, and knowledge substrates for durable AI apps",
        "",
        "## Supporting seed talks",
        "",
    ]
    for theme, notes in theme_to_notes.items():
        lines.append(f"### {theme}")
        lines.append(f"- Corpus coverage: {len(notes)} talks")
        for record in notes[:6]:
            lines.append(f"- [[{record.note_name}|#{record.playlist_index} — {record.title}]]")
        lines.append("")
    path.write_text("\n".join(lines) + "\n")


def write_corpus_stats(all_records: list[NoteRecord], theme_to_notes: dict[str, list[NoteRecord]]) -> None:
    status_counts = transcript_status_summary(all_records)
    lines = ["# Corpus Stats", "", f"- Total notes: {len(all_records)}", f"- Transcript status mix: {status_counts}", "", "## Theme counts", ""]
    for theme, notes in sorted(theme_to_notes.items()):
        lines.append(f"- {theme}: {len(notes)}")
    lines += ["", "## Frequent speakers", ""]
    for speaker, count in top_speakers(all_records):
        lines.append(f"- {speaker}: {count}")
    CORPUS_STATS_PATH.write_text("\n".join(lines) + "\n")


def write_video_inventory() -> None:
    rows: list[dict[str, object]] = []
    for path in sorted(VIDEO_DIR.glob("*.md")):
        fm = parse_frontmatter(path.read_text(errors="ignore"))
        idx = fm.get("playlist_index")
        if not isinstance(idx, int):
            continue
        rows.append({
            "playlist_index": idx,
            "title": str(fm.get("title") or path.stem),
            "url": str(fm.get("url") or ""),
            "video_id": str(fm.get("video_id") or ""),
            "duration": str(fm.get("duration") or ""),
        })
    rows.sort(key=lambda row: int(row["playlist_index"]))

    lines = ["# Video Inventory", "", f"Total videos: {len(rows)}", ""]
    for row in rows:
        title = row["title"]
        url = row["url"]
        video_id = row["video_id"]
        duration = row["duration"]
        if url:
            lines.append(f"{row['playlist_index']}. [{title}]({url}) — `{video_id}` — {duration}")
        else:
            lines.append(f"{row['playlist_index']}. {title} — `{video_id}` — {duration}")
    VIDEO_INVENTORY_PATH.write_text("\n".join(lines) + "\n")


CHANNEL_TOTAL_RE = re.compile(r"^- Total videos in current inventory: (\d+)$", re.M)


def _channel_video_count(overview_path: Path, all_records: list[NoteRecord]) -> int:
    inventory = Path(INVENTORY_DEFAULT)
    if inventory.exists():
        return len(load_inventory(inventory))
    if overview_path.exists():
        prior = CHANNEL_TOTAL_RE.search(overview_path.read_text())
        if prior:
            return int(prior.group(1))
    return len(all_records)


def update_channel_overview(all_records: list[NoteRecord], latest_batch_name: str) -> None:
    path = META_DIR / "Channel Overview.md"
    status_counts = transcript_status_summary(all_records)
    status_line = ", ".join(f"{k}: {v}" for k, v in status_counts.items()) or "none yet"
    total_videos = _channel_video_count(path, all_records)
    lines = [
        "# Channel Overview",
        "",
        "## Source",
        "- Channel: [AI Engineer](https://www.youtube.com/@aiDotEngineer)",
        f"- Inventory snapshot source: `{INVENTORY_DEFAULT}`",
        f"- Total videos in current inventory: {total_videos}",
        "",
        "## What this knowledge base is for",
        "This vault is a working research substrate for turning the AI Engineer channel into a real AI engineering knowledge experience:",
        "- searchable video notes",
        "- transcript-backed references",
        "- recurring theme maps",
        "- reusable engineering concepts",
        "- practical patterns, tradeoffs, and failure modes",
        "- book/chapter seeds for future writing",
        "",
        "This is not meant to be a passive archive. The intended workflow is: gather the channel corpus, preserve source provenance, extract the durable AI engineering knowledge, connect related ideas, and rework the material into something useful for learning, reference, and production work.",
        "",
        "## Current ingestion status",
        f"- Latest completed batch: `{latest_batch_name}`",
        f"- Corpus notes created so far: `{len(all_records)}`",
        f"- Transcript status mix: `{status_line}`",
        "- Notes created: `01_Videos/`",
        "- Theme seeds created: `02_Themes/`",
        "- Transcript cache created: `99_Meta/transcripts/`",
        "",
        "## Working principle",
        f"Don’t try to summarize {total_videos} videos by hand in one pass.",
        "Instead:",
        "1. ingest in reproducible batches",
        "2. keep transcript provenance clear",
        "3. extract theme hooks early",
        "4. connect videos to people, companies, tools, and concepts",
        "5. synthesize across notes after each batch",
        "6. promote mature patterns into concept notes and chapter packets",
        "",
        "## Re-ingestion command",
        "```bash",
        "cd ~/DEV/LifeOS/knowledge-bases/ai-engineer-book",
        f"./99_Meta/scripts/ingest_ai_engineer_videos.py --inventory {INVENTORY_DEFAULT} --limit 20 --offset 120 --batch-name recent-121-140",
        "```",
    ]
    path.write_text("\n".join(lines) + "\n")


def rebuild_corpus_artifacts(batch_notes: list[Path], batch_name: str) -> list[NoteRecord]:
    all_records = load_existing_notes()
    theme_to_notes = build_theme_map_from_records(all_records)
    write_theme_notes(theme_to_notes)
    write_video_inventory()
    update_theme_map(theme_to_notes)
    update_book_outline(theme_to_notes)
    write_corpus_stats(all_records, theme_to_notes)
    update_index(all_records, batch_notes, batch_name)
    update_channel_overview(all_records, batch_name)
    return all_records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", default=INVENTORY_DEFAULT)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--batch-name", default=None)
    args = parser.parse_args()

    ensure_dirs()
    all_videos = load_inventory(Path(args.inventory))
    videos = all_videos[args.offset: args.offset + args.limit]
    batch_name = args.batch_name or f"recent-{args.offset + 1:03d}-{args.offset + len(videos):03d}"

    notes: list[Path] = []
    written: list[Video] = []
    skipped: list[tuple[str, str]] = []
    for video in videos:
        try:
            transcript_status, _raw_path, plain_path = fetch_transcript(video)
        except TranscriptFetchBlocked as exc:
            skipped.append((video.id, str(exc)))
            print(f"[ingest] SKIP {video.id}: {exc}")
            continue
        video = number_at_write_time(video, VIDEO_DIR)
        note_path = write_note(video, transcript_status, plain_path)
        notes.append(note_path)
        written.append(video)

    batch_file = write_batch_file(written, notes, batch_name)
    all_records = rebuild_corpus_artifacts(notes, batch_name)

    print(json.dumps({
        "batch": batch_name,
        "videos": len(videos),
        "ingested": len(notes),
        "skipped_retryable": len(skipped),
        "skipped_ids": [vid for vid, _ in skipped],
        "corpus_notes": len(all_records),
        "notes": [str(p.relative_to(ROOT)) for p in notes],
        "batch_file": str(batch_file.relative_to(ROOT)),
    }, indent=2))


if __name__ == "__main__":
    main()
