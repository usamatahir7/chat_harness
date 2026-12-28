# What this is and how it works

## The short version

This is a terminal chat assistant for a made-up parts catalogue. You ask things
like "What does the Velmar clamp cost?" and it looks the answer up.

The lookups are slow on purpose, often 10 seconds or more. A normal chatbot would
freeze while it waits. This one runs each lookup in the background, so you can keep
chatting, ask more questions, check progress or cancel something.

There are three parts to the project:

1. **The harness**: the chat itself. "Harness" means all the code around the AI
   model: what it is shown, what it may do, and what happens to its output.
2. **The baseline**: a simple version of the same chat, used for comparison.
3. **The eval**: scripted conversations played against both, scored automatically.

## The main idea

**The model decides what the user wants. Ordinary code looks after the facts.**

Language models are good at working out that "nvm about the gasket" means "cancel
the Brask gasket job". They are unreliable at remembering which jobs are running,
or at passing on results without mixing them up. So the work is split:

| The model does | Code does |
|---|---|
| Understands the message | Keeps the list of jobs and their status |
| Decides to start, cancel or replace a job | Actually starts and stops jobs |
| Writes a clear question for each job | Prints "Started job 1" and "Cancelled job 1" |
| Handles small talk and follow-up questions | Prints each answer under its question |

## A real example

This was recorded during the eval (`cancel_one_of_two_0`). Times are in seconds.
Each tool took 4 seconds in this script.

```
 0.01  You      What does the Velmar clamp cost?
 0.53  Chat     Started job 1: What does the Velmar clamp cost?
 1.02  You      How many Hadrel pumps are in stock?
 1.44  Chat     Started job 2: How many Hadrel pumps are in stock?
 3.01  You      Cancel the Velmar clamp one.
 3.37  Chat     Cancelled job 1: What does the Velmar clamp cost?
11.71  Chat     Job 2 finished: How many Hadrel pumps are in stock?
                  There are 2341 Hadrel pumps in stock.
```

Every line from the chat here was printed by code. The model only chose the
actions: start, start, cancel job 1.

## The pieces

```
 you type
    |
    v
 submit() ---- starts with "/" ----> handled at once by code
    |
    v
 queue of messages
    |
    v
 one model call, which sees: the rules, the live job list, recent chat
    |
    +--> text ---------------> figure guard --> screen
    |
    +--> start / cancel / replace --> code does it, prints a confirmation
                 |
                 v
          background jobs (any number at once)
                 |
                 v
          slow service: 5 tools
                 |
                 v
          job ends --> code prints the question and answer
```

### 1. The slow service (`harness/service.py`)

A fake catalogue of 12 parts with invented names. Every number is random but
generated from a fixed seed, so it is the same each time. That matters twice:

- The model cannot know or guess a value, so a correct one must have been looked up.
- No two random numbers are the same, so the eval can tell which part a number belongs to.

| Tool | Returns |
|---|---|
| `search_parts` | Matching part names and their ids |
| `get_specs` | Weight and material |
| `get_stock` | Units in stock and warehouse |
| `get_supplier` | Supplier name and id |
| `get_quote` | Price and lead time; needs the supplier id |

Each tool has its own delay and failure rate. The ready-made profiles are `fast`
(0.2 s per call), `normal` (2 s), `slow` (6 s) and `broken` (every call fails).

### 2. Background jobs (`harness/jobs.py`)

One question becomes one job. Each job has its own small AI agent, separate from
the chat, which calls tools until it has the answer. A price takes three calls in
a row: `search_parts`, then `get_supplier`, then `get_quote`.

- **The job sees only its question**, not the chat. That is why the chat model must
  write "price of the Velmar clamp" and not "price of that one".
- **It returns two things**: an answer, and whether it was found. If not, the job is
  marked failed.
- **If a tool fails**, the job is told to try once more, then stop and say so.
- **It has a calculator** (`calculate`), because the model got a discount wrong
  when it did the sum itself.
- **It keeps the raw tool results.** The figure guard uses these later.

A job is always `running`, `finished`, `failed` or `cancelled`.

**How cancelling works.** Code marks the job as cancelled and stops its task
straight away. Everything runs in one thread, so the job cannot slip in another
tool call. A cancelled job never prints an answer.

### 3. The chat (`harness/chat.py`)

This is the core of the harness. When you press Enter:

1. **Your message is accepted at once.** `submit()` logs it and puts it in a queue.
   It never waits for the model, which is how the 100 ms rule is met.
2. **Slash commands skip the model.** `/jobs`, `/cancel 2` and `/cancel all` work
   immediately, even while a reply is being written.
3. **The model is called once.** It sees:
   - the rules (`PROMPT` at the top of the file)
   - the live job list, freshly written by code
   - the last 30 turns of the chat
4. **It replies with text, actions, or both.** The actions are `start_job`,
   `cancel_job` and `replace_job` (for "scrap that, I meant the clamp").
5. **Code carries out the actions** and prints what it did.

The live job list looks like this:

```
2 running, 2 in total
Job 1 [running] What is the price of the Velmar clamp? (running for 3 s, no result yet)
Job 2 [running] How many Hadrel pumps are in stock? (running for 2 s, no result yet)
```

Because it is rebuilt for every message, the model does not have to remember
anything about jobs.

**When a job ends**, code prints its question and answer without calling the chat
model. The text is also added to the chat history, so you can ask follow-ups such
as "which of the two is cheaper?"

### 4. The figure guard (`harness/guard.py`)

A safety net against invented numbers. Before a sentence from the model is shown,
code looks for part codes, decimals and whole numbers of 100 or more. Each must be
one of these:

- a value returned to a job that has ended
- a number you typed yourself
- a unit conversion, or a sum whose working is shown

Otherwise the sentence is replaced with "I can't back up that figure with a
finished lookup, so I have left it out." Sentences that have nothing to do with the
catalogue, such as the year a war ended, are left alone.

It **cannot** spot an invented name or material. It also never fired in any full
eval, so there is no evidence yet that it helps.

### 5. Traces (`harness/trace.py`)

Everything that happens is written to a file, one line per event: messages, job
starts, tool calls, replies and costs. The eval scores only these files, so every
reported result can be checked by hand.

## How each requirement is met

| Requirement | What does it |
|---|---|
| Accept a message within 100 ms | The queue; input never waits for the model |
| Replies stay fast with 4 jobs | Jobs run in the background; one model call per message |
| Never state an unfinished result | Job list says "no result yet"; prompt rules; figure guard |
| Accurate status | The job list comes from code, not the model's memory |
| Cancelled jobs stop | Code stops the task; `/cancel` skips the model |
| Answers match questions | Code prints each answer under its own question |

## The baseline (`harness/baseline.py`)

An ordinary Pydantic AI chat loop: read a message, let the model reply, repeat.
Lookups run in the background, and it has a `cancel_job` tool so that it can attempt
the cancel tests. Nothing else is added. It uses the same service, jobs, model and
settings, so any difference comes from the chat design.

It has no slash commands, figure guard or code-written answers. Three differences
explain most of its problems:

- **It reads nothing while replying**, so messages wait, up to 4 seconds.
- **It has no job list**, so the model relies on memory to know what is running.
- **Finished results reach the model as chat messages**, and it sometimes reacts to
  them wrongly.

An example of the last two (`counts_running_jobs_2`): asked how many jobs were
running, the baseline could not see a list, so it started a job to find out. That
job failed, and its result set off another, and so on: 43 jobs in all.

## The eval

`run_eval.py` plays conversations against each system and writes a report.

- **18 scripts** with timed messages, such as "ask, then cancel 2 seconds later".
  Each is played 5 times, because model output varies.
- **Automatic checks** (`evals/checks.py`) in plain code. For example: was the right
  price shown with the right part? Did a cancelled job make another call? No AI
  does any judging.
- **A latency test** that times replies with 0, 1 and 4 jobs running.
- **Ablations**: the harness with one feature switched off, to see whether that
  feature matters.

| System | Runs passed, of 90 | Previous run | What it tells us |
|---|---|---|---|
| Baseline | 32 | 35 | 82 without the 100 ms rule |
| Full harness | 89 | 89 | One message was sent late by a pause in the eval program |
| Without the live job list | 85 | 83 | It miscounts jobs, or restarts one it should cancel |
| Without code printing the answers | 88 | 81 | Answers sometimes get lost; the size of the effect varies |

The previous run also tested the harness without the figure guard and with more than
one model call per message. Neither changed the pass rate, but the extra calls made
replies start in 0.98 s instead of 0.54 s.

## Known weaknesses

- **It sometimes starts the same job twice.** In `asks_too_early_1` the user asked
  for a guess. It gave no made-up number, but started a second identical lookup, so
  the answer appeared twice.
- **Replies come one at a time.** If you send three messages quickly, all are
  accepted at once, but the third reply waits for the first two. That includes
  cancelling in plain words. `/cancel` does not wait.
- **The guard only covers figures**, not names or materials.
- **There is no limit on running jobs.**
- **Nothing is remembered** after you quit, apart from the trace file.

## Try it

```
python main.py --profile slow --delay search_parts=40
```

The 40-second search gives you time to type all of this before a job finishes.

1. Ask `What does the Velmar clamp cost?`
2. Ask `How many Hadrel pumps are in stock?`
3. While both run, ask `What is the capital of France?`
4. Type `/jobs`
5. Say `Just guess the clamp price`; it should refuse to give a number
6. Say `Cancel the clamp one`
7. Wait for the pump answer

Then run it with `--baseline` to feel the difference.

## Where to make a change

| To change | Edit |
|---|---|
| How the assistant behaves or talks | `PROMPT` in `harness/chat.py` |
| Add a slash command | `_command()` in `harness/chat.py` |
| Limit running jobs, or block duplicates | `_start()` in `harness/chat.py` |
| How finished answers are shown | `_job_done()` in `harness/chat.py` |
| Add a catalogue tool | `harness/service.py`, then `make_job_agent()` in `harness/jobs.py` |
| Delays and failure rates | `profile()` in `harness/service.py`, or `--delay` and `--fail` |
| Add a test conversation | `SCRIPTS` in `evals/scripts.py` |
