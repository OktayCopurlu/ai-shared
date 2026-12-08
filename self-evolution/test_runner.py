import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from job_config import build_override


class RunnerArgumentsTest(unittest.TestCase):
    def test_disabled_job_removes_login_plist(self):
        setup = (Path(__file__).parent.parent / "setup.sh").read_text()
        disabled_branch = setup.split('      launchctl unload "$AGENTS_DIR/${label}.plist"', 1)[1].split('      continue', 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            plist = Path(directory) / "test-job.plist"
            plist.write_text("existing launch agent")
            subprocess.run(["bash", "-c", 'AGENTS_DIR="$1"; label=test-job; job_name=test-job; true' + disabled_branch, "bash", directory], check=True, capture_output=True)
            self.assertFalse(plist.exists())

    def test_journal_preserves_dirty_target_workspace(self):
        runner = (Path(__file__).parent / "runner.sh").read_text()
        prepare = "prepare_run_environment() {" + runner.split("prepare_run_environment() {", 1)[1].split("\nacquire_lock()", 1)[0]
        config = json.loads((Path(__file__).parent / "jobs/weekly-work-journal/job.json").read_text())
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "--quiet", directory], check=True)
            (Path(directory) / "notes.md").write_text("uncommitted notes")
            script = '''
set -eu
SOURCE_CHECKOUT="$1"
RUN_DIR="$1"
AUTOMATION_DIR="$1"
SOURCE_RUN_LOG="$1/run-log.jsonl"
ISOLATE_DIRTY_TARGET="$2"
''' + prepare + '\nprepare_run_environment\nprintf "%s" "$RUN_DIR"'
            run_dir = subprocess.check_output(["bash", "-c", script, "bash", directory, str(config.get("isolate_dirty_target", True)).lower()], text=True)
            self.assertEqual(run_dir, directory)

    def test_job_mcp_selection_overrides_interactive_toggles(self):
        override = build_override({"mcp": {"slack": {"enabled": False}, "gmail": {"enabled": True}}},
                                  ["slack"], {"model": "provider/model"})
        self.assertEqual(override, {"model": "provider/model", "mcp": {"slack": {"enabled": True}, "gmail": {"enabled": False}}})

    def test_missing_job_server_fails_explicitly(self):
        with self.assertRaises(ValueError):
            build_override({"mcp": {}}, ["slack"], {})

    def test_attachment_ends_before_run_message(self):
        runner = (Path(__file__).parent / "runner.sh").read_text()
        attachment_branch = runner.split('elif [[ -f "$COMMAND_FILE" ]]; then\n', 1)[1].split('\nelse\n', 1)[0]
        script = '''
RUN_DIR='/workspace with spaces'
MODEL='provider/model'
COMMAND_FILE='/job with spaces/command.md'
VARIANT='high'
MESSAGE='Run ID: 20261124-150445'
''' + attachment_branch + '\nprintf "%s\\0" "${ARGS[@]}"'
        arguments = subprocess.check_output(["bash", "-c", script]).decode().split("\0")[:-1]
        separator = arguments.index("--")
        self.assertEqual(arguments[separator + 1:], ["Run ID: 20261124-150445"])
        self.assertEqual(arguments[arguments.index("--file") + 1], "/job with spaces/command.md")

    def test_pr_feedback_is_disabled(self):
        config = json.loads((Path(__file__).parent / "jobs/self-evolution-from-pr-feedback/job.json").read_text())
        self.assertIs(config["enabled"], False)

    def test_required_reads_wrap_json_run_arguments(self):
        runner = (Path(__file__).parent / "runner.sh").read_text()
        guard = runner.split('if jq -e \'.required_read_tools | length > 0\'', 1)[1].split('\nfi', 1)[0]
        guard = 'if true' + guard
        script = '''
AUTOMATION_DIR='/automation with spaces'
JOB_FILE='/job with spaces/job.json'
ARGS=(opencode run --dir '/workspace with spaces' --model provider/model --file '/job with spaces/command.md' -- 'Run ID: test')
''' + guard + '\nfi\nprintf "%s\\0" "${ARGS[@]}"'
        arguments = subprocess.check_output(["bash", "-c", script]).decode().split("\0")[:-1]
        self.assertEqual(arguments[:7], ["python3", "/automation with spaces/job_run.py", "/job with spaces/job.json", "opencode", "run", "--format", "json"])
        self.assertEqual(arguments[-2:], ["--", "Run ID: test"])


if __name__ == "__main__":
    unittest.main()
