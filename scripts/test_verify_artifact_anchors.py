#!/usr/bin/env python3
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import verify_artifact_anchors as mod  # noqa: E402
from verify_artifact_anchors import verify  # noqa: E402

CLI = Path(__file__).resolve().parent / "verify_artifact_anchors.py"
FIRST_DATE = "2026-11-01T10:00:00+00:00"
SECOND_DATE = "2026-11-10T10:00:00+00:00"


def git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    out = subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True,
        env={**os.environ, **(env or {})},
    )
    return out.stdout.strip()


def commit(repo: Path, message: str, when: str) -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", message,
        env={"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})
    return git(repo, "rev-parse", "HEAD")


def anchor(kind: str, ref: str, date: str, excerpt: str,
           header: str = "**Artifact anchor:**") -> str:
    return (
        f"### C-1\n\n{header}\n"
        f"- kind: {kind}\n- ref: {ref}\n- date: {date}\n- excerpt: {excerpt}\n"
    )


def bold_anchor(style: str, kind: str, ref: str, date: str, excerpt: str,
                header: str = "**Artifact anchor:**") -> str:
    fields = "\n".join(f"- {style.format(k=k)} {v}" for k, v in
                       (("kind", kind), ("ref", ref), ("date", date), ("excerpt", excerpt)))
    return f"### C-1\n\n{header}\n{fields}\n"


class ArtifactAnchorVerifier(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="artifact-anchors-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.email", "t@example.invalid")
        git(self.repo, "config", "user.name", "t")

        (self.repo / "notes.md").write_text("alpha line\n")
        self.first = commit(self.repo, "first", FIRST_DATE)
        (self.repo / "notes.md").write_text("alpha line\nbeta line\n    indented line\n")
        self.head = commit(self.repo, "second", SECOND_DATE)
        self.branch = git(self.repo, "rev-parse", "--abbrev-ref", "HEAD")
        (self.repo / "research_passes").mkdir()

    def ledger(self, body: str) -> Path:
        path = self.tmp / f"ledger-{abs(hash(body))}.md"
        path.write_text(body)
        return path


    def test_empty_ledger_exits_zero(self) -> None:
        corpus_only = self.ledger("### C-1\n\n**Source Anchor:** video abc\n")
        checked, unverifiable, failures = verify(corpus_only, self.repo)
        self.assertEqual((checked, unverifiable, failures), (0, 0, []))

    def test_resolves_a_real_commit(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line"))
        checked, _, failures = verify(led, self.repo)
        self.assertEqual((checked, failures), (1, []))

    def test_missing_commit_fails_loudly(self) -> None:
        led = self.ledger(anchor("commit", "deadbeef", "2026-11-10", "+beta line"))
        _, unverifiable, failures = verify(led, self.repo)
        self.assertEqual(len(failures), 1)
        self.assertIn("deadbee", failures[0])
        self.assertEqual(unverifiable, 0)

    def test_expired_run_is_unverifiable_not_passing(self) -> None:
        led = self.ledger(anchor("run", "43610181465", "2026-08-01", "0 stale"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual(unverifiable, 1)
        self.assertEqual(failures, [])
        self.assertEqual(checked, 0)

    def test_file_anchor_requires_the_path_to_exist(self) -> None:
        led = self.ledger(anchor("file", "no/such.md", "2026-11-10", "alpha"))
        _, _, failures = verify(led, self.repo)
        self.assertEqual(len(failures), 1)

    def test_excerpt_must_appear_in_the_captured_evidence(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "never written"))
        _, _, failures = verify(led, self.repo)
        self.assertEqual(len(failures), 1)


    def test_shallow_clone_missing_sha_is_unverifiable(self) -> None:
        shallow = self.tmp / "shallow"
        subprocess.run(
            ["git", "clone", "-q", "--depth", "1", f"file://{self.repo}", str(shallow)],
            check=True, capture_output=True,
        )
        led = self.ledger(anchor("commit", self.first, "2026-11-01", "+alpha line"))
        checked, unverifiable, failures = verify(led, shallow)
        self.assertEqual((checked, unverifiable, failures), (0, 1, []))

    def test_complete_history_missing_sha_is_a_failure_not_unverifiable(self) -> None:
        led = self.ledger(anchor("commit", "deadbeef", "2026-11-10", "+beta line"))
        _, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((unverifiable, len(failures)), (0, 1))

    def test_commit_date_mismatch_fails(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-05", "+beta line"))
        _, _, failures = verify(led, self.repo)
        self.assertEqual(len(failures), 1)
        self.assertIn("2026-11-10", failures[0])

    def test_file_resolves_at_the_last_commit_on_or_before_the_date(self) -> None:
        old = self.ledger(anchor("file", "notes.md", "2026-11-05", "alpha line"))
        self.assertEqual(verify(old, self.repo)[0], 1)
        late_only = self.ledger(anchor("file", "notes.md", "2026-11-05", "beta line"))
        self.assertEqual(len(verify(late_only, self.repo)[2]), 1)

    def test_file_date_is_end_of_day_utc(self) -> None:
        led = self.ledger(anchor("file", "notes.md", "2026-11-10", "beta line"))
        self.assertEqual(verify(led, self.repo), (1, 0, []))

    def test_file_with_no_commit_before_the_date_is_unverifiable(self) -> None:
        led = self.ledger(anchor("file", "notes.md", "2026-10-01", "alpha"))
        self.assertEqual(verify(led, self.repo), (0, 1, []))

    def test_range_with_sha_and_date_endpoints(self) -> None:
        led = self.ledger(anchor("range", f"{self.first}..2026-11-10", "2026-11-10",
                                 "+beta line"))
        self.assertEqual(verify(led, self.repo), (1, 0, []))

    def test_range_excerpt_not_in_diffs_fails(self) -> None:
        led = self.ledger(anchor("range", f"{self.first}..{self.head}", "2026-11-10",
                                 "never written"))
        self.assertEqual(len(verify(led, self.repo)[2]), 1)


    def test_capitalised_header_is_checked_not_skipped(self) -> None:
        led = self.ledger(anchor("commit", "deadbeef", "2026-11-10", "+beta line",
                                 header="**Artifact Anchor:**"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))
        self.assertIn("deadbee", failures[0])

    def test_capitalised_header_can_also_pass(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line",
                                 header="**Artifact Anchor:**"))
        self.assertEqual(verify(led, self.repo), (1, 0, []))

    def test_orphan_kind_line_fails_even_under_an_unreadable_header(self) -> None:
        led = self.ledger(anchor("commit", "deadbeef", "2026-11-10", "+beta line",
                                 header="**Artefact anchor::**"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable), (0, 0))
        self.assertEqual(len(failures), 1)
        self.assertIn("kind: commit", failures[0])

    def test_a_well_formed_block_is_not_double_reported_by_the_backstop(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line"))
        self.assertEqual(verify(led, self.repo), (1, 0, []))

    def test_bold_field_keys_parse(self) -> None:
        for style in ("**{k}:**", "**{k}**:", "{k}:"):
            led = self.ledger(bold_anchor(style, "commit", self.head,
                                          "2026-11-10", "+beta line"))
            self.assertEqual(verify(led, self.repo), (1, 0, []), style)

    def test_bold_field_keys_under_an_unreadable_header_still_fail(self) -> None:
        led = self.ledger(bold_anchor("**{k}:**", "commit", "deadbeef",
                                      "2026-11-10", "+beta line",
                                      header="**Artefact anchor::**"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable), (0, 0))
        self.assertEqual(len(failures), 1)

    def test_a_bold_excerpt_keeps_its_asterisks(self) -> None:
        (self.repo / "notes.md").write_text("alpha line\nbeta line\n**bold evidence**\n")
        third = commit(self.repo, "third", "2026-11-12T10:00:00+00:00")
        led = self.ledger(anchor("commit", third, "2026-11-12", "+**bold evidence**"))
        self.assertEqual(verify(led, self.repo), (1, 0, []))


    def capture(self, name: str, text: str) -> Path:
        path = self.repo / "research_passes" / name
        path.write_text(text)
        return path

    def test_run_resolves_against_this_repo_s_real_capture_naming(self) -> None:
        self.capture("2026-11-14-ci-green.md", "GitHub run 111\n0 stale, 0 missing-source\n")
        led = self.ledger(anchor("run", "111", "2026-11-14", "0 stale, 0 missing-source"))
        self.assertEqual(verify(led, self.repo), (1, 0, []))

    def test_run_id_and_excerpt_in_different_files_fails(self) -> None:
        self.capture("2026-11-14-ids.md", "runs seen: 111, 222, 333\n")
        self.capture("2026-11-14-phrases.md", "0 stale, 0 missing-source\n")
        led = self.ledger(anchor("run", "111", "2026-11-14", "0 stale, 0 missing-source"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))

    def test_a_longer_run_id_does_not_satisfy_a_shorter_one(self) -> None:
        self.capture("2026-11-14-ci.md", "run 43740909184\n0 stale\n")
        led = self.ledger(anchor("run", "4374090918", "2026-11-14", "0 stale"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, failures), (0, 1, []))

    def test_a_capture_outside_research_passes_does_not_count(self) -> None:
        (self.repo / "stray.md").write_text("run 111\n0 stale, 0 missing-source\n")
        led = self.ledger(anchor("run", "111", "2026-11-14", "0 stale, 0 missing-source"))
        self.assertEqual(verify(led, self.repo), (0, 1, []))

    def test_run_with_capture_lacking_excerpt_fails(self) -> None:
        self.capture("2026-11-14-ci.md", "run 111\nstep one\n")
        led = self.ledger(anchor("run", "111", "2026-11-14", "0 stale"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))

    def test_run_with_empty_capture_is_unverifiable(self) -> None:
        self.capture("2026-11-14-ci.md", "")
        led = self.ledger(anchor("run", "111", "2026-11-14", "0 stale"))
        self.assertEqual(verify(led, self.repo), (0, 1, []))

    def test_absent_capture_directory_is_a_failure_not_unverifiable(self) -> None:
        shutil.rmtree(self.repo / "research_passes")
        led = self.ledger(anchor("run", "111", "2026-11-14", "0 stale"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))


    def test_a_pasted_anchor_block_does_not_certify_itself(self) -> None:
        block = anchor("run", "111", "2026-11-14", "step one failed")
        self.capture("2026-11-14-ci.md", block)
        led = self.ledger(block)
        self.assertEqual(verify(led, self.repo), (0, 1, []))

    def test_a_fenced_pasted_anchor_block_does_not_certify_itself(self) -> None:
        block = anchor("run", "111", "2026-11-14", "step one failed")
        self.capture("2026-11-14-ci.md", f"### Ready-to-paste anchors\n\n```\n{block}```\n")
        led = self.ledger(block)
        self.assertEqual(verify(led, self.repo), (0, 1, []))

    def test_prose_naming_the_run_plus_a_pasted_block_is_a_failure(self) -> None:
        block = anchor("run", "111", "2026-11-14", "step one failed")
        self.capture("2026-11-14-ci.md",
                     f"| run | 111 | success |\n\n```\n{block}```\n")
        checked, unverifiable, failures = verify(self.ledger(block), self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))

    def test_real_log_text_outside_the_block_still_passes(self) -> None:
        block = anchor("run", "111", "2026-11-14", "step one failed")
        self.capture("2026-11-14-ci.md",
                     f"Run `111`, verbatim:\n\n```\nstep one failed\n```\n\n{block}")
        self.assertEqual(verify(self.ledger(block), self.repo), (1, 0, []))

    def test_three_outcomes_never_collapse(self) -> None:
        self.capture("2026-11-14-ci.md", "run 111\ngood line\n")
        body = "\n".join([
            anchor("commit", self.head, "2026-11-10", "+beta line"),
            anchor("commit", "deadbeef", "2026-11-10", "+beta line"),
            anchor("run", "222", "2026-08-01", "gone forever"),
            anchor("run", "111", "2026-11-14", "good line"),
        ])
        checked, unverifiable, failures = verify(self.ledger(body), self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (2, 1, 1))


    def test_moving_commit_refs_are_rejected(self) -> None:
        for ref in ("HEAD", self.branch):
            led = self.ledger(anchor("commit", ref, "2026-11-10", "+beta line"))
            checked, unverifiable, failures = verify(led, self.repo)
            self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1), ref)

    def test_run_ref_must_be_digits(self) -> None:
        self.capture("2026-11-14-ci.md", "run 111\n0 stale, 0 missing-source\n")
        for ref in ("*", "run-111", "11?"):
            led = self.ledger(anchor("run", ref, "2026-11-14", "0 stale, 0 missing-source"))
            checked, unverifiable, failures = verify(led, self.repo)
            self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1), ref)

    def test_range_endpoints_must_be_a_sha_or_an_iso_date(self) -> None:
        for ref in (f"HEAD..{self.head}", f"{self.first}..{self.branch}",
                    f"{self.first}..2026-13-45", f"{self.first}..yesterday"):
            led = self.ledger(anchor("range", ref, "2026-11-10", "+beta line"))
            checked, unverifiable, failures = verify(led, self.repo)
            self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1), ref)

    def test_a_short_commit_ref_is_rejected(self) -> None:
        led = self.ledger(anchor("commit", self.head[:5], "2026-11-10", "+beta line"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))


    def test_a_non_git_repo_raises_instead_of_reporting_expired_evidence(self) -> None:
        plain = self.tmp / "not-a-repo"
        plain.mkdir()
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line"))
        with self.assertRaises(mod.GitEnvironmentError):
            verify(led, plain)

    def test_a_missing_repo_directory_raises(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line"))
        with self.assertRaises(mod.GitEnvironmentError):
            verify(led, self.tmp / "nowhere")

    def test_a_repo_without_head_raises(self) -> None:
        empty = self.tmp / "no-commits"
        empty.mkdir()
        git(empty, "init", "-q")
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line"))
        with self.assertRaises(mod.GitEnvironmentError):
            verify(led, empty)


    def test_range_date_before_the_root_commit_fails_in_complete_history(self) -> None:
        led = self.ledger(anchor("range", f"2026-10-01..{self.head}", "2026-11-10",
                                 "+beta line"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))

    def test_range_date_before_the_root_commit_is_unverifiable_when_shallow(self) -> None:
        shallow = self.tmp / "shallow-range"
        subprocess.run(
            ["git", "clone", "-q", "--depth", "1", f"file://{self.repo}", str(shallow)],
            check=True, capture_output=True,
        )
        led = self.ledger(anchor("range", f"2026-10-01..{self.head}", "2026-11-10",
                                 "+beta line"))
        self.assertEqual(verify(led, shallow), (0, 1, []))


    def test_empty_excerpt_fails(self) -> None:
        led = self.ledger("**Artifact anchor:**\n"
                          f"- kind: commit\n- ref: {self.head}\n"
                          "- date: 2026-11-10\n- excerpt:\n")
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))

    def test_whitespace_only_excerpt_fails(self) -> None:
        for raw in ('" "', '"   "', '"    "', "'\t'"):
            led = self.ledger(anchor("commit", self.head, "2026-11-10", raw))
            checked, unverifiable, failures = verify(led, self.repo)
            self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1), raw)
            self.assertIn("excerpt", failures[0], raw)

    def test_a_present_but_empty_field_fails(self) -> None:
        led = self.ledger("**Artifact anchor:**\n- kind: file\n- ref:\n"
                          "- date: 2026-11-10\n- excerpt: notes.md\n")
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))

    def test_a_one_character_excerpt_fails(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))


    def test_diff_scaffolding_excerpts_fail(self) -> None:
        for raw in ("---", "+++", "@@", "----", "++++", "====", "@@@@",
                    "diff --git", "index", "--- a", "+++ b",
                    "No newline at end of file", "Binary files differ"):
            led = self.ledger(anchor("commit", self.head, "2026-11-10", raw))
            checked, unverifiable, failures = verify(led, self.repo)
            self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1), raw)
            self.assertIn("excerpt", failures[0], raw)

    def test_scaffolding_check_is_not_always_on(self) -> None:
        line = "diff --git a/notes.md b/notes.md"
        led = self.ledger(anchor("commit", self.head, "2026-11-10", line))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, failures), (1, 0, []))

    def test_scaffolding_match_ignores_case_and_spacing(self) -> None:
        for raw in ("DIFF --GIT", "diff  --git", "  diff --git  ",
                    "NO NEWLINE AT END OF FILE"):
            led = self.ledger(anchor("commit", self.head, "2026-11-10", raw))
            checked, unverifiable, failures = verify(led, self.repo)
            self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1), raw)

    def test_a_short_but_specific_excerpt_still_passes(self) -> None:
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta"))
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, failures), (1, 0, []))


    def test_duplicate_field_fails(self) -> None:
        led = self.ledger(
            "**Artifact anchor:**\n- kind: commit\n- ref: deadbeef\n"
            f"- ref: {self.head}\n- date: 2026-11-10\n- excerpt: +beta line\n"
        )
        checked, unverifiable, failures = verify(led, self.repo)
        self.assertEqual((checked, unverifiable, len(failures)), (0, 0, 1))
        self.assertIn("ref", failures[0])


    def test_unknown_kind_and_missing_field_fail(self) -> None:
        bad_kind = self.ledger(anchor("video", "x", "2026-11-10", "some evidence"))
        self.assertEqual(len(verify(bad_kind, self.repo)[2]), 1)
        missing = self.ledger("**Artifact anchor:**\n- kind: commit\n- ref: abcdef1\n")
        self.assertEqual(len(verify(missing, self.repo)[2]), 1)

    def run_cli(self, ledger: Path, repo: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(CLI), "--ledger", str(ledger),
             "--repo", str(repo or self.repo)],
            capture_output=True, text=True,
        )

    def test_cli_exit_codes(self) -> None:
        ok = self.run_cli(self.ledger(anchor("commit", self.head, "2026-11-10", "+beta")))
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = self.run_cli(self.ledger(anchor("commit", "deadbeef", "2026-11-10", "+beta")))
        self.assertEqual(bad.returncode, 1)
        expired = self.run_cli(self.ledger(anchor("run", "9", "2026-08-01", "0 stale")))
        self.assertEqual(expired.returncode, 0)
        self.assertIn("unverifiable", expired.stdout)

    def test_cli_reports_an_environment_error_separately_from_a_failure(self) -> None:
        plain = self.tmp / "cli-not-a-repo"
        plain.mkdir()
        led = self.ledger(anchor("commit", self.head, "2026-11-10", "+beta line"))
        out = self.run_cli(led, repo=plain)
        self.assertEqual(out.returncode, 2, out.stdout + out.stderr)
        self.assertIn("not inside a git work tree", out.stderr)


    def test_the_module_makes_no_network_call(self) -> None:
        self.capture("2026-11-14-ci.md", "run 111\ngood line\n")
        led = self.ledger("\n".join([
            anchor("commit", self.head, "2026-11-10", "+beta line"),
            anchor("file", "notes.md", "2026-11-10", "beta line"),
            anchor("range", f"{self.first}..{self.head}", "2026-11-10", "+beta line"),
            anchor("run", "111", "2026-11-14", "good line"),
            anchor("run", "999", "2026-08-01", "expired evidence"),
            anchor("commit", "deadbeef", "2026-11-10", "+beta line"),
        ]))
        seen: list[list[str]] = []

        class RecordingPopen(subprocess.Popen):
            def __init__(self, argv, *a, **kw):
                seen.append(list(argv))
                super().__init__(argv, *a, **kw)

        with mock.patch.object(mod.subprocess, "Popen", RecordingPopen), \
                mock.patch.object(socket, "socket",
                                  side_effect=AssertionError("network call")), \
                mock.patch.object(socket, "create_connection",
                                  side_effect=AssertionError("network call")):
            checked, unverifiable, failures = verify(led, self.repo)

        self.assertEqual((checked, unverifiable, len(failures)), (4, 1, 1))
        self.assertTrue(seen, "the verifier ran no subprocess at all")
        allowed = {"cat-file", "show", "log", "rev-parse"}
        for argv in seen:
            self.assertEqual(argv[0], "git", argv)
            self.assertIn(argv[1], allowed, argv)


    def _failing_git(self, subcommand: str, extra: tuple[str, ...] = ()):
        real = mod.run_git

        def fake(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
            if args[0] == subcommand and args[1:1 + len(extra)] == extra:
                return subprocess.CompletedProcess(["git", *args], 128, "", "boom")
            return real(repo, *args)
        return mock.patch.object(mod, "run_git", fake)

    def test_a_git_log_failure_raises_not_none(self) -> None:
        with self._failing_git("log"), self.assertRaises(mod.GitEnvironmentError):
            mod.last_commit_on_or_before(self.repo, "2026-11-10")
        led = self.ledger(anchor("file", "notes.md", "2026-11-10", "alpha line"))
        with self._failing_git("log"), self.assertRaises(mod.GitEnvironmentError):
            verify(led, self.repo)

    def test_a_git_show_failure_raises(self) -> None:
        with self._failing_git("show", ("-s",)), self.assertRaises(mod.GitEnvironmentError):
            mod.committer_date_utc(self.repo, self.head)


    def _example(self, fence: str) -> str:
        run = len(fence) - len(fence.lstrip(fence[0]))
        body = anchor('commit', self.head, '2026-11-10', '+beta line')
        return f"{fence}\n{body}{fence[0] * run}\n"

    def test_a_fenced_example_contributes_no_anchor(self) -> None:
        for fence in ("```", "```markdown", "~~~", "~~~text", "````"):
            led = self.ledger(self._example(fence))
            self.assertEqual(verify(led, self.repo), (0, 0, []), fence)

    def test_a_fenced_orphan_kind_line_is_not_a_failure(self) -> None:
        led = self.ledger("```\n- kind: commit\n```\n")
        self.assertEqual(verify(led, self.repo), (0, 0, []))

    def test_an_anchor_after_a_closing_fence_is_still_found(self) -> None:
        body = self._example("```") + "\n" + anchor(
            "commit", self.head, "2026-11-10", "+beta line")
        self.assertEqual(verify(self.ledger(body), self.repo), (1, 0, []))
        orphan = "```\n- kind: commit\n```\n- kind: commit\n"
        _, _, failures = verify(self.ledger(orphan), self.repo)
        self.assertEqual(len(failures), 1)
        self.assertIn("line 4", failures[0])

    def test_an_unclosed_fence_fails_and_names_its_line(self) -> None:
        body = "intro\n```\n" + anchor("commit", "0" * 40, "2026-11-10", "+beta line")
        result = verify(self.ledger(body), self.repo)
        self.assertNotEqual(result, (0, 0, []))
        failures = result[2]
        self.assertEqual(len(failures), 1)
        self.assertIn("line 2", failures[0])
        self.assertIn("not checked", failures[0])

    def test_an_unclosed_fence_with_no_anchor_after_it_still_fails(self) -> None:
        for body in ("~~~text\nsome prose\n", "text\n\n```\n"):
            failures = verify(self.ledger(body), self.repo)[2]
            self.assertEqual(len(failures), 1, body)
            self.assertIn("never closed", failures[0])

    def test_a_closed_fence_raises_no_unclosed_failure(self) -> None:
        body = "```\ncode\n```\n" + anchor("commit", self.head, "2026-11-10", "+beta line")
        self.assertEqual(verify(self.ledger(body), self.repo), (1, 0, []))


if __name__ == "__main__":
    unittest.main()
