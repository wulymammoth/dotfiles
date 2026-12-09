import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "codex-config" / ".codex" / "hooks" / "compaction-context"


def run_hook(mode, payload, raw_stdin=None):
    stdin = raw_stdin if raw_stdin is not None else json.dumps(payload)
    return subprocess.run(
        [str(SCRIPT), mode],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=30,
    )


def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record) + "\n")


def claude_prompt(text, **extra):
    record = {"type": "user", "message": {"role": "user", "content": text}}
    record.update(extra)
    return record


def codex_user_item(*texts):
    return {
        "type": "response_item",
        "payload": {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": text} for text in texts],
        },
    }


def git(cwd, *args):
    subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=True,
        capture_output=True,
        env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull},
    )


class CompactionContextTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_script_is_executable_and_uses_system_python(self):
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        self.assertEqual(SCRIPT.read_text().splitlines()[0], "#!/usr/bin/python3")

    def test_pre_compact_prints_bounded_preservation_checklist(self):
        result = run_hook("pre-compact", {"trigger": "auto"})
        self.assertEqual(result.returncode, 0, result.stderr)
        for phrase in (
            "verbatim",
            "approvals",
            "branch",
            "worktree",
            "uncommitted",
            "next step",
            "rejected",
        ):
            self.assertIn(phrase, result.stdout.lower())
        self.assertLess(len(result.stdout), 10000)

    def test_post_compact_replays_recent_claude_prompts_verbatim(self):
        transcript = self.root / "claude.jsonl"
        write_jsonl(
            transcript,
            [
                claude_prompt("first request"),
                {"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"}]}},
                claude_prompt("<command-name>/model</command-name>"),
                claude_prompt("<local-command-stdout>Set model</local-command-stdout>"),
                claude_prompt("caveat", isMeta=True),
                {
                    "type": "user",
                    "message": {"content": [{"type": "tool_result", "content": "tool noise"}]},
                },
                {
                    "type": "user",
                    "message": {
                        "content": [
                            {"type": "text", "text": "pasted screenshot request"},
                            {"type": "image", "source": {}},
                        ]
                    },
                },
                claude_prompt("old summary", isCompactSummary=True),
                claude_prompt("second request"),
                claude_prompt("third request"),
            ],
        )
        result = run_hook("post-compact", {"transcript_path": str(transcript), "cwd": str(self.root)})
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        for kept in ("first request", "pasted screenshot request", "second request", "third request"):
            self.assertIn(kept, out)
        for dropped in ("/model", "Set model", "caveat", "tool noise", "old summary", "ok\n"):
            self.assertNotIn(dropped, out)
        self.assertLess(out.index("first request"), out.index("third request"))

    def test_post_compact_keeps_only_the_five_most_recent_requests(self):
        transcript = self.root / "claude.jsonl"
        write_jsonl(transcript, [claude_prompt("request %d" % n) for n in range(1, 9)])
        out = run_hook("post-compact", {"transcript_path": str(transcript), "cwd": str(self.root)}).stdout
        for n in (1, 2, 3):
            self.assertNotIn("request %d\n" % n, out)
        for n in (4, 5, 6, 7, 8):
            self.assertIn("request %d" % n, out)

    def test_post_compact_truncates_long_requests_and_bounds_output(self):
        transcript = self.root / "claude.jsonl"
        write_jsonl(transcript, [claude_prompt("x" * 5000) for _ in range(5)])
        out = run_hook("post-compact", {"transcript_path": str(transcript), "cwd": str(self.root)}).stdout
        self.assertIn("[truncated]", out)
        self.assertLess(len(out), 9000)

    def test_post_compact_replays_codex_user_messages_without_injected_wrappers(self):
        transcript = self.root / "rollout.jsonl"
        write_jsonl(
            transcript,
            [
                codex_user_item("# AGENTS.md instructions for /repo\n\nrules"),
                codex_user_item("<environment_context>\n  <cwd>/repo</cwd>\n</environment_context>"),
                codex_user_item("first codex request"),
                {"type": "compacted", "payload": {"message": "", "replacement_history": []}},
                codex_user_item('<image name=[Image #1] path="/tmp/a.png">', "look at this screenshot"),
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": "assistant noise"}],
                    },
                },
                codex_user_item("second codex request"),
            ],
        )
        result = run_hook("post-compact", {"transcript_path": str(transcript), "cwd": str(self.root)})
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        for kept in ("first codex request", "look at this screenshot", "second codex request"):
            self.assertIn(kept, out)
        for dropped in ("AGENTS.md instructions", "environment_context", "Image #1", "assistant noise"):
            self.assertNotIn(dropped, out)

    def test_post_compact_reports_live_git_state(self):
        repo = self.root / "repo"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "task-branch")
        git(repo, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "initial commit")
        (repo / "dirty.txt").write_text("change\n")
        out = run_hook("post-compact", {"transcript_path": str(self.root / "missing.jsonl"), "cwd": str(repo)}).stdout
        self.assertIn("task-branch", out)
        self.assertIn("initial commit", out)
        self.assertIn("1 uncommitted", out)

    def test_post_compact_tolerates_missing_transcript_non_repo_and_bad_input(self):
        result = run_hook("post-compact", {"transcript_path": str(self.root / "missing.jsonl"), "cwd": str(self.root)})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("transcript unavailable", result.stdout)
        self.assertIn("not a git repository", result.stdout)

        bad = run_hook("post-compact", None, raw_stdin="not json")
        self.assertEqual(bad.returncode, 0, bad.stderr)
        self.assertIn("Post-compaction recovery", bad.stdout)

    def test_post_compact_states_that_verbatim_sources_outrank_the_summary(self):
        out = run_hook("post-compact", {"cwd": str(self.root)}).stdout
        self.assertIn("outrank the compacted summary", out)
        self.assertIn("ask", out)

    def test_unknown_mode_fails_without_blocking(self):
        result = run_hook("bogus", {})
        self.assertEqual(result.returncode, 1)
        self.assertIn("usage", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
