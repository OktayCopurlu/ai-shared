import json
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse


READ_RESPONSE_KEYS = {
    "slack_slack_search_public": {"results", "pagination_info"},
    "google-drive_search_files": {"files"},
    "google-calendar_list_events": {"events"},
}


def classify_failure(payload):
    text = json.dumps(payload).lower()
    for category, markers in (
        ("dns", ("enotfound", "eai_again", "getaddrinfo")),
        ("timeout", ("timeout", "timed out")),
        ("authentication", ("unauthorized", "invalid_grant", "401")),
        ("permission", ("forbidden", "insufficient_scope", "403")),
        ("tls", ("certificate", "tls", "ssl")),
        ("connection", ("econn", "fetch failed", "server unavailable")),
    ):
        if any(marker in text for marker in markers):
            return category

    return "unclassified"


def check_network_endpoint(url):
    try:
        probe = subprocess.run(
            ["curl", "--silent", "--head", "--output", "/dev/null", "--write-out", "%{http_code}",
             "--connect-timeout", "5", "--max-time", "10", url],
            capture_output=True, text=True, timeout=15,
        )
    except subprocess.TimeoutExpired:
        print(f"Network {urlparse(url).hostname}: probe_deadline", flush=True)
        return False
    category = {5: "proxy_dns", 6: "dns", 7: "connect", 28: "timeout", 35: "tls", 60: "certificate"}.get(probe.returncode, "network")
    has_response = probe.returncode == 0 and probe.stdout.strip() != "000"
    print(f"Network {urlparse(url).hostname}: {'reachable' if has_response else category}", flush=True)

    return has_response


def wait_for_network(urls, attempts=3, retry_delay=15):
    for attempt in range(1, attempts + 1):
        with ThreadPoolExecutor(max_workers=5) as executor:
            is_ready = all(list(executor.map(check_network_endpoint, urls)))

        if is_ready:
            return True

        if attempt < attempts:
            print(f"Waiting for network readiness ({attempt}/{attempts})", flush=True)
            time.sleep(retry_delay)

    return False


def has_successful_read(event, required_tools):
    part = event.get("part", {})
    state = part.get("state", {})
    if part.get("tool") not in required_tools or state.get("status") != "completed":
        return False

    output = state.get("output", "")
    if isinstance(output, str):
        try:
            output = json.loads(output)
        except ValueError:
            return False

    keys = READ_RESPONSE_KEYS.get(part.get("tool"))

    if not (isinstance(output, dict) and not output.get("isError") and not output.get("error")
            and keys is not None and keys <= output.keys()):
        return False

    if part.get("tool") == "google-drive_search_files":
        return isinstance(output["files"], list)

    if part.get("tool") == "google-calendar_list_events":
        return isinstance(output["events"], list)

    return True


def run_with_required_reads(command, required_tools, attempts=3, retry_delay=15, startup_timeout=180, network_urls=()):
    for attempt in range(1, attempts + 1):
        if network_urls and not wait_for_network(network_urls):
            return 1

        completed_reads = set()
        has_used_other_tools = False
        has_error = False
        has_startup_timeout = threading.Event()
        print(f"Job attempt {attempt}/{attempts}: checking required live reads", flush=True)
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as process:
            previous_handler = signal.getsignal(signal.SIGTERM)

            def terminate_run(signum, frame):
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                sys.exit(124)

            signal.signal(signal.SIGTERM, terminate_run)

            def terminate_startup():
                has_startup_timeout.set()
                process.kill()

            startup_timer = threading.Timer(startup_timeout, terminate_startup)
            startup_timer.daemon = True
            startup_timer.start()
            for line in process.stdout:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue

                part = event.get("part", {})
                tool = part.get("tool")
                if event.get("type") == "error":
                    has_error = True
                    print("OpenCode error category: " + classify_failure(event), flush=True)

                if tool:
                    print(f"Tool {tool}: {part.get('state', {}).get('status', 'unknown')}", flush=True)
                    if has_successful_read(event, required_tools):
                        completed_reads.add(tool)
                        if completed_reads == set(required_tools):
                            startup_timer.cancel()
                    elif tool in required_tools and part.get("state", {}).get("status") in ("completed", "error"):
                        has_error = True
                        print("Required read failure category: " + classify_failure(part.get("state", {})), flush=True)
                    elif tool not in required_tools:
                        has_used_other_tools = True
                        if completed_reads != set(required_tools):
                            print("Startup gate violated: collection began before required reads", flush=True)
                            process.kill()

            exit_code = process.wait()
            startup_timer.cancel()
            signal.signal(signal.SIGTERM, previous_handler)

        missing = set(required_tools) - completed_reads
        if not missing:
            print("Required live reads verified", flush=True)
            return exit_code or int(has_error)

        print("Required live reads missing: " + ", ".join(sorted(missing)), flush=True)
        if has_startup_timeout.is_set():
            print("Startup read deadline exceeded", flush=True)

        if has_used_other_tools or attempt == attempts:
            return exit_code or 1

        print("Retrying in a fresh OpenCode process before collection", flush=True)
        time.sleep(retry_delay)

    return 1


def main():
    with open(sys.argv[1]) as config_file:
        job = json.load(config_file)

    return run_with_required_reads(sys.argv[2:], job["required_read_tools"], network_urls=job.get("network_probe_urls", []))


if __name__ == "__main__":
    sys.exit(main())
