# Chat harness that stays available while it works

A terminal chat that answers questions about a made-up parts catalogue. The
lookups are slow, so they run as background jobs while the chat carries on.

- Results and reasoning: `WRITEUP.md`
- Full tables: `results/final/report.md`; every failed check: `results/final/failures.md`
- Design decisions: `SPEC.md`

## Set up

Python 3.11 or newer.

```
python -m venv .venv
.venv\Scripts\activate          (macOS or Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Put `OPENAI_API_KEY=...` in a file called `.env`. The model is `gpt-6-luna`.

## Replay the full eval

```
python run_eval.py
```

This plays every script five times against the baseline, the harness and four
ablations, then runs the latency test. It writes traces and `report.md` to
`results/<time>/`, and stops if it spends more than `--budget` (default $5).

```
python run_eval.py --rescore results/final        score the saved traces; needs no API key
python run_eval.py --systems harness --scripts burst_of_four --replays 1
python -m evals.show results/final/traces/harness/change_of_mind_0.jsonl
pytest
```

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

`results/final` holds the runs behind the results table. `results/early` holds
older runs, kept to show how the design got here:

- `baseline-dev` and `harness-dev1`: the first runs, before response storage was
  turned off and one made-up material was renamed.
- `first-full-run`: a complete earlier eval. It showed that the harness was
  starting jobs for plain sums, which also skewed its latency table.
