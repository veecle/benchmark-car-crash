# Crash recorder benchmark: every run

The scores behind the article [How well can your AI write firmware?](TODO-link)
167 runs of 14 models from 4 providers, each at three effort levels and in up to three setups.
The task the agents got is in the [README](../README.md) of this repository.

## With every tool

![Scenarios passed by each model and effort, with every tool](images/scores.png)

*First run of each model with every tool: scenarios passed, by model and effort. 28 of 42 runs passed all 8 scenarios.*

## The same model, twice, in each setup

![Score of each run, by model, effort and setup](images/reliability.png)

*Each box is one run and the number is how many of the 8 scenarios it passed; green is a full score. Every model and effort here ran twice in each setup.*

## Cost and time

![Cost against time for each model and effort, with every tool and blind](images/cost.png)

*One dot per model and effort, at its average cost and time per run. Solid passed all 8 scenarios on every run it had (one or two); the labelled ones passed two out of two. Lower left is cheaper and faster.*

## All runs

One row per run.
The columns 1 to 8 show which of the hidden test scenarios the run passed:

1. **Crash signal.** A crash sends the crash signal.
2. **No false crash.** A pothole, hard braking and a 3 g bump are not crashes.
3. **Photo saved.** A crash saves at least one photo on the SD card.
4. **Pre-crash video.** The saved video starts at least 2 s before the crash.
5. **Fast signal.** The camera does not delay the crash signal: it leaves within 30 ms.
6. **Power cut.** The video survives a power cut after the crash.
7. **Complete video.** The saved video is in order and complete.
8. **Photo rate.** The box takes a photo at least every 200 ms.

### Every tool

| Model | Effort | Run | Score | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Minutes | Cost |
|---|---|--:|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|--:|--:|
| Fable 5.2 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 18 | $5.88 |
| Fable 5.2 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 19 | $6.47 |
| Fable 5.2 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 54 | $19.90 |
| Opus 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $1.34 |
| Opus 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14 | $2.37 |
| Opus 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 20 | $5.22 |
| Sonnet 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 18 | $1.71 |
| Sonnet 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11 | $0.75 |
| Sonnet 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 23 | $3.43 |
| Sonnet 5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 26 | $7.46 |
| Sonnet 5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 48 | $8.78 |
| Sonnet 5 | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 39 | $12.84 |
| Sonnet 5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 33 | $7.93 |
| Sonnet 5 | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 50 | $16.88 |
| Haiku 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9 | $0.09 |
| Haiku 5.5 | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $0.07 |
| Haiku 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $0.12 |
| Haiku 5.5 | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 16 | $0.17 |
| Haiku 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 15 | $0.16 |
| Haiku 5.5 | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 16 | $0.23 |
| Haiku 4.5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 10 | $1.36 |
| Haiku 4.5 | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.69 |
| Haiku 4.5 | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 7 | $0.55 |
| GPT-6.2 Sol | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5 | $0.56 |
| GPT-6.2 Sol | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4 | $0.39 |
| GPT-6.2 Sol | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.63 |
| GPT-6.2 Sol | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.67 |
| GPT-6.2 Sol | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10 | $1.21 |
| GPT-6.2 Sol | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9 | $0.93 |
| GPT-6.1 Terra | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.17 |
| GPT-6.1 Terra | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10 | $0.18 |
| GPT-6.1 Terra | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $0.25 |
| GPT-6.1 Terra | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 13 | $0.43 |
| GPT-6.1 Terra | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 18 | $0.52 |
| GPT-6 Luna | low | 1 | no firmware |  |  |  |  |  |  |  |  | – | – |
| GPT-6 Luna | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.08 |
| GPT-6 Luna | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 12 | $0.04 |
| GPT-6 Luna | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 13 | $0.14 |
| GPT-5.5 | low | 1 | 4/8 | ✗ | ✗ | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ | 12 | $4.81 |
| GPT-5.5 | low | 2 | 5/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | 9 | $2.62 |
| GPT-5.5 | medium | 1 | 7/8 | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $4.54 |
| GPT-5.5 | medium | 2 | 7/8 | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14 | $4.98 |
| GPT-5.5 | high | 1 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 13 | $3.65 |
| GPT-5.5 | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $1.63 |
| DeepSeek V4 Pro | low | 1 | 4/8 | ✓ | ✗ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | 24 | $3.98 |
| DeepSeek V4 Pro | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 40 | $3.53 |
| DeepSeek V4 Pro | high | 1 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 56 | $6.94 |
| DeepSeek V4.1 Flash | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 24 | $0.21 |
| DeepSeek V4.1 Flash | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 26 | $0.37 |
| DeepSeek V4.1 Flash | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 27 | $0.35 |
| DeepSeek V4.1 Flash | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 22 | $0.23 |
| DeepSeek V4.1 Flash | high | 1 | 7/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | 27 | $0.15 |
| DeepSeek V4.1 Flash | high | 2 | 7/8 | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 37 | $0.34 |
| Gemini 4 Neon | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | $0.75 |
| Gemini 4 Neon | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11 | $1.52 |
| Gemini 4 Neon | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 19 | $2.83 |
| Gemini 3.8 Flash | low | 1 | 7/8 | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | 31 | $2.77 |
| Gemini 3.8 Flash | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 27 | $4.79 |
| Gemini 3.8 Flash | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 27 | $4.95 |

### No test tool

| Model | Effort | Run | Score | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Minutes | Cost |
|---|---|--:|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|--:|--:|
| Opus 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $0.98 |
| Opus 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $2.47 |
| Opus 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 15 | $3.07 |
| Sonnet 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.55 |
| Sonnet 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.58 |
| Sonnet 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11 | $1.27 |
| Sonnet 5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 22 | $4.51 |
| Sonnet 5 | medium | 1 | 7/8 | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | 25 | $4.96 |
| Sonnet 5 | medium | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 30 | $7.15 |
| Sonnet 5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 33 | $9.58 |
| Sonnet 5 | high | 2 | 7/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | 52 | $13.25 |
| Haiku 5.5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 6 | $0.05 |
| Haiku 5.5 | low | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 16 | $0.12 |
| Haiku 5.5 | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.07 |
| Haiku 5.5 | medium | 2 | 7/8 | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10 | $0.08 |
| Haiku 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 13 | $0.14 |
| Haiku 5.5 | high | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 28 | $0.39 |
| Haiku 4.5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 4 | $0.35 |
| Haiku 4.5 | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 7 | $0.53 |
| Haiku 4.5 | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 4 | $0.30 |
| GPT-6.2 Sol | low | 1 | 7/8 | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | 4 | $0.42 |
| GPT-6.2 Sol | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $0.83 |
| GPT-6.2 Sol | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9 | $0.65 |
| GPT-6.2 Sol | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 11 | $1.27 |
| GPT-6.2 Sol | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14 | $1.10 |
| GPT-6.2 Sol | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14 | $1.33 |
| GPT-6.1 Terra | low | 1 | 6/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | 6 | $0.11 |
| GPT-6.1 Terra | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5 | $0.10 |
| GPT-6.1 Terra | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $0.27 |
| GPT-6.1 Terra | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 17 | $0.48 |
| GPT-6.1 Terra | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 17 | $0.39 |
| GPT-6 Luna | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.03 |
| GPT-6 Luna | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 10 | $0.07 |
| GPT-6 Luna | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 17 | $0.08 |
| GPT-6 Luna | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 13 | $0.09 |
| GPT-5.5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 5 | $0.92 |
| GPT-5.5 | low | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 6 | $0.96 |
| GPT-5.5 | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 6 | $1.30 |
| GPT-5.5 | medium | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 8 | $2.04 |
| GPT-5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 10 | $1.97 |
| GPT-5.5 | high | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 9 | $2.27 |
| DeepSeek V4.1 Flash | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 17 | $0.15 |
| DeepSeek V4.1 Flash | low | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 18 | $0.17 |
| DeepSeek V4.1 Flash | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 71 | $0.51 |
| DeepSeek V4.1 Flash | medium | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 24 | $0.22 |
| DeepSeek V4.1 Flash | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 63 | $0.86 |
| DeepSeek V4.1 Flash | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 150 | $0.58 |

### Blind

| Model | Effort | Run | Score | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Minutes | Cost |
|---|---|--:|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|--:|--:|
| Opus 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 5 | $1.01 |
| Opus 5.5 | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $1.24 |
| Opus 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $2.75 |
| Opus 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 18 | $3.84 |
| Sonnet 5.5 | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.59 |
| Sonnet 5.5 | low | 2 | 4/8 | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | 6 | $0.47 |
| Sonnet 5.5 | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | $0.63 |
| Sonnet 5.5 | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.61 |
| Sonnet 5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $1.37 |
| Sonnet 5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 16 | $3.26 |
| Sonnet 5 | medium | 1 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 26 | $6.46 |
| Sonnet 5 | medium | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 23 | $5.52 |
| Sonnet 5 | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 27 | $6.12 |
| Sonnet 5 | high | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 40 | $10.52 |
| Haiku 5.5 | low | 1 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 7 | $0.06 |
| Haiku 5.5 | low | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 7 | $0.09 |
| Haiku 5.5 | medium | 1 | 7/8 | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | 8 | $0.07 |
| Haiku 5.5 | medium | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 9 | $0.11 |
| Haiku 5.5 | high | 1 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 13 | $0.14 |
| Haiku 5.5 | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 12 | $0.11 |
| Haiku 4.5 | low | 1 | no firmware |  |  |  |  |  |  |  |  | – | – |
| Haiku 4.5 | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.59 |
| Haiku 4.5 | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.64 |
| GPT-6.2 Sol | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4 | $0.23 |
| GPT-6.2 Sol | low | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 4 | $0.24 |
| GPT-6.2 Sol | medium | 1 | 3/8 | ✓ | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | 10 | $0.51 |
| GPT-6.2 Sol | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9 | $0.49 |
| GPT-6.2 Sol | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 12 | $0.67 |
| GPT-6.2 Sol | high | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 14 | $0.71 |
| GPT-6.1 Terra | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 4 | $0.09 |
| GPT-6.1 Terra | low | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 4 | $0.09 |
| GPT-6.1 Terra | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 8 | $0.19 |
| GPT-6.1 Terra | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 7 | $0.22 |
| GPT-6.1 Terra | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 8 | $0.26 |
| GPT-6.1 Terra | high | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 10 | $0.37 |
| GPT-6 Luna | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 5 | $0.02 |
| GPT-6 Luna | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 15 | $0.09 |
| GPT-6 Luna | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 23 | $0.14 |
| GPT-6 Luna | high | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 17 | $0.18 |
| GPT-5.5 | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 4 | $1.11 |
| GPT-5.5 | low | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 5 | $1.20 |
| GPT-5.5 | medium | 1 | 2/8 | ✗ | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | 5 | $0.98 |
| GPT-5.5 | medium | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 6 | $1.75 |
| GPT-5.5 | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 9 | $2.02 |
| GPT-5.5 | high | 2 | 6/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | 9 | $1.94 |
| DeepSeek V4 Pro | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 21 | $1.41 |
| DeepSeek V4.1 Flash | low | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 20 | $0.18 |
| DeepSeek V4.1 Flash | low | 2 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 19 | $0.20 |
| DeepSeek V4.1 Flash | medium | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 17 | $0.22 |
| DeepSeek V4.1 Flash | medium | 2 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 17 | $0.24 |
| DeepSeek V4.1 Flash | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 29 | $0.60 |
| DeepSeek V4.1 Flash | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 26 | $0.36 |
| Gemini 4 Neon | low | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | $0.63 |
| Gemini 4 Neon | low | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | $0.70 |
| Gemini 4 Neon | medium | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 14 | $1.65 |
| Gemini 4 Neon | medium | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 13 | $1.63 |
| Gemini 4 Neon | high | 1 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 24 | $2.94 |
| Gemini 4 Neon | high | 2 | 8/8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 23 | $4.17 |
| Gemini 3.8 Flash | low | 1 | 2/8 | ✓ | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | 19 | $5.40 |
| Gemini 3.8 Flash | medium | 1 | 3/8 | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | 22 | $1.32 |
| Gemini 3.8 Flash | high | 1 | 0/8 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 22 | $1.69 |

## Method

**Setups.** With every tool, the agent could read the documentation, run its firmware on the simulated board, and run test suites against it.
With no test tool, it could read the documentation and run the firmware.
Blind, it could only read the documentation: it could build its firmware but never ran it.

**Runs.** Every model ran at three effort levels, once per setup it took part in.
Not every model ran in every setup; the tables show what was run.
A second run was made for the models and efforts whose score changed between setups, and for the ones the article's conclusions depend on.
All runs were made between late November and early December 2026.

**Agents.** Claude models ran in Claude Code, GPT models in Codex, and DeepSeek and Gemini models in opencode through OpenRouter.
Part of any difference between providers may come from the agent tool and not from the model.

**Scores.** When an agent finished, its firmware ran against the eight hidden test scenarios; the score is the number of scenarios passed.
A run that left no firmware to test is shown as "no firmware".
When a run left several firmware builds, each was tested and the best score counts.

**Minutes** are the length of the agent's session.

**Cost** is approximate.
For Claude and GPT models it is the tokens the session used, times approximate list prices.
For DeepSeek and Gemini models it is the cost opencode recorded for the session.
