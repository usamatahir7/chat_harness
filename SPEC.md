# Spec

A terminal chat that stays usable while slow catalogue lookups run in the
background, plus an eval that measures how well it does. The assignment is in
`instructions.md`.

## Fixed decisions

| Decision | Choice |
|---|---|
| Model | `gpt-6-luna` ($0.10 / $0.50 per million tokens) for every system and ablation |
| Reasoning effort | `none` for chat, `low` for jobs, same in every system |
| Baseline | Pydantic AI chat agent whose slow lookup is moved into an `asyncio` task |
| Harness | Same model, service and job agent as the baseline; only the chat layer differs |
| Eval | 16 scripts (4 held out from tuning) x 5 replays, checks written in code |
| Latency | Measured separately with 0, 1 and 4 jobs running |
| Budget | Every eval run stops at a spend limit (`--budget`) |

## Shared by both systems

- `harness/service.py`: seeded parts catalogue and five slow tools.
- `harness/jobs.py`: the agent that answers one question by chaining tools.
- `harness/trace.py`: one JSON line per event.

## Changes from the baseline

Each one is a switch, so it can be removed on its own.

| Switch | What it does |
|---|---|
| `state` | The model sees the live job list on every turn |
| `guard` | A sentence with a figure that no finished job produced is not shown |
| `code_answers` | Code, not the model, prints each answer under its question |
| `one_call` | A turn is one model call; code confirms what was started or cancelled |

Input is always read separately from model calls.

## Dropped from the first plan

Giving chat calls priority over job calls. The API key allows 30,000 requests a
minute, so the two never compete.
