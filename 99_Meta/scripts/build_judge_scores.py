import argparse
import hashlib
import json
import sys
import re
import subprocess
from datetime import datetime
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_DEFAULT_RUNS = _REPO / ".book-mash-runs"
_DEFAULT_OUT = _REPO / "website" / "src" / "data" / "judge-scores.json"
_DRAFTING = _REPO / "public" / "drafting"

DIMS = [
    "humanness",
    "voice",
    "usefulness",
    "evidence_density",
    "claim_defensibility",
    "redundancy",
]

SLUG_TO_NUMBER = {
    "chapter-1-the-shift-from-assistant-to-delegate": "01",
    "chapter-2-taste-still-matters-when-code-gets-cheap": "02",
    "chapter-3-harnesses-specs-and-codebases-agents-can-actually-use": "03",
    "chapter-4-evals-are-the-control-system": "04",
    "chapter-5-context-is-infrastructure": "05",
    "chapter-6-runtimes-state-and-the-human-control-plane": "06",
    "chapter-7-security-identity-and-high-stakes-trust": "07",
    "chapter-8-realtime-voice-and-the-cost-of-being-interruptible": "08",
    "chapter-9-the-ai-native-organization": "09",
    "chapter-10-what-endures": "10",
}

NUMBER_TO_DRAFTING = {
    "01": "Chapter 1 - The Shift From Assistant to Delegate.md",
    "02": "Chapter 2 - Taste Still Matters When Code Gets Cheap.md",
    "03": "Chapter 3 - Harnesses Specs and Codebases Agents Can Actually Use.md",
    "04": "Chapter 4 - Evals Are the Control System.md",
    "05": "Chapter 5 - Context Is Infrastructure.md",
    "06": "Chapter 6 - Runtimes, State, and the Human Control Plane.md",
    "07": "Chapter 7 - Security, Identity, and High-Stakes Trust.md",
    "08": "Chapter 8 - Realtime, Voice, and the Cost of Being Interruptible.md",
    "09": "Chapter 9 - The AI-Native Organization.md",
    "10": "Chapter 10 - What Endures.md",
}

WEAKEST_N = 3
_UNIT = re.compile(r"^paragraph:(?P<slug>[a-z0-9-]+)#L(?P<start>\d+)-L(?P<end>\d+)$")

_SUBSTANTIVE_MAX_WORDS = 45
_CONNECTIVE_MARKERS = (
    "transition", "transitional", "scene-setting", "scene setting",
    "narrative bridge", "frames the", "framing", "rhetorical", "sets up",
    "set up", "setup", "sets the stage", "recap", "signpost", "connective",
    "reflective", "meta-commentary", "meta commentary", "introduces",
    "introduction", "opening", "thesis", "motivat", "context-setting",
    "closes the chapter", "pivot", "aphoris",
    "stem", "introducing", "lead-in", "lead in", "colon",
)


def _word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def _is_heading_unit(text: str) -> bool:
    return text.lstrip().startswith("#")


def _is_connective_usefulness(score: float | None, text: str, reasoning: str) -> bool:
    if score is None or score >= 50:
        return False
    if _word_count(text) > _SUBSTANTIVE_MAX_WORDS:
        return False
    low = reasoning.lower()
    return any(m in low for m in _CONNECTIVE_MARKERS)


def _head_sha() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=_REPO, capture_output=True, text=True, check=True,
        )
        return out.stdout.strip() or None
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def _last_commit_time(path: Path) -> str | None:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cI", "--", str(path)],
            cwd=_REPO, capture_output=True, text=True, check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"[build_judge_scores] WARNING: git log failed for {path}: {e}")
        return None
    commit_iso = out.stdout.strip() or None
    if commit_iso is None and path.exists():
        print(
            f"[build_judge_scores] WARNING: {path} exists but has no git history — "
            "staleness cannot be determined for this chapter (check NUMBER_TO_DRAFTING "
            "for a stale filename mapping)."
        )
    return commit_iso


def _is_stale(chapter_drafting_path: Path, run_finished_at: str | None) -> bool:
    if run_finished_at is None:
        print(
            f"[build_judge_scores] WARNING: no finished_at for the run scoring "
            f"{chapter_drafting_path.name} — marking stale rather than guessing fresh."
        )
        return True
    commit_iso = _last_commit_time(chapter_drafting_path)
    if commit_iso is None:
        return True
    try:
        commit_dt = datetime.fromisoformat(commit_iso)
        run_dt = datetime.fromisoformat(run_finished_at)
    except ValueError as e:
        print(f"[build_judge_scores] WARNING: unparseable timestamp ({e}) — marking stale.")
        return True
    return commit_dt > run_dt


_MAX_NULL_SHARE_PER_DIM = 0.05


def _null_native_scores(run_dir: Path) -> dict[str, int]:
    try:
        raw = json.loads((run_dir / "scores.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    entries = raw.get("scores", raw) if isinstance(raw, dict) else raw
    nulls: dict[str, int] = {}
    totals: dict[str, int] = {}
    for s in entries:
        if s.get("derived") or "rollup" in str(s.get("model")):
            continue
        dim = s["dim_name"]
        totals[dim] = totals.get(dim, 0) + 1
        if s.get("score_0_100") is None:
            nulls[dim] = nulls.get(dim, 0) + 1
    return {
        d: n for d, n in nulls.items()
        if totals.get(d) and n / totals[d] > _MAX_NULL_SHARE_PER_DIM
    }


def _completed_runs(runs_dir: Path) -> list[Path]:
    if not runs_dir.exists():
        return []
    scored: list[tuple[str, str, Path]] = []
    for p in runs_dir.iterdir():
        if not (p.is_dir() and (p / "scores.json").exists()):
            continue
        try:
            run = json.loads((p / "run.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if run.get("status") != "completed":
            continue
        if run.get("judge_kind") == "agent" or str(run.get("run_id", "")).startswith("agent-"):
            continue
        if _null_native_scores(p):
            continue
        scored.append((run.get("finished_at") or "", p.name, p))
    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    return [p for _f, _n, p in scored]


def _label_for(score: float | None) -> str:
    if score is None:
        return "error"
    if score >= 80:
        return "strong"
    if score >= 50:
        return "moderate"
    if score >= 20:
        return "weak"
    return "fail"


def _wrapper_boundary(lines: list[str]) -> int:
    for i, ln in enumerate(lines, start=1):
        if ln.strip() == "---":
            return i
    return 0


def _excerpt_resolver(number: str):
    fname = NUMBER_TO_DRAFTING.get(number)
    lines: list[str] = []
    if fname:
        path = _DRAFTING / fname
        if path.exists():
            lines = path.read_text(encoding="utf-8").splitlines()
    boundary = _wrapper_boundary(lines)

    def full(start: int, end: int) -> str:
        if not lines:
            return ""
        return " ".join(
            ln.strip() for ln in lines[max(0, start - 1):end] if ln.strip()
        )

    def resolve(start: int, end: int) -> str:
        chunk = full(start, end)
        return (chunk[:160] + "…") if len(chunk) > 160 else chunk

    return resolve, full, boundary


def _load_scores(run_dir: Path) -> dict:
    return json.loads((run_dir / "scores.json").read_text(encoding="utf-8"))


def _units_by_chapter(scores: dict) -> dict[str, list[dict]]:
    by_chapter: dict[str, list[dict]] = {}
    for s in scores.get("scores", []):
        m = _UNIT.match(s.get("unit_id", ""))
        if not m:
            continue
        by_chapter.setdefault(m.group("slug"), []).append({**s, "_m": m})
    return by_chapter


def _chapter_fingerprint(scores: dict, slug: str) -> str | None:
    if f"chapter:{slug}" not in scores.get("rollups", {}):
        return None
    UNIT = _UNIT
    items: list[tuple] = []
    for s in scores.get("scores", []):
        m = UNIT.match(s.get("unit_id", ""))
        if m and m.group("slug") == slug:
            items.append(
                (s["unit_id"], s["dim_name"], repr(s.get("score_0_100")),
                 repr(s.get("reasoning", ""))[:80])
            )
    roll = scores.get("rollups", {}).get(f"chapter:{slug}", {})
    items.append(("__roll_voice__", repr(roll.get("voice"))))
    items.append(("__roll_redundancy__", repr(roll.get("redundancy"))))
    items.sort()
    return hashlib.md5(repr(items).encode("utf-8")).hexdigest()


def _assemble_chapter(scores: dict, slug: str, num: str, version_id: str | None) -> dict | None:
    rollups = scores.get("rollups", {})
    roll = rollups.get(f"chapter:{slug}")
    if roll is None:
        return None

    resolve, full_text, boundary = _excerpt_resolver(num)
    all_units = _units_by_chapter(scores).get(slug, [])

    units = [u for u in all_units if int(u["_m"].group("start")) > boundary]

    para_order: dict[str, int] = {}
    for u in units:
        key = u["unit_id"]
        if key not in para_order:
            para_order[key] = len(para_order)

    def _enrich(u: dict) -> dict:
        m = u["_m"]
        start, end = int(m.group("start")), int(m.group("end"))
        return {
            "dim_name": u["dim_name"],
            "paragraph_index": para_order[u["unit_id"]],
            "score": u.get("score_0_100"),
            "label": u.get("label") or _label_for(u.get("score_0_100")),
            "reasoning": u.get("reasoning", ""),
            "evidence_refs": u.get("evidence_refs", []),
            "para_excerpt": resolve(start, end),
        }

    ship_blockers = [
        _enrich(u) for u in units
        if u["dim_name"] == "claim_defensibility" and (u.get("label") == "fail")
    ]
    ship_blockers.sort(key=lambda x: (x["score"] if x["score"] is not None else 0))

    weakest: list[dict] = []
    coverage: dict[str, dict] = {}
    for dim in DIMS:
        dim_all = [u for u in units if u["dim_name"] == dim]
        scored = [u for u in dim_all if u.get("score_0_100") is not None]
        coverage[dim] = {"scored": len(scored), "total": len(dim_all)}
        scored.sort(key=lambda u: u["score_0_100"])
        weakest.extend(_enrich(u) for u in scored[:WEAKEST_N])

    PARA_DIMS = {"humanness", "usefulness", "claim_defensibility"}
    rollup: dict[str, float | None] = {}
    for d in DIMS:
        if d in PARA_DIMS:
            vals = [u["score_0_100"] for u in units
                    if u["dim_name"] == d and u.get("score_0_100") is not None]
            rollup[d] = round(sum(vals) / len(vals), 1) if vals else None
        else:
            rollup[d] = roll.get(d)
    rollup["n_paragraphs"] = roll.get("n_paragraphs")

    use_units = [
        u for u in units
        if u["dim_name"] == "usefulness" and u.get("score_0_100") is not None
    ]
    subst_vals = []
    excluded = 0
    for u in use_units:
        m = u["_m"]
        text = full_text(int(m.group("start")), int(m.group("end")))
        sc = u["score_0_100"]
        if _is_heading_unit(text) or _is_connective_usefulness(sc, text, u.get("reasoning", "")):
            excluded += 1
        else:
            subst_vals.append(sc)
    rollup["usefulness_substantive"] = (
        round(sum(subst_vals) / len(subst_vals), 1) if subst_vals else None
    )
    rollup["usefulness_connective"] = excluded
    rollup["usefulness_total"] = len(use_units)

    labels = {d: _label_for(rollup[d]) for d in DIMS}

    return {
        "slug": slug,
        "version_id": version_id,
        "corpus_snapshot_hash": scores.get("corpus_snapshot_hash"),
        "primary_run_id": scores.get("run_id"),
        "rollup": rollup,
        "labels": labels,
        "coverage": coverage,
        "ship_blockers": ship_blockers,
        "weakest": weakest,
    }


def _select_primary_runs(
    completed: list[Path], requested: Path | None
) -> dict[str, Path]:
    primary: dict[str, Path] = {}
    if not completed:
        return primary

    loaded = {p: _load_scores(p) for p in completed}

    for slug, num in SLUG_TO_NUMBER.items():
        chosen = completed[-1]
        for i in range(len(completed) - 1):
            cur, older = completed[i], completed[i + 1]
            fp_cur = _chapter_fingerprint(loaded[cur], slug)
            fp_old = _chapter_fingerprint(loaded[older], slug)
            if fp_cur is None:
                continue
            if fp_cur != fp_old:
                chosen = cur
                break
        primary[num] = chosen

    if requested is not None:
        req_scores = _load_scores(requested)
        for slug, num in SLUG_TO_NUMBER.items():
            if f"chapter:{slug}" in req_scores.get("rollups", {}):
                primary[num] = requested
    return primary


def _backfill_native_dims(
    chapter: dict, num: str, slug: str, completed: list[Path],
    primary: Path,
) -> dict:
    rollup = chapter["rollup"]
    native_null = [d for d in ("voice", "redundancy") if rollup.get(d) is None]
    if not native_null:
        return chapter

    try:
        start = completed.index(primary) + 1
    except ValueError:
        start = 0
    carried: dict[str, str] = {}
    for older in completed[start:]:
        if not native_null:
            break
        older_scores = _load_scores(older)
        roll = older_scores.get("rollups", {}).get(f"chapter:{slug}", {})
        still_null = []
        for d in native_null:
            val = roll.get(d)
            if val is not None:
                rollup[d] = val
                carried[d] = older_scores.get("run_id") or older.name
            else:
                still_null.append(d)
        native_null = still_null

    if carried:
        for d in carried:
            chapter["labels"][d] = _label_for(rollup[d])
        chapter["carried_dims"] = carried
    return chapter


def build(
    completed: list[Path],
    head_sha: str | None,
    requested: Path | None = None,
) -> dict:
    version_id = f"git:{head_sha}" if head_sha else None
    primary = _select_primary_runs(completed, requested)

    head_run = requested or (completed[0] if completed else None)
    head_scores = _load_scores(head_run) if head_run is not None else {}

    chapters: dict[str, dict] = {}
    loaded: dict[Path, dict] = {}
    for slug, num in SLUG_TO_NUMBER.items():
        src = primary.get(num)
        if src is None:
            continue
        if src not in loaded:
            loaded[src] = _load_scores(src)
        ch = _assemble_chapter(loaded[src], slug, num, version_id)
        if ch is None:
            continue
        ch = _backfill_native_dims(ch, num, slug, completed, src)
        drafting_path = _DRAFTING / NUMBER_TO_DRAFTING[num]
        ch["stale"] = _is_stale(drafting_path, loaded[src].get("finished_at"))
        chapters[num] = ch

    fresh_chapters = [c for c in chapters.values() if not c.get("stale")]
    book: dict[str, float | None] = {}
    for d in DIMS:
        vals = [c["rollup"][d] for c in fresh_chapters if c["rollup"].get(d) is not None]
        book[d] = round(sum(vals) / len(vals), 1) if vals else None

    sub_vals = [c["rollup"].get("usefulness_substantive") for c in fresh_chapters
                if c["rollup"].get("usefulness_substantive") is not None]
    book["usefulness_substantive"] = (
        round(sum(sub_vals) / len(sub_vals), 1) if sub_vals else None
    )
    conn_total = sum(c["rollup"].get("usefulness_connective", 0) for c in chapters.values())
    para_total = sum(c["rollup"].get("usefulness_total", 0) for c in chapters.values())
    book["usefulness_connective"] = conn_total
    book["usefulness_total"] = para_total

    coverage: dict[str, dict] = {}
    for d in DIMS:
        scored = sum(c["coverage"][d]["scored"] for c in chapters.values())
        total = sum(c["coverage"][d]["total"] for c in chapters.values())
        coverage[d] = {"scored": scored, "total": total}
    ed_units: dict[str, dict] = {}
    for num, ch in chapters.items():
        src = primary.get(num)
        if src is None:
            continue
        if src not in loaded:
            loaded[src] = _load_scores(src)
        slug = ch["slug"]
        for s in loaded[src].get("scores", []):
            uid = s.get("unit_id", "")
            if s.get("dim_name") == "evidence_density" and slug in uid:
                ed_units[uid] = s
    if ed_units:
        coverage["evidence_density"] = {
            "scored": sum(1 for s in ed_units.values() if s.get("score_0_100") is not None),
            "total": len(ed_units),
        }
    min_cov = min(
        (c["scored"] / c["total"]) for c in coverage.values() if c["total"]
    ) if any(c["total"] for c in coverage.values()) else 1.0
    partial = min_cov < 0.95

    return {
        "schema_version": 1,
        "run": {
            "run_id": head_scores.get("run_id"),
            "corpus_snapshot_hash": head_scores.get("corpus_snapshot_hash"),
            "book_mash_version": head_scores.get("book_mash_version"),
            "dim_registry_version": head_scores.get("dim_registry_version"),
            "judge_prompt_versions": head_scores.get("judge_prompt_versions"),
            "finished_at": head_scores.get("finished_at"),
            "total_cost_usd": head_scores.get("total_cost_usd"),
            "status": head_scores.get("status"),
            "dims": DIMS,
            "coverage": coverage,
            "partial": partial,
            "merged_run_ids": [
                _load_scores(p).get("run_id") or p.name for p in completed
            ],
        },
        "book": book,
        "stale_chapter_numbers": sorted(
            num for num, c in chapters.items() if c.get("stale")
        ),
        "chapters": dict(sorted(chapters.items())),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract website/src/data/judge-scores.json from the latest MASH run."
    )
    parser.add_argument("--runs", default=str(_DEFAULT_RUNS))
    parser.add_argument("--run", default=None, help="specific run_id (default: latest completed)")
    parser.add_argument("--out", default=str(_DEFAULT_OUT))
    parser.add_argument(
        "--version-id",
        default=None,
        help="git short-sha to label the run with (default: current HEAD). Use "
        "to preserve the manuscript snapshot a re-run reflects when HEAD has "
        "advanced for unrelated reasons.",
    )
    args = parser.parse_args(argv)

    runs_dir = Path(args.runs)
    completed = _completed_runs(runs_dir)
    if not completed:
        print(
            "[build_judge_scores] no completed MASH run found "
            f"({args.runs} absent or empty) — keeping committed judge-scores.json"
        )
        return 0

    requested: Path | None = None
    if args.run:
        cand = runs_dir / args.run
        if cand.is_dir():
            try:
                meta = json.loads((cand / "run.json").read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                meta = {}
            if meta.get("judge_kind") == "agent" or args.run.startswith("agent-"):
                print(f"[build_judge_scores] REFUSING --run {args.run}: this is an "
                      f"agent-judged run, not a canonical panel run. Publishing it "
                      f"would mix two different instruments in one score series.",
                      file=sys.stderr)
                return 1
        nulls = _null_native_scores(cand) if cand.is_dir() else {}
        if nulls:
            total = sum(nulls.values())
            print(f"[build_judge_scores] REFUSING --run {args.run}: {total} judge-native "
                  f"score(s) are null (failed calls), by dim {nulls}. Publishing this "
                  f"would report a score computed from only the units that succeeded.",
                  file=sys.stderr)
            return 1
        if (cand / "scores.json").exists():
            requested = cand
        else:
            print(f"[build_judge_scores] --run {args.run} not found; using merge default")

    data = build(completed, args.version_id or _head_sha(), requested=requested)
    out = Path(args.out)

    prior: list[dict] = []
    if out.exists():
        try:
            prev = json.loads(out.read_text(encoding="utf-8"))
            prior = prev.get("history", []) or []
        except (OSError, json.JSONDecodeError):
            prior = []
    snapshot = {
        "run_id": data["run"]["run_id"],
        "version_id": next(iter(data["chapters"].values()), {}).get("version_id"),
        "finished_at": data["run"]["finished_at"],
        "partial": data["run"]["partial"],
        "judge_prompt_versions": data["run"].get("judge_prompt_versions"),
        "book": data["book"],
        "chapters": {n: c["rollup"] for n, c in data["chapters"].items()},
    }
    history = [h for h in prior if h.get("run_id") != snapshot["run_id"]]
    history.append(snapshot)
    history.sort(key=lambda h: h.get("finished_at") or "")
    data["history"] = history

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    n_ch = len(data["chapters"])
    n_blockers = sum(len(c["ship_blockers"]) for c in data["chapters"].values())
    print(
        f"judge-scores.json: run {data['run']['run_id']} -> {n_ch} chapters, "
        f"{n_blockers} ship-blockers, cost ${data['run']['total_cost_usd']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
