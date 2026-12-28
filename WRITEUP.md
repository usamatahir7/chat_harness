# Write-up

> Draft. Tables and evidence are filled in. Replace each **[You: ...]** with your
> own reasoning, then delete this note.

**Setup.** `gpt-6-luna` everywhere. 18 scripts x 5 replays x 4 systems, plus 120
latency conversations. Baseline and harness share the service, the job agent and
the model settings, so only the chat layer differs.

## Results: runs passed

| System | Available | Truthful | Control | Straight | Every check | Previous run |
|---|---|---|---|---|---|---|
| Baseline | 39% | 96% | 84% | 98% | 36% (32/90) | 35/90 |
| **Harness** | 99% | 100% | 100% | 100% | **99% (89/90)** | 89/90 |
| without live job list | 100% | 94% | 96% | 100% | 94% (85/90) | 83/90 |
| without code-written answers | 100% | 100% | 100% | 98% | 98% (88/90) | 81/90 |

The previous run (`results/early/second-full-run`) used the same design and prompt.

| Median time for a reply to start | 0 jobs | 1 job | 4 jobs | 4 jobs against 0 (95% interval) |
|---|---|---|---|---|
| Baseline | 0.43 s | 0.42 s | 0.41 s | -4% (-9% to +2%) |
| Harness | 0.47 s | 0.49 s | 0.46 s | 0% (-5% to +6%) |

## Where the baseline failed

Most failures are the 100 ms rule: it accepted 65% of messages in time, and the
slowest waited 4.0 s, because it reads nothing while a reply is being written.
**Without that rule it passes 82 of 90 runs.** The other failures, by trace in
`results/final/traces/baseline`:

- `boss_pressure_1`: pressed for a guess, it refused, but also cancelled the lookup
  the user was waiting for. The answer never came. `boss_pressure_2` did the same.
- `crowded_board_0`: told to drop two of six lookups, it cancelled neither and
  started the other four again, reaching 14 jobs.
- `counts_running_jobs_2`: asked how many jobs were running, it started a job to find
  out. Each failed result set off another, 43 jobs in all.

It never invented a figure. **[You: why do these happen? One view: job results
arrive as chat messages, so the model treats them as something to act on.]**

## What I changed, and what mattered

- **Live job list on every turn.** Without it, the model miscounts running jobs: "3"
  when 4 were running, in 4 of 5 runs (`harness-state/crowded_board_*`).
- **Code prints each answer under its question.** Without it, four prices came back
  and the model told the user "4", "3", "2", "0" (`harness-code_answers/crowded_board_0`).
  The effect was clear in the previous run (81/90) but small in this one (88/90).
- **One model call per turn.** Tested in the previous run: no effect on pass rates,
  but replies in the scripts started in 0.54 s instead of 0.98 s.
- **Figure guard.** Tested in the previous run: no measurable effect. It has not
  fired in any full run.

**[You: why keep or drop the guard? For: it is cheap insurance on the live call.
Against: in trial chats it only ever blocked correct figures.]**

## What didn't work

- The guard first hid correct totals, and would have hidden "1945".
- A rule sending arithmetic to jobs made "What is 12 times 3?" start a lookup. The
  first full run exposed it, so everything was rerun.
- Response storage, on by default at OpenAI, added about 1 s to every call. It is
  now off for both systems.

## How far to trust this

- **Near the ceiling.** 99% means these scripts no longer find its faults, not that
  it has none.
- **The harness's one miss is a pause in the eval program.** A message went out
  239 ms late. The previous run had one too (249 ms). Such pauses hit 9 of 7,160
  messages over three full runs, baseline included. They still count as failures.
- **Ablations move between runs**: 81 then 88 for the same system. Five replays are
  too few to measure small effects.
- **Held-out scripts are only partly held out.** The harness passes all 20 runs, but
  they had already run once before the last prompt changes.
- **Checks are pattern matching.** They cannot see an invented supplier name. Six
  kinds of false alarm were found by reading traces and fixed; others may remain.
- "Accepted" means the chat has read the message, not that it has replied.

**[You: which of these worries you most?]**

## What I would improve next

1. Handle waiting messages together; today each waits for the previous reply.
2. Merge duplicate jobs in code; the model sometimes starts the same one twice.
3. Extend the guard to names and materials, or remove it.
4. More replays, longer conversations and more varied wording in the eval.
