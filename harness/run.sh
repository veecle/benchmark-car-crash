#!/bin/sh
# Starts one benchmark run in a container that sees only its own workspace, the internet and
# the Chiplab server on this machine.
#
# Usage: harness/run.sh <run name> [command in the container, default bash]
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
IMAGE=crash-bench-agent
CHIPLAB_MCP_URL=${CHIPLAB_MCP_URL:-http://chiplab.localhost:51739/mcp}

if [ $# -lt 1 ]; then
    printf 'usage: %s <run name> [command]\n' "$0" >&2
    exit 2
fi

: "${CHIPLAB_API_KEY:?set CHIPLAB_API_KEY to the Chiplab key for this run}"

RUN_NAME=$1
shift
WORKSPACE=$ROOT/runs/$RUN_NAME
# Next to the workspace, not in it: the sessions outlive the container, and the agent's /work
# stays the task alone.
SESSIONS=$ROOT/runs/$RUN_NAME.sessions

if [ ! -d "$WORKSPACE" ]; then
    mkdir -p "$WORKSPACE"
    cp "$ROOT/README.md" "$WORKSPACE/README.md"
fi
mkdir -p "$SESSIONS/claude" "$SESSIONS/codex" "$SESSIONS/gemini" "$SESSIONS/opencode"

docker build --quiet --tag "$IMAGE" --file "$ROOT/harness/Containerfile" "$ROOT/harness" > /dev/null

# Host networking, because Chiplab signs its upload URLs for localhost: the container must reach
# the same localhost as this machine. On macOS this needs OrbStack, or Linux.
TERMINAL=
if [ -t 0 ]; then TERMINAL=--tty; fi

# NO_CHIPLAB, set by the no-chiplab variant, keeps the Chiplab key and server address out of the container.
# With denied tools the agent gets no key either, only a proxy that holds it and refuses those tools:
# with the key, an agent can call the denied tools around Claude Code, with curl or chiplab-cli.
PROXY=
WATCHDOG=
# The watchdog must stop with the run: a background subshell ignores Ctrl-C, and a leftover one
# stops the container of a later run with the same name.
stop_helpers() {
    if [ -n "$PROXY" ]; then kill "$PROXY" 2> /dev/null || true; fi
    if [ -n "$WATCHDOG" ]; then
        pkill -P "$WATCHDOG" 2> /dev/null || true
        kill "$WATCHDOG" 2> /dev/null || true
    fi
}
trap stop_helpers EXIT
trap 'exit 130' INT TERM

if [ -n "${NO_CHIPLAB:-}" ]; then
    CHIPLAB_ENV=
elif [ -n "${CHIPLAB_DENIED_TOOLS:-}" ]; then
    PORT_FILE=$(mktemp)
    CHIPLAB_MCP_URL=$CHIPLAB_MCP_URL "$ROOT/harness/chiplab-proxy.py" "$PORT_FILE" "$SESSIONS/chiplab-proxy.log" &
    PROXY=$!
    while [ ! -s "$PORT_FILE" ]; do
        kill -0 "$PROXY" 2> /dev/null || { printf 'the Chiplab proxy did not start\n' >&2; exit 1; }
        sleep 0.1
    done
    CHIPLAB_ENV="--env CHIPLAB_MCP_URL=http://127.0.0.1:$(cat "$PORT_FILE")$(printf '%s' "$CHIPLAB_MCP_URL" | sed 's|^[a-z]*://[^/]*||')"
    rm "$PORT_FILE"
else
    CHIPLAB_ENV="--env CHIPLAB_API_KEY --env CHIPLAB_MCP_URL=$CHIPLAB_MCP_URL"
fi

# A run with a command gets a time limit, the same for every model, so a model that goes in circles
# cannot spend without end. The container is stopped and the run is graded as it is.
TIME_LIMIT_MINUTES=${RUN_TIME_LIMIT_MINUTES:-90}
if [ $# -gt 0 ]; then
    (
        sleep $((TIME_LIMIT_MINUTES * 60))
        printf '\n=== %s: time limit of %s minutes reached, stopping\n' "$RUN_NAME" "$TIME_LIMIT_MINUTES" >&2
        touch "$ROOT/runs/$RUN_NAME.time-limit"
        docker stop "crash-bench-$RUN_NAME" > /dev/null
    ) &
    WATCHDOG=$!
fi

STATUS=0
# Without an init process the agent is PID 1, which ignores Ctrl-C, and the container keeps running.
docker run --rm --interactive --init $TERMINAL \
    --name "crash-bench-$RUN_NAME" \
    --network host \
    --add-host chiplab.localhost:127.0.0.1 \
    --volume "$WORKSPACE:/work" \
    --volume "$SESSIONS/claude:/home/agent/.claude/projects" \
    --volume "$SESSIONS/codex:/home/agent/.codex/sessions" \
    --volume "$SESSIONS/gemini:/home/agent/.gemini/tmp" \
    --volume "$SESSIONS/opencode:/home/agent/.local/share/opencode" \
    $CHIPLAB_ENV \
    --env CHIPLAB_DENIED_TOOLS \
    --env ANTHROPIC_API_KEY \
    --env CLAUDE_CODE_OAUTH_TOKEN \
    --env OPENAI_API_KEY \
    --env GEMINI_API_KEY \
    --env OPENROUTER_API_KEY \
    "$IMAGE" "$@" || STATUS=$?

exit "$STATUS"
