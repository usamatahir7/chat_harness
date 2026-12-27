"""Replay the eval and write a report.

    python run_eval.py                          full eval, about 30 minutes
    python run_eval.py --systems harness --scripts burst_of_four --replays 1
    python run_eval.py --rescore results/final  score saved traces, no API key needed
"""

import argparse
import asyncio
import time
from pathlib import Path

from dotenv import load_dotenv

from evals.driver import make_chat, play, play_latency
from evals.report import write_report
from evals.scripts import SCRIPTS
from harness.service import Service
from harness.trace import Trace

SYSTEMS = ["baseline", "harness", "harness-state", "harness-guard", "harness-code_answers", "harness-one_call"]
LATENCY_SYSTEMS = ["baseline", "harness"]


class Budget:
    def __init__(self, limit: float):
        self.limit, self.spent = limit, 0.0

    def check(self) -> None:
        if self.spent >= self.limit:
            raise SystemExit(f"Stopped: spent ${self.spent:.2f}, the limit is ${self.limit:.2f}")


async def run_all(jobs, parallel: int, budget: Budget, label: str) -> None:
    """Run the given (play function, *arguments) tuples, `parallel` at a time."""
    gate, done = asyncio.Semaphore(parallel), 0

    async def one(function, *args):
        nonlocal done
        async with gate:
            budget.check()
            trace = await function(*args)
            budget.spent += trace.cost()
            done += 1
            if done % 20 == 0 or done == len(jobs):
                print(f"{label}: {done}/{len(jobs)} runs, ${budget.spent:.3f} spent", flush=True)

    await asyncio.gather(*(one(*job) for job in jobs))


async def warm_up() -> None:
    """Creating the first API client blocks for about 0.2 s, so do it before anything is timed."""
    trace = Trace()
    await make_chat("harness", Service(trace), trace).close()


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--systems", nargs="+", default=SYSTEMS, choices=SYSTEMS)
    parser.add_argument("--scripts", nargs="+", default=None, help="script ids, or: dev, held_out")
    parser.add_argument("--replays", type=int, default=5)
    parser.add_argument("--latency-replays", type=int, default=20, help="conversations per number of jobs")
    parser.add_argument("--parallel", type=int, default=8)
    parser.add_argument("--budget", type=float, default=5.0, help="stop at this spend in dollars")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--rescore", type=Path, default=None, metavar="DIR")
    args = parser.parse_args()

    if args.rescore:
        print(write_report(args.rescore))
        return

    load_dotenv()
    out = args.out or Path("results") / time.strftime("%Y%m%d-%H%M%S")
    chosen = [s for s in SCRIPTS if not args.scripts or s.id in args.scripts
              or ("held_out" if s.held_out else "dev") in args.scripts]
    budget = Budget(args.budget)
    await warm_up()

    # Replay by replay, so slow spells at the API hit every system alike.
    talks = [(play, script, system, r, out / "traces" / system / f"{script.id}_{r}.jsonl")
             for r in range(args.replays) for script in chosen for system in args.systems]
    await run_all(talks, args.parallel, budget, "scripts")

    # Few at a time, so our own load does not slow the replies being timed.
    probes = [(play_latency, n, system, r, out / "traces" / system / f"latency_{n}_{r}.jsonl")
              for r in range(args.latency_replays) for n in (0, 1, 4)
              for system in args.systems if system in LATENCY_SYSTEMS]
    if probes:
        await run_all(probes, 3, budget, "latency")

    print(write_report(out))


if __name__ == "__main__":
    asyncio.run(main())
