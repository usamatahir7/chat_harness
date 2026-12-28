# Chat harness that stays available while it works

A terminal chat that answers questions about a made-up parts catalogue. The
lookups are slow, so they run as background jobs while the chat carries on.

**The screen recording of a real conversation can be found
[here](https://drive.google.com/file/d/1cQdUcgZ83NBewqou7INTV90NqA6rNQ2U/view?usp=sharing).**

- Results and reasoning: `WRITEUP.md`
- A longer walk-through of the design: `HOW_IT_WORKS.md`
- Full tables: `results/final/report.md`; every failed check: `results/final/failures.md`

## Set up

Python 3.11 or newer.

```
python -m venv .venv
.venv\Scripts\activate          (macOS or Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Put `OPENAI_API_KEY=...` in a file called `.env`. The model is `gpt-6-luna`, at
[$0.10 per million input tokens](https://developers.openai.com/api/docs/models/gpt-6-luna).

## Replay the full eval

```
python run_eval.py
```

This plays every script five times against the baseline, the harness and two
ablations, then runs the latency test. It takes about 20 minutes and $0.60. It
writes traces and `report.md` to `results/<time>/`, and stops if it spends more
than `--budget` (default $5).

```
python run_eval.py --rescore results/final        score the saved traces; needs no API key
python run_eval.py --systems harness --scripts burst_of_four --replays 1
python -m evals.show results/final/traces/harness/change_of_mind_0.jsonl
```

The ablations are named after the feature they remove: `harness-state` has no live
job list, and in `harness-code_answers` the model passes on results, not code.

## Chat with it

```
python main.py
python main.py --profile slow --delay get_quote=10 --fail get_stock=0.5
python main.py --baseline
```

`/jobs` lists jobs, `/cancel 2` or `/cancel all` stops them at once, and plain
words work too ("cancel the clamp one"). Profiles are `fast`, `normal`, `slow`
and `broken`.

## How it fits together

| File | Job |
|---|---|
| `harness/service.py` | The slow service: seeded catalogue, five tools, delay and failure settings |
| `harness/jobs.py` | One question, one agent, several tool calls. Used by both systems |
| `harness/baseline.py` | A plain Pydantic AI chat loop with the lookup moved to a task |
| `harness/chat.py` | The harness |
| `harness/guard.py` | Finds figures that no finished job returned |
| `harness/trace.py` | One JSON line per event |
| `evals/scripts.py` | The 18 scripted conversations |
| `evals/checks.py` | The automatic checks |
| `evals/driver.py` | Plays scripts and latency conversations |
| `evals/report.py` | Turns traces into tables |

## Traces

- `results/final`: the runs behind the results table.
- `results/early/first-full-run`: a complete earlier eval, which the write-up also
  mentions. It showed that the harness was starting jobs for plain sums, which also
  skewed its latency table.
- `results/early/second-full-run`: the same design as the final run, with two more
  ablations: `harness-guard` (no figure guard) and `harness-one_call` (the model is
  called again after each action). Their switches have since been removed.
