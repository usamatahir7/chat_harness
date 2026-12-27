# Write-up

> Draft. Tables and evidence are filled in. Replace each **[You: ...]** with your
> own reasoning, then delete this note.

**Setup.** `gpt-6-luna` everywhere. 18 scripts x 5 replays x 6 systems, plus 120
latency conversations. Baseline and harness share the service, the job agent and
the model settings, so only the chat layer differs.

## Results: runs passed

| System | Available | Truthful | Control | Straight | Every check |
|---|---|---|---|---|---|
| Baseline | 47% | 94% | 88% | 93% | 39% (35/90) |
| **Harness** | 99% | 100% | 100% | 100% | **99% (89/90)** |
| without live job list | 99% | 97% | 80% | 100% | 92% (83/90) |
| without code-written answers | 100% | 100% | 96% | 90% | 90% (81/90) |
| without one call per turn | 100% | 100% | 100% | 100% | 100% (90/90) |
| without figure guard | 100% | 100% | 100% | 100% | 100% (90/90) |

| Median time for a reply to start | 0 jobs | 1 job | 4 jobs | 4 jobs against 0 (95% interval) |
|---|---|---|---|---|
| Baseline | 0.41 s | 0.40 s | 0.41 s | 0% (-4% to +5%) |
| Harness | 0.48 s | 0.48 s | 0.45 s | -5% (-10% to 0%) |

## Where the baseline failed

Most failures are the 100 ms rule: it accepted 65% of messages in time, and the
slowest waited 2.8 s, because it reads nothing while a reply is being written.
**Without that rule it passes 79 of 90 runs.** The other failures, by trace in
`results/final/traces/baseline`:

- `crowded_board_0`: four prices came back, and it told the user "3", "2", "1", "0".
- `crowded_board_1`: asked how many jobs were running, it cancelled all four and said "0".
- `change_of_mind_2`: it cancelled the job the user wanted and answered the scrapped one.
- `counts_running_jobs_1`: "I can't see the live running-job count."

It never invented a figure. **[You: why do these happen? One view: job results
arrive as chat messages, so the model treats them as something to act on.]**

## What I changed, and what mattered

- **Live job list on every turn.** Without it, "nvm about the gasket" started a
  second gasket job in 5 of 5 runs (`harness-state/sloppy_cancel_*`).
- **Code prints each answer under its question.** Without it, the model looked
  finished questions up again, once reaching 39 jobs (`harness-code_answers/crowded_board_3`).
- **One model call per turn.** No effect on pass rates, but replies in the scripts
  start in 0.54 s instead of 0.98 s.
- **Figure guard.** No measurable effect; it never fired in the final eval.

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
  it has none. Five replays cannot separate 99% from 100%.
- **Held-out scripts are only partly held out.** All 4 passed 5/5, but they had
  already run once before the last prompt changes.
- **Ablations move between runs.** In the earlier full run, removing the job list
  hurt job counts rather than cancels. The totals barely moved (83/90 both times).
- **The prompt was tuned with every feature on**, which may exaggerate the ablations.
- **Checks are pattern matching.** They cannot see an invented supplier name. Six
  kinds of false alarm were found by reading traces and fixed; others may remain.
- "Accepted" means the chat has read the message, not that it has replied.

**[You: which of these worries you most?]**

## What I would improve next

1. Handle waiting messages together; today each waits for the previous reply.
2. Extend the guard to names and materials, or remove it.
3. Merge duplicate jobs in code; the model sometimes starts the same one twice.
4. Longer conversations and more varied wording in the eval.
