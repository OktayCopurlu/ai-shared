import json
import os
import subprocess
import sys


def build_override(resolved_config, required_servers, inherited_override):
    servers = resolved_config.get("mcp", {})
    missing = set(required_servers) - servers.keys()
    if missing:
        raise ValueError("Job MCP definitions missing: " + ", ".join(sorted(missing)))

    override = dict(inherited_override)
    override["mcp"] = {name: {"enabled": name in required_servers} for name in servers}

    return override


def main():
    with open(sys.argv[1]) as config_file:
        job = json.load(config_file)
    resolved = json.loads(subprocess.check_output(["opencode", "debug", "config"], text=True, timeout=60))
    inherited = json.loads(os.environ.get("OPENCODE_CONFIG_CONTENT", "{}"))
    print(json.dumps(build_override(resolved, job["mcp_servers"], inherited)))


if __name__ == "__main__":
    main()
