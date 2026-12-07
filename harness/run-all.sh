#!/bin/sh
# Runs and grades every model of one CSV, one run at a time, so the runs do not compete for the
# simulator. The CSV's name picks the CLI: claude.csv, gpt.csv, gemini.csv or opencode.csv, or a name
# that starts with one of them, such as claude-all.csv or opencode-deepseek.csv.
#
# A variant takes Chiplab tools away from the agent and is added to the run names:
#   no-test          without run_test_suite
#   no-test-no-run   without run_test_suite and run
#   no-chiplab       without Chiplab at all: no server and no key
#
# ATTEMPT, such as ATTEMPT=2, repeats the models under new run names, such as
# claude-haiku-5-5-low-no-test-attempt-2, so the runs before stay as they are.
#
# Usage: harness/run-all.sh models/<provider>.csv [variant]
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
TASK='Read README.md and do the task. Work on your own until it is done: nobody will answer questions.'

if [ $# -lt 1 ] || [ $# -gt 2 ]; then
    printf 'usage: %s models/<provider>.csv [variant]\n' "$0" >&2
    exit 2
fi
CSV=$1
VARIANT=${2:-}
PROVIDER=$(basename "$CSV" .csv)
PROVIDER=${PROVIDER%%-*}

case $PROVIDER in
    claude | gpt | gemini | opencode) ;;
    *)
        printf 'unknown provider %s: name the CSV claude.csv, gpt.csv, gemini.csv or opencode.csv\n' "$PROVIDER" >&2
        exit 2
        ;;
esac

case $VARIANT in
    '') CHIPLAB_DENIED_TOOLS= NO_CHIPLAB= ;;
    no-test) CHIPLAB_DENIED_TOOLS=run_test_suite NO_CHIPLAB= ;;
    no-test-no-run) CHIPLAB_DENIED_TOOLS=run_test_suite,run NO_CHIPLAB= ;;
    no-chiplab) CHIPLAB_DENIED_TOOLS= NO_CHIPLAB=1 ;;
    *)
        printf 'unknown variant %s: use no-test, no-test-no-run or no-chiplab\n' "$VARIANT" >&2
        exit 2
        ;;
esac
export CHIPLAB_DENIED_TOOLS NO_CHIPLAB

tail -n +2 "$CSV" | while IFS=, read -r model effort; do
    # The last part of an OpenRouter name, such as openrouter/deepseek/deepseek-v4-pro: a run name is a folder.
    run_name=${model##*/}-$effort${VARIANT:+-$VARIANT}${ATTEMPT:+-attempt-$ATTEMPT}

    # A new run must start from an empty workspace: an existing one holds an older attempt.
    if [ -e "$ROOT/runs/$run_name" ]; then
        printf '\n=== %s: skipped, runs/%s exists\n' "$run_name" "$run_name"
        continue
    fi
    printf '\n=== %s: started %s\n' "$run_name" "$(date +%H:%M)"
    "$ROOT/harness/reset-chiplab.py"

    # Standard input from /dev/null: otherwise the agent reads the rest of the CSV.
    status=0
    case $PROVIDER in
        claude)
            "$ROOT/harness/run.sh" "$run_name" claude --model "$model" --effort "$effort" \
                --dangerously-skip-permissions -p "$TASK" < /dev/null || status=$?
            ;;
        gpt)
            "$ROOT/harness/run.sh" "$run_name" codex exec -m "$model" \
                -c model_reasoning_effort="$effort" \
                --dangerously-bypass-approvals-and-sandbox "$TASK" < /dev/null || status=$?
            ;;
        gemini)
            # Gemini CLI has no effort flag, so the effort column only names the run.
            "$ROOT/harness/run.sh" "$run_name" gemini -m "$model" --yolo -p "$TASK" < /dev/null || status=$?
            ;;
        opencode)
            # Models through OpenRouter, such as openrouter/deepseek/deepseek-v4-pro, so one key pays for
            # every provider. The variant is OpenRouter's reasoning effort: low, medium or high.
            "$ROOT/harness/run.sh" "$run_name" opencode run -m "$model" --variant "$effort" \
                "$TASK" < /dev/null || status=$?
            ;;
    esac

    # Ctrl-C ends the run with 130. Stop the loop too, instead of grading the stopped run and
    # starting the next one.
    if [ "$status" -eq 130 ]; then
        printf '\n=== %s: stopped with Ctrl-C, ending the loop\n' "$run_name"
        exit 130
    fi

    printf '\n=== %s: finished %s, grading\n' "$run_name" "$(date +%H:%M)"
    "$ROOT/harness/grade.py" "$run_name" || printf '=== %s: grading failed\n' "$run_name"
done
