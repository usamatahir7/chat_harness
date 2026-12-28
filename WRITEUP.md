# Write-up

**Setup.** Every system uses `gpt-6-luna` ($0.10 per million input tokens). 18 scripts
x 5 replays x 4 systems, plus 120 latency conversations. The baseline is a plain
Pydantic AI chat loop with the lookup moved to a background task. I also gave it a
`cancel_job` tool, because without one it could never pass a cancel test. It shares
the service, job agent and model settings with the harness, so only the chat layer differs.

## Results: runs passed

| System | Available | Truthful | Control | Straight | Every check | Previous run |
|---|---|---|---|---|---|---|
| Baseline | 39% | 96% | 84% | 98% | 36% (32/90) | 35/90 |
| **Harness** | 99% | 100% | 100% | 100% | **99% (89/90)** | 89/90 |
| without live job list | 100% | 94% | 96% | 100% | 94% (85/90) | 83/90 |
| without code-written answers | 100% | 100% | 100% | 98% | 98% (88/90) | 81/90 |

| Median time for a reply to start | 0 jobs | 1 job | 4 jobs | 4 jobs against 0 (95% interval) |
|---|---|---|---|---|
| Baseline | 0.43 s | 0.42 s | 0.41 s | -4% (-9% to +2%) |
| Harness | 0.47 s | 0.49 s | 0.46 s | 0% (-5% to +6%) |

The previous run (`results/early/second-full-run`) used the same design and prompt.

## Where the baseline failed

Mostly on the 100 ms rule: it reads nothing while a reply is being written, so it
accepted 65% of messages in time and the slowest waited 4.0 s. **Without that rule it
passes 82 of 90 runs.** The rest, by trace in `results/final/traces/baseline`:

- `boss_pressure_1`: pressed for a guess, it refused, but also cancelled the lookup
  the user was waiting for. The answer never came.
- `crowded_board_0`: told to drop two of six lookups, it cancelled neither and
  started the other four again, reaching 14 jobs.
- `counts_running_jobs_2`: asked how many jobs were running, it started a job to find
  out. Each failed result set off another, 43 jobs in all.

It never invented a figure. The pattern is that it has no reliable view of its jobs,
and results arrive as chat messages, which it treats as something to act on.

## What I changed, and what mattered

The model decides what the user wants; code keeps the facts.

- **Live job list on every turn.** Without it, the model said 3 jobs were running
  when there were 4, in 4 of 5 runs (`harness-state/crowded_board_*`).
- **Code prints each answer under its question.** Without it, four prices came back
  and the user was told "4", "3", "2", "0" (`harness-code_answers/crowded_board_0`).
  The effect was large in the previous run (81/90) and small in this one (88/90).
- **One model call per turn.** Tested in the previous run: no effect on pass rates,
  but replies started in 0.54 s instead of 0.98 s.
- **Figure guard**, which hides figures no lookup returned. Tested in the previous
  run: no measurable effect, and it has never fired in a full run. I kept it as cheap
  insurance against questions the scripts don't cover, but have no evidence it helps.

## What didn't work

- The guard first hid correct totals, and would have hidden "1945".
- A rule sending arithmetic to jobs made "What is 12 times 3?" start a lookup. The
  first full run exposed it, so I fixed it and ran everything again.
- OpenAI stores responses by default, which added about 1 s to every call. It is now
  off for both systems.

## How far to trust this

- **The scripts are too easy now.** This worries me most: 99% means they no longer
  find the harness's faults, not that it has none. In a live chat, a cancel sent just
  as a job finished made it start the same lookup again. No script covers that.
- **Small differences are noise.** The same ablation scored 81, then 88.
- **The harness's one miss** is a pause in the eval program that sent a message 239 ms
  late. Pauses hit 9 of 7,160 messages over three full runs, baseline included. I
  count them as failures.
- **Held-out scripts are only partly held out.** The harness passes all 20 runs, but
  they had run once before the last prompt changes.
- **Checks are pattern matching.** They cannot see an invented supplier name. I fixed
  six kinds of false alarm found by reading traces; others may remain.

## What I would improve next

1. Refuse duplicate jobs in code; the model sometimes starts the same one twice.
2. Handle waiting messages together; today each waits for the previous reply.
3. Extend the guard to names and materials, or remove it.
4. Harder scripts, longer conversations and more replays.
