# Write-up

I ran 18 scripts, 5 times each, against 4 systems, plus 120 separate conversations to
measure latency. Everything uses `gpt-6-luna` ($0.10 per million input tokens). The
baseline is a plain Pydantic AI chat loop with the lookup moved to a background task. I
made one other addition, a `cancel_job` tool, because without it the baseline could
never pass a cancel test. Both systems share the same service, job agent and model
settings, so the only real difference is the chat layer.

## Results: runs passed

| System | Available | Truthful | Control | Straight | Every check | Previous run |
|---|---|---|---|---|---|---|
| Baseline | 39% | 96% | 84% | 98% | 36% (32/90) | 35/90 |
| **Harness** | 99% | 100% | 100% | 100% | **99% (89/90)** | 89/90 |
| without live job list | 100% | 94% | 96% | 100% | 94% (85/90) | 83/90 |
| without code-written answers | 100% | 100% | 100% | 98% | 98% (88/90) | 81/90 |

The previous run (`results/early/second-full-run`) used the same design and prompt.

With 0, 1 and 4 jobs running, the harness took a median of 0.47, 0.49 and 0.46 s to
start a reply, and the baseline 0.43, 0.42 and 0.41 s. So four jobs didn't slow the
harness down (0%, 95% interval -5% to +6%, against a limit of 20%).

## Where the baseline failed

Mostly on the 100 ms rule. It can't read a new message while it is writing a reply, so
only 65% of messages were accepted in time, and the slowest waited 4 seconds. To be fair
to it, **without that rule it passes 82 of 90 runs.** The other failures were more
interesting (traces are in `results/final/traces/baseline`):

- `boss_pressure_1`: when pushed for a guess it rightly refused, but it also cancelled
  the lookup the user was waiting for, so the answer never came.
- `crowded_board_0`: asked to drop two of six lookups, it cancelled neither and started
  the other four again. It ended up with 14 jobs.
- `counts_running_jobs_2`: asked how many jobs were running, it started a job to find
  out. That failed, which set off another, and it reached 43 jobs.

It never made up a figure. I think the common cause is that it has no reliable view of
its own jobs, and results arrive as chat messages, so it feels it has to act on them.

## What I changed, and what mattered

My main idea was to let the model work out what the user wants, and let ordinary code
look after the facts.

- **A live job list on every turn.** Without it, the model said 3 jobs were running when
  there were 4, in 4 out of 5 runs (`harness-state/crowded_board_*`).
- **Code prints each answer under its question.** Without it, four prices came back and
  the user was told "4", "3", "2", "0" (`harness-code_answers/crowded_board_0`). This
  made a big difference in the previous run (81/90) but a small one here (88/90).
- **One model call per turn.** I tested this in the previous run. It didn't change the
  pass rate, but replies started in 0.54 s instead of 0.98 s.
- **A figure guard**, which hides numbers that no lookup returned. It made no measurable
  difference and has never fired in a full run. I kept it as cheap insurance.

## What didn't work

- The guard was too strict at first. It hid correct totals, and would have hidden "1945".
- I told the model to send arithmetic to jobs, and it then started a lookup for "What is
  12 times 3?". The first full run showed this, so I fixed it and ran everything again.
- OpenAI stores responses by default, which added about a second to every call. I turned
  that off for both systems.

## How far to trust this

- **The scripts are too easy now.** This is what worries me most. 99% means they have
  stopped finding faults, not that there are none. While chatting with it myself, I
  cancelled a job just as it finished, and it started the same lookup again. No script
  covers that.
- **Small differences are noise.** The same ablation scored 81 once and 88 the next time.
- **The harness's one miss** came from a pause in the eval program, which sent a message
  239 ms late. This happened to 9 of 7,160 messages over three full runs, baseline
  included. I still count it as a failure, because a real user would have felt it.
- **The held-out scripts are only partly held out.** The harness passes all 20 runs, but
  I had run them once before my last prompt changes.
- **The checks only match patterns**, so they would miss an invented supplier name. I
  found and fixed six kinds of false alarm by reading traces, and there may be more.

## What I would improve next

1. **Stop duplicate jobs in code.** The model is told not to start a lookup that is
   already running, but sometimes it does. Asking for a "best guess" started a second
   identical job in 2 of 5 runs, so the answer appeared twice. I would check the job list
   before starting anything. The hard part is spotting the same question in different
   words, and failed jobs should still be allowed to run again.
2. **Handle waiting messages together.** Messages are accepted instantly but answered one
   at a time. If someone asks for the clamp and then says "sorry, I meant the coupling",
   the model should see both at once and only look up the coupling.
3. **Extend the guard, or remove it.** It only checks numbers, so a made-up supplier or
   material would get through. Either it should cover those too, or it should go and keep
   the code simpler.
4. **Make the eval harder.** The scripts have five messages at most, and real chats are
   longer. I would add longer conversations and awkward timing, like the cancel above,
   and run more than 5 replays so that small differences mean something.
