import os
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ACTION = ROOT / ".github/actions/agents-block-sync/action.yml"
FETCH, PREPARE, PUBLISH = (
    textwrap.dedent(step.split("\n\n", 1)[0])
    for step in ACTION.read_text().split("      run: |\n")[1:]
)
START = b"<!-- agent-rules:start -->"
END = b"<!-- agent-rules:end -->"
BEFORE = b"# Local rules\r\n\r\n" + START + b"\r\nOld\r\n" + END + b"\r\n\r\nLocal tail\r\n"


class SyncWorkflowTest(unittest.TestCase):
    def test_pending_refreshes_share_a_queue(self):
        for name in ("sync-agent-rules.yml", "sync-agent-workflows.yml"):
            with self.subTest(workflow=name):
                workflow = (ROOT / ".github/workflows" / name).read_text()
                self.assertIn("concurrency:\n  group: repository-rules-sync\n  queue: max\n", workflow)


class BlockSyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.fixture = Path(temp.name)
        self.repo = self.fixture / "repo"
        self.repo.mkdir()
        self.target = self.repo / "AGENTS.md"
        self.target.write_bytes(BEFORE)
        (self.repo / "other.md").write_text("other\n")
        (self.repo / "linked.md").symlink_to(self.target.name)
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("add", ".")
        self.git("commit", "-m", "Initial rules")
        self.remote = self.fixture / "remote.git"
        self.git("init", "--bare", str(self.remote))
        self.git("config", f"url.{self.remote.as_uri()}.insteadOf", "https://github.com/test/caller.git")

        fake_gh = self.fixture / "gh"
        fake_gh.write_text("""#!/bin/sh
printf '%s\\n' "$*" >> "$GH_CALLS"
case "$1 $2 $3" in
    'api repos/RestartFU/agent-rules/commits/main --jq') printf '%040d\\n' 1 ;;
    'api repos/RestartFU/agent-rules/contents/docs/shared-rules.md?ref=0000000000000000000000000000000000000001 -H')
        cat "$UPSTREAM" ;;
    'pr list --repo') printf '%s' "${OPEN_PR:-}" ;;
    'pr create --repo') echo https://github.com/test/caller/pull/42 ;;
    'pr merge https://github.com/test/caller/pull/42') ;;
    *) exit 1 ;;
esac
""")
        fake_gh.chmod(0o755)
        self.source = self.fixture / "rules.md"
        self.source.write_bytes(START + b"\nNew instruction\n" + END + b"\n")
        self.log = self.fixture / "gh.log"
        self.output = self.fixture / "output"
        self.env = {
            **os.environ,
            "PATH": f"{self.fixture}{os.pathsep}{os.environ['PATH']}",
            "UPSTREAM": str(self.source),
            "GH_CALLS": str(self.log),
            "RUNNER_TEMP": str(self.fixture),
            "GITHUB_OUTPUT": str(self.output),
            "GITHUB_REPOSITORY": "test/caller",
            "GITHUB_SERVER_URL": "https://github.com",
            "GITHUB_RUN_ID": "55",
            "GITHUB_RUN_ATTEMPT": "1",
            "FILES": "AGENTS.md",
            "CHECK": "",
            "MERGE": "true",
            "SCRIPT": str(ROOT / "scripts/prepare_block_sync.py"),
            "REF_TYPE": "branch",
            "BASE": "main",
        }
        self.run_step(FETCH)
        fetched = dict(line.split("=", 1) for line in self.output.read_text().splitlines())
        self.env.update(SOURCE=fetched["file"], SOURCE_SHA=fetched["sha"], BASE_SHA=self.git("rev-parse", "HEAD"))

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, stderr=subprocess.PIPE, text=True).strip()

    def run_step(self, script, *, ok=True):
        result = subprocess.run(["bash", "-e", "-o", "pipefail", "-c", script],
                                cwd=self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_publish_only_the_updated_block(self):
        self.run_step(PREPARE)
        self.assertIn("changed=true", self.output.read_text())
        self.assertEqual(self.target.read_bytes(), BEFORE.replace(b"Old", b"New instruction"))
        self.run_step(PUBLISH)
        self.assertEqual(self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"), "AGENTS.md")
        self.assertIn("refs/heads/agent-rules-sync/55-1", self.git("ls-remote", str(self.remote)))
        self.assertIn("--squash --auto --delete-branch --match-head-commit", self.log.read_text())

    def test_current_block_skips_publish(self):
        Path(self.env["SOURCE"]).write_bytes(START + b"\nOld\n" + END + b"\n")
        self.assertIn("Rules blocks are current.", self.run_step(PREPARE))
        self.assertNotIn("changed=true", self.output.read_text())
        self.assertEqual(self.target.read_bytes(), BEFORE)

    def test_validation_cannot_edit_local_prose(self):
        self.env["CHECK"] = "printf 'extra rule\\n' >> AGENTS.md"
        self.assertIn("expected only the proposed rules block update", self.run_step(PREPARE, ok=False))
        self.assertNotIn("changed=true", self.output.read_text())

    def test_validation_failure_stops_publish(self):
        self.env["CHECK"] = "false"
        self.run_step(PREPARE, ok=False)
        self.assertNotIn("changed=true", self.output.read_text())

    def test_symlink_and_file_without_markers_are_rejected(self):
        for path in ("linked.md", "other.md"):
            with self.subTest(path=path):
                self.env["FILES"] = f"AGENTS.md {path}"
                self.run_step(PREPARE, ok=False)
                self.assertEqual(self.target.read_bytes(), BEFORE)

    def test_existing_pr_prevents_another_push(self):
        self.run_step(PREPARE)
        self.env["OPEN_PR"] = "https://github.com/test/caller/pull/41"
        self.assertIn("already open", self.run_step(PUBLISH))
        self.assertEqual(self.git("ls-remote", str(self.remote)), "")
