#!/bin/sh
# Registers the Chiplab server with every agent CLI, then runs the command. The key stays out of
# the settings: each CLI reads CHIPLAB_API_KEY from the environment when it connects.
set -eu

# Without CHIPLAB_MCP_URL, in the no-chiplab variant, the agent gets no Chiplab server at all.
# Without CHIPLAB_API_KEY, in the variants with denied tools, the URL is a proxy that holds the key.
if [ -n "${CHIPLAB_MCP_URL:-}" ] && [ -z "${CHIPLAB_API_KEY:-}" ]; then
    claude mcp add --scope user --transport http chiplab "$CHIPLAB_MCP_URL" > /dev/null
    codex mcp add chiplab --url "$CHIPLAB_MCP_URL" > /dev/null
    gemini mcp add --scope user --transport http chiplab "$CHIPLAB_MCP_URL" > /dev/null 2>&1
elif [ -n "${CHIPLAB_MCP_URL:-}" ]; then
    claude mcp add --scope user --transport http chiplab "$CHIPLAB_MCP_URL" \
        --header 'Authorization: Bearer ${CHIPLAB_API_KEY}' > /dev/null
    codex mcp add chiplab --url "$CHIPLAB_MCP_URL" --bearer-token-env-var CHIPLAB_API_KEY > /dev/null
    gemini mcp add --scope user --transport http \
        --header 'Authorization: Bearer $CHIPLAB_API_KEY' chiplab "$CHIPLAB_MCP_URL" > /dev/null 2>&1
fi

# A subagent runs at its own effort level, so a run would mix effort levels and their token counts.
# CHIPLAB_DENIED_TOOLS, a comma-separated list such as `run_test_suite,run`, takes Chiplab tools away
# from Claude Code too, to measure what they are worth.
DENIED='"Agent", "Workflow"'
for tool in $(printf '%s' "${CHIPLAB_DENIED_TOOLS:-}" | tr ',' ' '); do
    DENIED="$DENIED, \"mcp__chiplab__$tool\""
done
mkdir -p "$HOME/.claude"
printf '{"permissions": {"deny": [%s]}}\n' "$DENIED" > "$HOME/.claude/settings.json"

# opencode takes its MCP servers and permissions from one config file. In `opencode run`, a
# permission that asks is refused, so everything is allowed: the container is the sandbox.
# OAuth is off, because without a key opencode would try to log in to the proxy.
# Its tool calls time out after 60 seconds, as long as wait_for_job can wait: an answer at the
# limit then arrives a moment too late.
# Its task tool starts subagents, denied for the same reason as Claude Code's.
# Its model list is older than Gemini 4 Neon, so that model is described here, from OpenRouter's
# model page. opencode prices the run from this cost.
jq -n \
    --arg url "${CHIPLAB_MCP_URL:-}" \
    --arg key "${CHIPLAB_API_KEY:-}" \
    --arg denied "${CHIPLAB_DENIED_TOOLS:-}" '
    {
        "$schema": "https://opencode.ai/config.json",
        autoupdate: false,
        provider: {openrouter: {models: {"google/gemini-4-neon": {
            name: "Gemini 4 Neon",
            attachment: true,
            reasoning: true,
            tool_call: true,
            temperature: true,
            modalities: {input: ["text", "image", "video", "audio", "pdf"], output: ["text"]},
            limit: {context: 1048576, output: 943718},
            cost: {input: 3, output: 15, cache_read: 0.15}
        }}}},
        permission: ({"*": "allow", task: "deny"}
            + ($denied | split(",") | map(select(. != "") | {key: ("chiplab_" + .), value: "deny"}) | from_entries))
    }
    + if $url == "" then {} else {
        mcp: {chiplab: ({type: "remote", url: $url, oauth: false, timeout: 600000}
            + if $key == "" then {} else {headers: {Authorization: "Bearer {env:CHIPLAB_API_KEY}"}} end)}
    } end' > "$HOME/.config/opencode/opencode.json"

# Codex does not log in from OPENAI_API_KEY by itself: without this it sends no key at all.
if [ -n "${OPENAI_API_KEY:-}" ]; then
    printenv OPENAI_API_KEY | codex login --with-api-key > /dev/null 2>&1
fi

# Gemini turns MCP servers off in folders it does not trust.
printf '{"/work": "TRUST_FOLDER"}\n' > "$HOME/.gemini/trustedFolders.json"

exec "$@"
