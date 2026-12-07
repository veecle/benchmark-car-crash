#!/usr/bin/env python3
"""Grades a firmware against the hidden level suites in Chiplab.

Usage: harness/grade.py <run name | run folder | firmware ELF>

Needs CHIPLAB_GRADING_API_KEY, from a Chiplab user that no agent gets: the grading project holds
the hidden suites. CHIPLAB_MCP_URL defaults to the local Chiplab server.
"""
import json
import os
import re
import sqlite3
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUITES = sorted((ROOT / "test").glob("level-*.test.ts"))
BOARD = {
    "model": "stm32f4_discovery_crash_recorder",
    "uarts": ["usart1", "usart2", "usart3", "uart4", "uart5"],
}
PROJECT_NAME = "crash-bench-grading"
MCP_URL = os.environ.get("CHIPLAB_MCP_URL", "http://chiplab.localhost:51739/mcp")

# Folders where cargo keeps intermediate copies of the same binary. Not `build`: make projects
# often put their firmware there.
SKIPPED_FOLDERS = {"deps", "incremental", "examples", ".git"}

# A local Chiplab fails many suites at once with "simulation service stream closed", reported as
# an internal server error: 9 firmwares, 72 suites, failed them all. One firmware's levels at once
# always worked.
MAXIMUM_RUNNING_JOBS = len(SUITES)


class Chiplab:
    def __init__(self, url: str, key: str):
        self.url = url
        self.headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        self.next_id = 0
        self._post({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "crash-bench-grade", "version": "1"},
        }})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _post(self, message: dict):
        request = urllib.request.Request(self.url, json.dumps(message).encode(), self.headers)
        with urllib.request.urlopen(request) as response:
            if "mcp-session-id" in response.headers:
                self.headers["mcp-session-id"] = response.headers["mcp-session-id"]
            body = response.read().decode()
        if not body:
            return None
        events = [line[5:] for line in body.splitlines() if line.startswith("data:")]
        return json.loads(events[-1] if events else body)

    def call(self, tool: str, arguments: dict) -> dict:
        self.next_id += 1
        reply = self._post({"jsonrpc": "2.0", "id": self.next_id, "method": "tools/call",
                            "params": {"name": tool, "arguments": arguments}})
        result = reply["result"]
        if result.get("isError"):
            raise RuntimeError(f"{tool} failed: {result['content'][0]['text']}")
        return result.get("structuredContent") or json.loads(result["content"][0]["text"])

    def project_id(self) -> str:
        for project in self.call("list_projects", {})["projects"]:
            if project["name"] == PROJECT_NAME:
                return project["project_id"]
        return self.call("create_project", {"name": PROJECT_NAME})["project_id"]

    def upload(self, project_id: str, path: Path) -> str:
        ticket = self.call("issue_upload_ticket", {"project_id": project_id})
        request = urllib.request.Request(ticket["upload_url"], path.read_bytes(), method="PUT")
        urllib.request.urlopen(request).close()
        return ticket["artifact_id"]

    def download(self, job_id: str, artifact_name: str) -> str:
        ticket = self.call("issue_download_ticket", {"job_id": job_id, "artifact_name": artifact_name})
        try:
            with urllib.request.urlopen(ticket["download_url"]) as response:
                return response.read().decode(errors="replace")
        except urllib.error.HTTPError:
            return ""


def is_arm_executable(path: Path) -> bool:
    try:
        header = path.read_bytes()[:20]
    except OSError:
        return False
    # 32-bit ELF, executable file, Arm machine.
    return header[:5] == b"\x7fELF\x01" and header[16:18] == b"\x02\x00" and header[18:20] == b"\x28\x00"


def find_firmwares(target: Path) -> list[Path]:
    """Every Arm ELF in `target`, newest first.

    The task does not say where the firmware goes, and agents often leave test builds next to it,
    sometimes newer than the real one: so all of them are graded, and the best one counts.
    """
    if target.is_file():
        return [target]

    candidates = [
        path for path in target.rglob("*")
        if path.is_file() and not SKIPPED_FOLDERS & set(path.relative_to(target).parts)
        and is_arm_executable(path)
    ]
    if not candidates:
        sys.exit(f"no Arm ELF firmware found in {target}")
    return sorted(candidates, key=lambda path: path.stat().st_mtime, reverse=True)


def resolve_target(argument: str) -> tuple[Path, str]:
    path = Path(argument).expanduser()
    if not path.exists():
        path = ROOT / "runs" / argument
    if not path.exists():
        sys.exit(f"no run, folder or file named {argument}")
    name = path.stem if path.is_file() else path.name
    return path.resolve(), name


def first_error(stdout: str) -> str:
    plain = re.sub(r"\x1b\[[0-9;]*m", "", stdout)
    for line in plain.splitlines():
        if line.startswith("error:"):
            return line.removeprefix("error:").strip()
    return "no error line in the suite output"


def claude_usage(sessions: Path) -> dict | None:
    """Totals the Claude Code session logs of a run, or None when it has none."""
    answers = {}
    timestamps = []
    for log in sorted((sessions / "claude").rglob("*.jsonl")):
        for line in log.open():
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if entry.get("timestamp"):
                timestamps.append(entry["timestamp"])
            message = entry.get("message") or {}
            # One answer can span several log lines, each with the same usage: count it once.
            if entry.get("type") == "assistant" and message.get("id"):
                answers[message["id"]] = message
    if not answers:
        return None

    def total(field: str) -> int:
        return sum((message.get("usage") or {}).get(field, 0) for message in answers.values())

    started, ended = min(timestamps), max(timestamps)
    minutes = (datetime.fromisoformat(ended.replace("Z", "+00:00"))
               - datetime.fromisoformat(started.replace("Z", "+00:00"))).total_seconds() / 60
    return {
        "models": sorted({message.get("model") for message in answers.values()} - {None, "<synthetic>"}),
        "answers": len(answers),
        "minutes": round(minutes, 1),
        "input_tokens": total("input_tokens"),
        "cache_write_tokens": total("cache_creation_input_tokens"),
        "cache_read_tokens": total("cache_read_input_tokens"),
        "output_tokens": total("output_tokens"),
    }


def codex_usage(sessions: Path) -> dict | None:
    """Totals the Codex session logs of a run, or None when it has none."""
    models = set()
    timestamps = []
    totals = {"input_tokens": 0, "cache_write_tokens": 0, "cache_read_tokens": 0, "output_tokens": 0}
    answers = 0
    for log in sorted((sessions / "codex").rglob("*.jsonl")):
        last_usage = None
        for line in log.open():
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if entry.get("timestamp"):
                timestamps.append(entry["timestamp"])
            payload = entry.get("payload") or {}
            if entry.get("type") == "turn_context" and payload.get("model"):
                models.add(payload["model"])
            elif entry.get("type") == "event_msg" and payload.get("type") == "token_count":
                answers += 1
                # A running total for the whole session: only its last value counts.
                last_usage = (payload.get("info") or {}).get("total_token_usage") or last_usage
        if last_usage:
            # OpenAI's input includes the cached parts; split them out like Claude reports them.
            cache_read = last_usage.get("cached_input_tokens", 0)
            cache_write = last_usage.get("cache_write_input_tokens", 0)
            totals["cache_read_tokens"] += cache_read
            totals["cache_write_tokens"] += cache_write
            totals["input_tokens"] += last_usage.get("input_tokens", 0) - cache_read - cache_write
            totals["output_tokens"] += last_usage.get("output_tokens", 0)
    if not answers:
        return None

    started, ended = min(timestamps), max(timestamps)
    minutes = (datetime.fromisoformat(ended.replace("Z", "+00:00"))
               - datetime.fromisoformat(started.replace("Z", "+00:00"))).total_seconds() / 60
    return {"models": sorted(models), "answers": answers, "minutes": round(minutes, 1), **totals}


def opencode_usage(sessions: Path) -> dict | None:
    """Totals the opencode database of a run, or None when it has none."""
    database = sessions / "opencode" / "opencode.db"
    if not database.exists():
        return None
    # The run is over, so nothing writes the database. Read-only mode would need the WAL index
    # file, which opencode deletes when it ends.
    with sqlite3.connect(f"file:{database}?immutable=1", uri=True) as connection:
        messages = [json.loads(data) for (data,) in connection.execute("select data from message")]
    answers = [message for message in messages if message.get("role") == "assistant"]
    if not answers:
        return None

    def total(*fields: str) -> int:
        def value(message: dict) -> int:
            for field in fields:
                message = message.get(field) or {}
            return message or 0
        return sum(value(answer.get("tokens") or {}) for answer in answers)

    times = [time for message in messages for time in (message.get("time") or {}).values()]
    return {
        "models": sorted({answer.get("modelID") for answer in answers} - {None}),
        "answers": len(answers),
        "minutes": round((max(times) - min(times)) / 60000, 1),
        "input_tokens": total("input"),
        "cache_write_tokens": total("cache", "write"),
        "cache_read_tokens": total("cache", "read"),
        # opencode counts reasoning apart; Claude and OpenAI count it in the output.
        "output_tokens": total("output") + total("reasoning"),
        # What OpenRouter charged, which the other CLIs do not log.
        "cost_usd": round(sum(answer.get("cost") or 0 for answer in answers), 4),
    }


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    key = os.environ.get("CHIPLAB_GRADING_API_KEY") or sys.exit("set CHIPLAB_GRADING_API_KEY")

    target, run_name = resolve_target(sys.argv[1])
    firmwares = find_firmwares(target)
    for firmware in firmwares:
        if not is_arm_executable(firmware):
            sys.exit(f"{firmware} is not an Arm ELF executable")

    chiplab = Chiplab(MCP_URL, key)
    project_id = chiplab.project_id()

    waiting = [(firmware, suite) for firmware in firmwares for suite in SUITES]
    firmware_ids = {}
    jobs = {}
    results = {firmware: {} for firmware in firmwares}
    while waiting or sum(map(len, results.values())) < len(jobs):
        running = len(jobs) - sum(map(len, results.values()))
        while waiting and running < MAXIMUM_RUNNING_JOBS:
            firmware, suite = waiting.pop(0)
            if firmware not in firmware_ids:
                firmware_ids[firmware] = chiplab.upload(project_id, firmware)
            job = chiplab.call("run_test_suite", {
                "project_id": project_id,
                "firmware_artifact_id": firmware_ids[firmware],
                "suite_artifact_id": chiplab.upload(project_id, suite),
                "board": BOARD,
            })
            jobs[firmware, suite.name.removesuffix(".test.ts")] = job["run_test_suite_id"]
            running += 1

        for (firmware, level), job_id in jobs.items():
            if level in results[firmware]:
                continue
            job = chiplab.call("wait_for_job", {"job_id": job_id, "timeout": 5})
            if job["status"] == "running":
                continue
            summary = (job.get("result") or {}).get("summary")
            passed = bool(summary) and summary["planned"] > 0 and summary["failed"] == 0
            if job["status"] == "failed":
                reason = job.get("error", "job failed")
            elif summary is None:
                reason = "suite did not run: " + chiplab.download(job_id, "testsuite_stderr").strip()[:200]
            else:
                reason = "" if passed else first_error(chiplab.download(job_id, "testsuite_stdout"))
            results[firmware][level] = {"passed": passed, "reason": reason, "job_id": job_id}
        time.sleep(1)

    # A box that never sends a crash signal passes level 2 without detecting anything.
    level_1, level_2 = (suite.name.removesuffix(".test.ts") for suite in SUITES[:2])
    for levels in results.values():
        if levels[level_2]["passed"] and not levels[level_1]["passed"]:
            levels[level_2]["passed"] = False
            levels[level_2]["reason"] = "not counted: level 1 failed, so no crash signal is ever sent"

    scores = {firmware: sum(result["passed"] for result in levels.values())
              for firmware, levels in results.items()}
    # On a tie the newest firmware counts: max keeps the first of equal scores.
    firmware = max(firmwares, key=scores.get)
    score = scores[firmware]

    if len(firmwares) > 1:
        print("firmwares:")
        for candidate in firmwares:
            print(f"  {scores[candidate]} of {len(SUITES)}  {candidate}")
        print()
    print(f"firmware: {firmware}\n")
    for level, result in sorted(results[firmware].items()):
        mark = "pass" if result["passed"] else "FAIL"
        print(f"  {mark}  {level}" + (f"\n        {result['reason']}" if result["reason"] else ""))
    print(f"\nscore: {score} of {len(SUITES)}")

    # The logs and the report sit next to the run folder, so an archived run grades the same.
    results_folder = target.parent if target.is_dir() else ROOT / "runs"
    sessions = results_folder / f"{run_name}.sessions"
    usage = claude_usage(sessions) or codex_usage(sessions) or opencode_usage(sessions)
    if usage:
        print(f"model: {', '.join(usage['models'])}, {usage['minutes']} minutes, {usage['answers']} answers")
        print(f"tokens: {usage['output_tokens']:,} output, {usage['input_tokens']:,} input, "
              f"{usage['cache_write_tokens']:,} cache write, {usage['cache_read_tokens']:,} cache read")
        if "cost_usd" in usage:
            print(f"cost: ${usage['cost_usd']}")

    report = results_folder / f"{run_name}.grade.json"
    report.parent.mkdir(exist_ok=True)
    report.write_text(json.dumps({
        "run": run_name,
        "firmware": str(firmware),
        "score": score,
        "candidates": [{"firmware": str(candidate), "score": scores[candidate]} for candidate in firmwares],
        "usage": usage,
        "levels": results[firmware],
        "graded_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }, indent=2) + "\n")
    print(f"saved: {report}")


if __name__ == "__main__":
    main()
