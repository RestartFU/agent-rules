#!/usr/bin/env python3

import argparse
import json
import subprocess
import tempfile
from pathlib import Path


DIRECTORY = Path(__file__).resolve().parent
LOG_HELPER = DIRECTORY.parent / "scripts/agent-log"


def replay(scenario):
    with tempfile.TemporaryDirectory() as root:
        archive = Path(root)
        for session, note in scenario["sessions"].items():
            (archive / f"{session}.txt").write_text(note)
        transcripts = list(archive.glob("*.txt"))
        expected = f"Reviewed {scenario['head']}"
        baseline_verified = expected in [path.read_text() for path in transcripts]
        scoped_verified = (archive / f"{scenario['session']}.txt").read_text() == expected
        if not baseline_verified or not scoped_verified:
            raise ValueError("recovery did not find the expected reviewed commit")
        command = ["sh", "-c", 'i=0; while [ "$i" -lt "$1" ]; do echo "build record $i"; '
                   'i=$((i + 1)); done; echo "test diagnostic"; exit 7', "fixture",
                   str(scenario["verbose_records"])]
        baseline_log = subprocess.run(command, capture_output=True)
        result = subprocess.run(["env", f"XDG_STATE_HOME={root}", str(LOG_HELPER), *command],
                                capture_output=True)
        lines = result.stdout.decode().splitlines()
        path = Path(lines[0].split(" · Log ", 1)[1])
        if result.returncode != baseline_log.returncode or path.read_bytes() != baseline_log.stdout:
            raise ValueError("agent-log changed the exit status or lost the full log")
        if lines[-1] != "test diagnostic":
            raise ValueError("agent-log lost the final diagnostic")

    summary = "\n".join(scenario["context"].values())
    verbose_context = "\n".join([summary] + list(scenario["sessions"].values()) * 6)
    required = {"goal", "worktree", "commit", "verified", "next"}

    triaged = set()
    preflight_errors = 0
    for job, status in scenario["status_samples"]:
        if status == "failure":
            triaged.add(job)
        elif status not in {"running", "success"}:
            preflight_errors += 1

    return {
        "session_recovery": {"files_opened_baseline": len(transcripts), "files_opened_scoped": 1,
                             "reviewed_commit": scenario["head"]},
        "context_management": {"fixture_bytes": len(verbose_context.encode()),
                               "working_record_bytes": len(summary.encode())},
        "command_output": {"full_log_lines": len(baseline_log.stdout.splitlines()),
                           "reported_lines": len(lines), "exit_status": result.returncode},
        "resource_awareness": {"job_requests": len(scenario["job_ids"]),
                               "jobs_after_deduplication": len(set(scenario["job_ids"]))},
        "task_handoff": {"required_fields": len(required),
                         "present_fields": sum(bool(scenario["handoff"].get(key)) for key in required)},
        "scheduled_checks": {"status_polls": len(scenario["status_samples"]),
                             "unique_triage_requests": len(triaged), "preflight_errors": preflight_errors},
    }


def main():
    parser = argparse.ArgumentParser(description="Replay synthetic operating scenarios.")
    parser.add_argument("--check", action="store_true", help="Compare against committed results")
    args = parser.parse_args()
    scenario = json.loads((DIRECTORY / "scenario.json").read_text())
    output = json.dumps(replay(scenario), indent=2) + "\n"
    print(output, end="")
    if args.check and output != (DIRECTORY / "results.json").read_text():
        raise SystemExit("Evaluation results differ")


if __name__ == "__main__":
    main()
