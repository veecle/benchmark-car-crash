#!/usr/bin/env python3
"""Follows a Claude Code or Codex run as one short line per step.

Usage: harness/watch.py <run name>

Reads the newest session log in runs/<run name>.sessions/ and keeps following it.
"""
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 140


def short(text: str) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= WIDTH else text[: WIDTH - 1] + "…"


def local_time(timestamp: str) -> str:
    try:
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone().strftime("%H:%M:%S")
    except (ValueError, AttributeError):
        return "--:--:--"


def token_line(totals: dict) -> str:
    return (f"so far: {totals['output']:,} output, {totals['input']:,} input, "
            f"{totals['cache_write']:,} cache write, {totals['cache_read']:,} cache read")


def describe_tool(name: str, tool_input: dict) -> str:
    if name.startswith("mcp__"):
        server, tool = name.split("__")[1:3]
        details = {key: value for key, value in tool_input.items() if key not in ("project_id", "board")}
        return f"{server} {tool} {short(json.dumps(details))}"
    for key in ("command", "file_path", "pattern", "url", "query", "description"):
        if key in tool_input:
            return f"{name}  {short(tool_input[key])}"
    return f"{name}  {short(json.dumps(tool_input))}"


def tool_result_text(part: dict) -> str:
    content = part.get("content")
    if isinstance(content, list):
        content = " ".join(item.get("text", "") for item in content if isinstance(item, dict))
    return short(content or "")


def show_claude(entry: dict, totals: dict):
    when = local_time(entry.get("timestamp", ""))
    message = entry.get("message") or {}
    content = message.get("content")

    if entry.get("type") == "assistant":
        # One answer can span several log lines, each with the same usage: count it once.
        if message.get("id") not in totals["seen"]:
            totals["seen"].add(message.get("id"))
            usage = message.get("usage") or {}
            totals["output"] += usage.get("output_tokens", 0)
            totals["input"] += usage.get("input_tokens", 0)
            totals["cache_write"] += usage.get("cache_creation_input_tokens", 0)
            totals["cache_read"] += usage.get("cache_read_input_tokens", 0)
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "text" and part.get("text", "").strip():
                print(f"{when}  says   {short(part['text'])}")
            elif part.get("type") == "tool_use":
                print(f"{when}  tool   {describe_tool(part['name'], part.get('input', {}))}")

    elif entry.get("type") == "user":
        if isinstance(content, str):
            print(f"{when}  user   {short(content)}")
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "tool_result" and part.get("is_error"):
                print(f"{when}  error  {tool_result_text(part)}")

    elif entry.get("type") == "api-request":
        print(f"{when}  ...    waiting for the model ({token_line(totals)})")


def describe_codex_program(program: str) -> str:
    # Codex calls its tools from small JavaScript programs; show the MCP tools and shell commands they run.
    mcp_call = re.search(r"tools\.mcp__([a-z0-9_-]+?)__([a-z0-9_]+)\((.*)", program, re.DOTALL)
    if mcp_call:
        server, tool, arguments = mcp_call.groups()
        return f"{server} {tool} {short(arguments)}"
    commands = re.findall(r"cmd\s*:\s*(\"(?:[^\"\\]|\\.)*\"|`[^`]*`)", program)
    if commands:
        return "exec  " + short(" ; ".join(json.loads(command) if command.startswith('"') else command[1:-1]
                                           for command in commands))
    return "exec  " + short(program)


def show_codex(entry: dict, totals: dict):
    when = local_time(entry.get("timestamp", ""))
    payload = entry.get("payload") or {}
    kind = payload.get("type")

    if entry.get("type") == "response_item":
        if kind == "message" and payload.get("role") == "assistant":
            text = " ".join(part.get("text", "") for part in payload.get("content", []))
            if text.strip():
                print(f"{when}  says   {short(text)}")
        elif kind == "custom_tool_call":
            print(f"{when}  tool   {describe_codex_program(payload.get('input', ''))}")
        elif kind == "function_call":
            print(f"{when}  tool   {payload.get('name')}  {short(payload.get('arguments', ''))}")

    elif entry.get("type") == "event_msg" and kind == "token_count":
        # Running totals; OpenAI's input includes the cached parts, so split them out.
        usage = (payload.get("info") or {}).get("total_token_usage") or {}
        totals["cache_read"] = usage.get("cached_input_tokens", 0)
        totals["cache_write"] = usage.get("cache_write_input_tokens", 0)
        totals["input"] = usage.get("input_tokens", 0) - totals["cache_read"] - totals["cache_write"]
        totals["output"] = usage.get("output_tokens", 0)
        print(f"{when}  ...    {token_line(totals)}")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = ROOT / "runs" / f"{sys.argv[1]}.sessions"
    logs = sorted(folder.rglob("*.jsonl"), key=lambda path: path.stat().st_mtime)
    if not logs:
        sys.exit(f"no session log in {folder}")

    log_path = logs[-1]
    show = show_codex if "codex" in log_path.relative_to(folder).parts else show_claude
    totals = {"output": 0, "input": 0, "cache_write": 0, "cache_read": 0, "seen": set()}
    with log_path.open() as log:
        while True:
            line = log.readline()
            if not line:
                time.sleep(1)
                continue
            try:
                show(json.loads(line), totals)
            except json.JSONDecodeError:
                continue
            sys.stdout.flush()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
