#!/usr/bin/env python3
"""Deletes every Chiplab project of the agents' user, so the next run cannot see the last one's work.

Usage: harness/reset-chiplab.py

Uses CHIPLAB_API_KEY, the agents' key; CHIPLAB_MCP_URL defaults to the local Chiplab server.
"""
import os
import sys

sys.dont_write_bytecode = True
from grade import MCP_URL, PROJECT_NAME, Chiplab  # noqa: E402


def main():
    key = os.environ.get("CHIPLAB_API_KEY") or sys.exit("set CHIPLAB_API_KEY")

    chiplab = Chiplab(MCP_URL, key)
    projects = chiplab.call("list_projects", {})["projects"]
    # Projects belong to a user, not to a key: seeing the grading project means the agents share
    # the grading user, and with it the hidden suites.
    if any(project["name"] == PROJECT_NAME for project in projects):
        sys.exit(f"CHIPLAB_API_KEY sees {PROJECT_NAME}: give the agents a Chiplab user of their own")
    for project in projects:
        chiplab.call("delete_project", {"project_id": project["project_id"]})
    print(f"deleted {len(projects)} Chiplab projects of the agents' user")


if __name__ == "__main__":
    main()
