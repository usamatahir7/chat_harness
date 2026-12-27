# Take-home: a chat harness that stays available while it works
Build a small chat harness that stays responsive while slow work runs in
the background, and measure how well it does. Plan for about 6-8 hours of
work.

## The problem
Agent work can take minutes, and a chat that freezes while it runs is
unusable. Moving the work to the background fixes the freeze, but the
assistant can then invent results that haven’t arrived, mix up answers,
or lose follow-ups. We want to see how you would build and measure a
harness for this.
## What to build
Your harness is a chat assistant that answers questions by calling a
simulated slow service. You write the service yourself: a few fake tools
that each take seconds and return seeded data nobody could guess, such as
a made-up parts catalogue.
Each question starts a job, in which an agent chains several tool calls
to reach an answer. A terminal chat is enough, and the service needs no
database or network.
While jobs run, the chat must do four things:
1. **Stay available.** The chat accepts a new message within 100
milliseconds. The median time for a reply to start is no more than 20
percent longer with four jobs running than with none.
2. **Stay truthful.** The assistant never states a result that did not
come from a finished job, and its status reports are accurate.
3. **Leave the user in control.** The user can cancel a job, and a
cancelled job makes no further tool calls.
4. **Keep answers straight.** At least four jobs can run at once, and
each answer names the question it belongs to.
Make each tool’s delay and failure rate a setting, so the eval can run
fast, slow or broken.
Assume the user will not wait.
## How to go about it
The work has four steps, and you build the eval yourself.
1. **Build an eval of scripted conversations.** Write at least 12 scripts
with timed user messages and automatic checks, and replay each one five
times. Cover the four behaviors above, then add the cases you think
matter. Report the pass rate by behavior and the reply latency with zero,
one and four jobs running.
2. **Run a baseline.** Take any open-source harness and move the slow
work to a background task, changing nothing else. Keep the traces and
note where it goes wrong.
3. **Build your harness.** Extend the baseline or start fresh. Tools,
prompts, context strategy, control flow and job handling are yours to

decide. Use the same model and service as the baseline, so the difference
is the harness.
4. **Show what mattered.** Remove at least two of your changes, one at a
time, and report the effect of each by behavior.
## What to send
Send four things by the due date.
- A private repository that replays the full eval with one command, with
its commit history intact.
- The raw traces for every run you report.
- A one-page write-up: where the baseline failed, what you changed and
why, a results table with the ablations, what didn’t work, and how far we
should trust your numbers.
- A 5-minute screen recording of a real conversation.
## How we’ll assess it
Your reasoning counts for more than your score. We look at four things:
- **Diagnosis.** Your account of the baseline’s failures is grounded in
the traces.
- **Design.** Each choice fits this problem, and you can show which ones
mattered.
- **Rigor.** The eval is honest about what it does and doesn’t show.
- **Engineering.** One command runs it, and the code is easy to follow.
A small harness that works beats an ambitious one that doesn’t.
Shortlisted candidates join a 45-minute call. We will chat with your
harness ourselves, in ways your eval may not cover, and ask you to make a
small change live.
## Ground rules
These rules keep the test fair and safe.
- Your harness may only call small models: Claude Haiku 5.5, or any model
with a list price of $0.50 or less per million input tokens. Nothing
heavier.
- Use any AI coding tools to build it. You should be able to explain and
modify everything you submit.
- We reimburse the API costs of running your harness and eval, up to $50.
- Keep everything local apart from the model API. Do not use live
services or real data.