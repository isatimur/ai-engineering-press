#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MODEL = "CohereLabs/cohere-transcribe-2.0-nano"
REVISION = "d99838e261282b5198596c33d7a106ca66230ff0"
PYTHON = "3.12"
PACKAGES = ("transformers[torch,audio]==5.27.1", "torch==2.16.0", "accelerate", "soundfile")
PACKAGES_AS_OF = "2026-12-26"

SAMPLE_RATE = 16000
PIECE_SECONDS = 240
QUIET_SEARCH_SECONDS = 20
QUIET_WINDOW = SAMPLE_RATE // 10
MAX_SEGMENT_WORDS = 14


class SpeechModelError(RuntimeError):
    pass


def uv() -> str | None:
    beside_home = Path.home() / ".local" / "bin" / "uv"
    return shutil.which("uv") or (str(beside_home) if beside_home.exists() else None)


def command(*arguments: str) -> list[str]:
    packages = [part for package in PACKAGES for part in ("--with", package)]
    return [uv() or "uv", "run", "--quiet", "--no-project", "--python", PYTHON,
            "--exclude-newer", PACKAGES_AS_OF, *packages, "python", str(Path(__file__).resolve()), *arguments]


def transcribe(audio: Path) -> list[dict]:
    with tempfile.TemporaryDirectory() as tmp:
        wav, out = Path(tmp) / "audio.wav", Path(tmp) / "segments.json"
        for step in (["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-ac", "1", "-ar", str(SAMPLE_RATE), str(wav)],
                     command(str(wav), str(out))):
            proc = subprocess.run(step, capture_output=True, text=True)
            if proc.returncode != 0:
                lines = proc.stderr.strip().splitlines()
                raise SpeechModelError(lines[-1][:200] if lines else f"{Path(step[0]).name} failed")
        return json.loads(out.read_text())


def quiet_cuts(samples) -> list[int]:
    import numpy as np
    cuts = [0]
    while len(samples) - cuts[-1] > PIECE_SECONDS * SAMPLE_RATE:
        end = cuts[-1] + PIECE_SECONDS * SAMPLE_RATE
        tail = samples[end - QUIET_SEARCH_SECONDS * SAMPLE_RATE:end]
        windows = tail[: len(tail) // QUIET_WINDOW * QUIET_WINDOW].reshape(-1, QUIET_WINDOW)
        quietest = int(np.argmin((windows ** 2).mean(axis=1)))
        cuts.append(end - len(tail) + quietest * QUIET_WINDOW + QUIET_WINDOW // 2)
    return [*cuts, len(samples)]


def into_segments(words: list[tuple[str, float, float]]) -> list[dict]:
    segments: list[list[tuple[str, float, float]]] = [[]]
    for word in words:
        if segments[-1] and (len(segments[-1]) >= MAX_SEGMENT_WORDS or segments[-1][-1][0][-1] in ".?!"):
            segments.append([])
        segments[-1].append(word)
    return [{"start": s[0][1], "end": s[-1][2], "text": " ".join(w for w, _, _ in s),
             "words": [{"word": f" {w}", "start": start, "end": end} for w, start, end in s]}
            for s in segments if s]


def recognise(wav: str) -> list[dict]:
    import soundfile
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    precision = torch.float16 if device == "mps" else torch.float32
    processor = AutoProcessor.from_pretrained(MODEL, revision=REVISION)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(MODEL, revision=REVISION, dtype=precision).to(device)
    samples, _ = soundfile.read(wav, dtype="float32")
    cuts = quiet_cuts(samples)
    words = []
    for start, end in zip(cuts, cuts[1:]):
        inputs = processor.apply_transcription_request(samples[start:end], language="en").to(device, dtype=precision)
        with torch.inference_mode():
            output = model.generate(**inputs, return_alignment_logits=True)
        texts = processor.decode(output.sequences, skip_special_tokens=True)
        timed = processor.align_word_timestamps(texts, output.alignment_logits, inputs["attention_mask"],
                                                language="en", audio_chunk_index=inputs["audio_chunk_index"])
        offset = start / SAMPLE_RATE
        words += [(c["text"].strip(), c["timestamp"][0] + offset, c["timestamp"][1] + offset)
                  for c in timed[0]["chunks"] if c["text"].strip()]
    return into_segments(words)


if __name__ == "__main__":
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    Path(sys.argv[2]).write_text(json.dumps(recognise(sys.argv[1])))
