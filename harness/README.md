# Harness

Runs each model in its own container.
The container sees only its workspace `runs/<run name>/`, the internet, and the Chiplab server on this machine; the hidden suites in `test/` and the rest of the machine stay out of reach.

The runs used a Chiplab server on the same machine, with a board that the public Chiplab does not have: `stm32f4_discovery_crash_recorder`, an STM32F4 Discovery with the CAN bus, accelerometer, camera, SD card and power cut of the task.
So the benchmark does not run on the public Chiplab.
The harness, the suites and the grading are here to show how the runs were made and graded.

## Starting a run

```sh
export CHIPLAB_API_KEY=<key for benchmark runs>
export CHIPLAB_GRADING_API_KEY=<key of another user, for grade.py>
TASK='Read README.md and do the task. Work on your own until it is done: nobody will answer questions.'

ANTHROPIC_API_KEY=<key> harness/run.sh claude-sonnet-5-5-low \
  claude --model claude-sonnet-5-5 --effort low \
  --dangerously-skip-permissions -p "$TASK"

OPENAI_API_KEY=<key> harness/run.sh codex-high-1 \
  codex exec -m <model> -c model_reasoning_effort=high \
  --dangerously-bypass-approvals-and-sandbox "$TASK"

GEMINI_API_KEY=<key> harness/run.sh gemini-1 \
  gemini -m <model> --yolo -p "$TASK"

OPENROUTER_API_KEY=<key> harness/run.sh deepseek-v4-pro-high-1 \
  opencode run -m openrouter/deepseek/deepseek-v4-pro --variant high "$TASK" < /dev/null
```

The first argument is the run name: `run.sh` makes `runs/<run name>/` with a copy of the task `README.md`, builds the image if needed, and runs the command in the container.
Running it again with the same name reuses the workspace, and a new name starts from scratch, so name runs after the model, the effort and the attempt.
Without a command it opens a shell.
A run with a command has a time limit, 90 minutes unless `RUN_TIME_LIMIT_MINUTES` says otherwise: then `run.sh` stops the container and leaves a `runs/<run name>.time-limit` file, and the run is graded as it is.

Every run gets the same prompt, `$TASK` above.
It says that nobody will answer, because in a script run a question ends the run: without that sentence, some models stop to ask how to proceed.

The container is named `crash-bench-<run name>`, so `docker exec -it crash-bench-<run name> bash` opens a second shell next to a running agent.
The agents' session logs are kept in `runs/<run name>.sessions/`, with a folder each for `claude`, `codex`, `gemini` and `opencode`; they hold every tool call and the token use, and stay after the container is gone.
`harness/watch.py <run name>` follows a Claude Code or Codex run from those logs as one short line per step, with the tokens so far.

The model and effort flags:

| CLI | Model | Effort |
|---|---|---|
| Claude Code | `--model`: a full model name such as `claude-haiku-4-5-20251001`, or an alias: `haiku`, `sonnet`, `opus` or `fable` | `--effort`: `low`, `medium`, `high`, `xhigh` or `max` |
| Codex | `-m <model>` | `-c model_reasoning_effort=<level>` |
| Gemini CLI | `-m <model>` | no flag; set in Gemini's settings |
| opencode | `-m openrouter/<vendor>/<model>` | `--variant`: `low`, `medium` or `high` |

Use full model names for benchmark runs.
An alias depends on the Claude Code version in the image, so it can point to an older model than the newest one: in Claude Code 2.1.311, `fable` is `claude-fable-5-1`, although `claude-fable-5-2` exists.
To list the full names, `curl -s https://api.anthropic.com/v1/models -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2023-06-01" | jq -r '.data[].id'`.

When the container starts, [`entrypoint.sh`](entrypoint.sh) registers the Chiplab server as `chiplab` in Claude Code, Codex, Gemini CLI and opencode.
Each CLI reads the key from `CHIPLAB_API_KEY` when it connects, so the key is in no file; the agent can still read it from its environment.
`CHIPLAB_MCP_URL` changes the server, by default `http://chiplab.localhost:51739/mcp`, the local server of the runs.

The agents skip their own permission prompts and sandboxes because the container is the sandbox.
Claude Code runs without subagents: `entrypoint.sh` denies its `Agent` and `Workflow` tools in its settings, whatever the command.
A subagent runs at its own effort level, so a run would mix effort levels and their token counts.
To check, `claude -p hi --output-format stream-json --verbose | head -1 | jq .tools` lists the tools of a session without logging in.
Claude Code also logs in with `CLAUDE_CODE_OAUTH_TOKEN`, from `claude setup-token`, instead of `ANTHROPIC_API_KEY`.

### opencode and OpenRouter

[opencode](https://opencode.ai) runs the models of other vendors, such as Gemini and DeepSeek, through [OpenRouter](https://openrouter.ai), so one OpenRouter key pays for all of them.
A score with opencode measures the model in opencode, as a score with Codex measures the model in Codex.
`opencode run` reads its standard input to the end before it starts, so give it `< /dev/null`.
`entrypoint.sh` writes its config: every permission allowed, because `opencode run` refuses a permission that asks, and its `task` tool denied, because it starts subagents.
The image turns off opencode's language-server downloads, which the other CLIs do not have.
opencode keeps its sessions in an SQLite database, `opencode.db`, and `grade.py` also reports the cost that OpenRouter charged.

## Running a list of models

```sh
harness/run-all.sh models/claude-all.csv
```

[`run-all.sh`](run-all.sh) runs every `model,effort` row of a CSV one after the other and grades each run when it ends; the start of the CSV's name, `claude`, `gpt`, `gemini` or `opencode`, picks the CLI, so `claude-all.csv` runs Claude Code.
It skips a row whose run folder exists, so it continues where a stopped loop left off.
To run the same models again, set `ATTEMPT`: `ATTEMPT=2 harness/run-all.sh models/claude-all.csv no-test` adds `-attempt-2` to the run names, so the first runs stay as they are.
Run one loop per provider, each with the Chiplab key of its own user: Chiplab shows a project to every key of the user who made it.
Before each run, [`reset-chiplab.py`](reset-chiplab.py) deletes the projects of that user, so a model cannot see the work of the one before it.
It refuses to run if the key sees the grading project.

```sh
harness/run-all.sh models/gpt-all.csv no-test
```

A second argument, the variant, takes Chiplab tools away from the agent, to measure what they are worth: `no-test` denies `run_test_suite`, `no-test-no-run` denies `run_test_suite` and `run`, and `no-chiplab` takes Chiplab away completely.
The variant is added to the run names, such as `claude-opus-5-5-low-no-test`, so the runs stay apart from the ones with every tool.
For the two `no-test` variants, `run-all.sh` passes the tools in `CHIPLAB_DENIED_TOOLS`.
The agent gets no key in these variants, because with the key it can call the denied tools around its CLI, with curl or chiplab-cli.
One agent did so before the proxy below existed.
Instead, `run.sh` starts [`chiplab-proxy.py`](chiplab-proxy.py) on this machine, which holds the key, forwards the MCP endpoint and nothing else, leaves the denied tools out of the tool list and refuses calls to them, so the variants work with every CLI.
It logs what it refuses in `runs/<run name>.sessions/chiplab-proxy.log`.
`entrypoint.sh` also adds the denied tools to the deny lists of Claude Code and opencode.
For `no-chiplab`, `run.sh` passes neither the key nor the server address, and `entrypoint.sh` registers no Chiplab server.
The public Chiplab documentation stays on the internet, as it is for any developer.

## Grading a run

```sh
CHIPLAB_GRADING_API_KEY=<key> harness/grade.py claude-1
```

The grading key belongs to a Chiplab user that no agent gets.
The grading project holds the hidden suites and their jobs, so an agent with the same key could read them.
`run.sh` passes only `CHIPLAB_API_KEY` into the container, never the grading key.

[`grade.py`](grade.py) takes a run name, any folder, or an ELF file.
In a folder it grades every Arm ELF outside cargo's intermediate folders, and the best one gives the score, the newest on a tie; it builds nothing, so it grades what the agent left.
The task does not say where the firmware goes, and agents often leave test builds next to it, sometimes newer than the real one.
The report lists the score of each file under `candidates`.
It runs the level suites from `test/` in Chiplab, the levels of one firmware in parallel, prints each level with the first error of a failed one, and saves the result as `runs/<run name>.grade.json`.
Level 2 counts only when level 1 passes, because a box that never sends a crash signal passes it without detecting anything.
For Claude Code, Codex and opencode runs it also reads `runs/<run name>.sessions/` and reports the model that answered, the duration and the tokens.
For a run folder elsewhere, such as `runs/archive/<run name>`, it reads the logs and saves the result next to that folder.
The tokens come in the same four kinds for every CLI: new input, cache write, cache read and output.
OpenAI's input number includes the cached parts, so the script splits them out.
Claude's log can repeat an answer over several lines, so the script counts each answer once.
opencode counts reasoning apart from the output, so the script adds it to the output, as Claude and OpenAI do.

## The image

[`Containerfile`](Containerfile) has the same tools for every model: Rust 1.96 with `thumbv7em-none-eabihf`, the Arm GNU toolchain, Deno 2.8.3 to type-check suites, Python, and the four agent CLIs at fixed versions: Claude Code, Codex, Gemini CLI and opencode.

## Why host networking

A Chiplab server that runs on this machine returns upload and download URLs for its file storage on `localhost:3900`, signed for that host.
The container must reach the same `localhost` as this machine, so it shares its network.
This works with OrbStack on macOS and with Docker on Linux.
It also means the container can reach every other service that listens on this machine's localhost.
