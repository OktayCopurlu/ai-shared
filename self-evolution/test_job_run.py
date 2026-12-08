import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from job_run import has_successful_read, run_with_required_reads, wait_for_network


class FakeProcess:
    def __init__(self, events, exit_code=0):
        self.stdout = io.StringIO("\n".join(json.dumps(event) for event in events))
        self.exit_code = exit_code

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def wait(self):
        return self.exit_code

    def kill(self):
        self.exit_code = -9


def tool_event(tool, output, status="completed"):
    return {"type": "tool_use", "part": {"tool": tool, "state": {"status": status, "output": json.dumps(output)}}}


class RequiredReadsTest(unittest.TestCase):
    def run_processes(self, processes):
        self.output = io.StringIO()
        with patch("job_run.subprocess.Popen", side_effect=processes), redirect_stdout(self.output):
            return run_with_required_reads(["opencode", "run"], ["slack_slack_search_public"], attempts=2, retry_delay=0)

    def test_startup_failure_recovers_in_fresh_process(self):
        success = tool_event("slack_slack_search_public", {"results": "14 messages", "pagination_info": "End"})
        self.assertEqual(self.run_processes([FakeProcess([]), FakeProcess([success])]), 0)

    def test_exhausted_startup_failure_returns_failure(self):
        self.assertNotEqual(self.run_processes([FakeProcess([]), FakeProcess([])]), 0)

    def test_completed_error_payload_does_not_satisfy_read(self):
        failure = tool_event("slack_slack_search_public", {"isError": True, "error": "unavailable"})
        self.assertNotEqual(self.run_processes([FakeProcess([failure]), FakeProcess([failure])]), 0)

    def test_collection_without_required_read_fails_without_replay(self):
        mutation = tool_event("apply_patch", {"output": "written"})
        self.assertNotEqual(self.run_processes([FakeProcess([mutation])]), 0)

    def test_empty_successful_search_satisfies_live_read(self):
        empty = tool_event("slack_slack_search_public", {"results": "No results", "pagination_info": "End"})
        self.assertEqual(self.run_processes([FakeProcess([empty])]), 0)

    def test_in_progress_read_events_do_not_latch_failure(self):
        tool = "slack_slack_search_public"
        events = [tool_event(tool, {}, status) for status in ("pending", "running")]
        events.append(tool_event(tool, {"results": "No results", "pagination_info": "End"}))
        self.assertEqual(self.run_processes([FakeProcess(events)]), 0)

    def test_source_bodies_are_excluded_from_operational_output(self):
        private_body = "SOURCE BODY MUST NOT APPEAR"
        success = tool_event("slack_slack_search_public", {"results": private_body, "pagination_info": "End"})
        self.run_processes([FakeProcess([success])])
        self.assertNotIn(private_body, self.output.getvalue())

    def test_partial_probe_success_recovers_in_fresh_process(self):
        slack = tool_event("slack_slack_search_public", {"results": "", "pagination_info": "End"})
        drive = tool_event("google-drive_search_files", {"files": []})
        calendar = tool_event("google-calendar_list_events", {"events": []})
        with patch("job_run.subprocess.Popen", side_effect=[FakeProcess([slack]), FakeProcess([slack, drive, calendar])]), redirect_stdout(io.StringIO()):
            exit_code = run_with_required_reads(["opencode", "run"], ["slack_slack_search_public", "google-drive_search_files", "google-calendar_list_events"], attempts=2, retry_delay=0)
        self.assertEqual(exit_code, 0)

    def test_google_error_does_not_satisfy_read(self):
        failure = tool_event("google-calendar_list_events", {"error": {"code": 403}, "events": []})
        self.assertFalse(has_successful_read(failure, ["google-calendar_list_events"]))

    def test_missing_google_payload_does_not_satisfy_read(self):
        failure = tool_event("google-drive_search_files", {"message": "connected"})
        self.assertFalse(has_successful_read(failure, ["google-drive_search_files"]))

    def test_network_failure_prevents_model_start(self):
        with patch("job_run.wait_for_network", return_value=False), patch("job_run.subprocess.Popen", side_effect=AssertionError("model must not start")):
            self.assertNotEqual(run_with_required_reads(["opencode"], [], network_urls=["https://example.com"]), 0)

    def test_network_readiness_recovers_after_failure(self):
        with patch("job_run.check_network_endpoint", side_effect=[False, True]), redirect_stdout(io.StringIO()):
            self.assertTrue(wait_for_network(["https://example.com"], attempts=2, retry_delay=0))

    def test_stalled_startup_is_terminated(self):
        with redirect_stdout(io.StringIO()):
            exit_code = run_with_required_reads([sys.executable, "-c", "import time; time.sleep(30)"], ["slack_slack_search_public"], attempts=1, startup_timeout=0.1)
        self.assertNotEqual(exit_code, 0)

    def test_required_source_failure_after_startup_returns_failure(self):
        success = tool_event("slack_slack_search_public", {"results": "", "pagination_info": "End"})
        failure = tool_event("slack_slack_search_public", {"isError": True, "error": "timeout"})
        self.assertNotEqual(self.run_processes([FakeProcess([success, failure])]), 0)


if __name__ == "__main__":
    unittest.main()
