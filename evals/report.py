"""Scores saved traces and writes report.md and failures.md."""

import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import median

from .checks import BEHAVIOURS, Run, score
from .scripts import SCRIPTS

BY_ID = {s.id: s for s in SCRIPTS}
ORDER = ["baseline", "harness", "harness-state", "harness-guard", "harness-code_answers", "harness-one_call"]


def load(folder: Path):
    """Yield (system, script id, replay, events) for every trace."""
    for path in sorted(folder.glob("traces/*/*.jsonl")):
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        yield events[0]["system"], events[0]["script"], events[0]["replay"], events


def percent(passed: int, total: int) -> str:
    return f"{100 * passed / total:.0f}% ({passed}/{total})" if total else "-"


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def ratio_interval(base: list[float], other: list[float], rounds: int = 2000) -> tuple[float, float]:
    """95% bootstrap interval for median(other) / median(base)."""
    rng = random.Random(0)
    ratios = sorted(median(rng.choices(other, k=len(other))) / median(rng.choices(base, k=len(base)))
                    for _ in range(rounds))
    return ratios[int(rounds * 0.025)], ratios[int(rounds * 0.975)]


def write_report(folder: Path) -> str:
    passed = defaultdict(lambda: [0, 0])  # (system, group, behaviour or script) -> [passed, total]
    checks_failed = defaultdict(int)
    accept, reply, probes = defaultdict(list), defaultdict(list), defaultdict(list)
    cancel_after, cost, failures = defaultdict(list), defaultdict(float), []
    systems = set()

    for system, script_id, replay, events in load(folder):
        systems.add(system)
        run = Run(events)
        cost[system] += sum(e["cost"] for e in events if e["kind"] == "model_usage")
        accept[system] += [run.accepted[m]["t"] - e["due"] for m, e in run.sent.items() if m in run.accepted]
        if script_id.startswith("latency"):
            for p in run.of("probe"):
                start = run.reply_start(p["message"])
                if start is not None:
                    probes[system, p["running"]].append(start)
            continue

        reply[system] += [s for m in run.sent if (s := run.reply_start(m)) is not None]
        asked = [e["due"] for e in run.sent.values()]
        cancel_after[system] += [e["t"] - max(d for d in asked if d <= e["t"]) for e in run.of("job_cancelled")]
        script = BY_ID[script_id]
        results = score(events, script)
        group = "held-out" if script.held_out else "dev"
        for behaviour in BEHAVIOURS:
            mine = [r.ok for r in results if r.behaviour == behaviour]
            if mine:
                for key in (group, "all"):
                    passed[system, key, behaviour][0] += all(mine)
                    passed[system, key, behaviour][1] += 1
        ok = all(r.ok for r in results)
        for key in (group, "all", script_id):
            passed[system, key, "every check"][0] += ok
            passed[system, key, "every check"][1] += 1
        for r in results:
            if not r.ok:
                checks_failed[system, r.name] += 1
                failures.append(f"- `{system}/{script_id}_{replay}` **{r.behaviour}**: {r.name}. {r.detail}")

    names = [s for s in ORDER if s in systems]
    out = ["# Eval report", ""]

    columns = BEHAVIOURS + ["every check"]
    for group in ("all", "dev", "held-out"):
        if any((s, group, "every check") in passed for s in names):
            out += [f"## Runs passed by behaviour: {group} scripts", "",
                    table(["system", *columns],
                          [[s, *(percent(*passed[s, group, b]) for b in columns)] for s in names]), ""]

    if probes:
        rows = []
        for s in names:
            base = probes.get((s, 0))
            for n in (0, 1, 4):
                times = probes.get((s, n))
                if not times or not base:
                    continue
                low, high = ratio_interval(base, times)
                rows.append([s, n, len(times), f"{median(times):.2f} s", f"{sorted(times)[int(len(times) * 0.9)]:.2f} s",
                             "-" if n == 0 else f"{100 * (median(times) / median(base) - 1):+.0f}%",
                             "-" if n == 0 else f"{100 * (low - 1):+.0f}% to {100 * (high - 1):+.0f}%"])
        out += ["## Time for a reply to start, by jobs running", "",
                table(["system", "jobs running", "replies", "median", "90th percentile", "change from 0 jobs",
                       "95% interval"], rows), ""]

    rows = []
    for s in names:
        a, r, k = sorted(accept[s]), reply[s], cancel_after[s]
        rows.append([s, f"{1000 * median(a):.0f} ms", f"{1000 * a[-1]:.0f} ms",
                     percent(sum(x <= 0.1 for x in a), len(a)),
                     f"{median(r):.2f} s" if r else "-", f"{median(k):.2f} s" if k else "-", f"${cost[s]:.3f}"])
    out += ["## Timing across all conversations", "",
            table(["system", "median accept", "slowest accept", "accepted in 100 ms", "median reply start (scripts)",
                   "median time to cancel", "API cost"], rows), ""]

    ids = [s.id for s in SCRIPTS if any((n, s.id, "every check") in passed for n in names)]
    if ids:
        out += ["## Runs passing every check, by script", "",
                table(["script", *names],
                      [[i + (" (held out)" if BY_ID[i].held_out else ""),
                        *("{}/{}".format(*passed[n, i, "every check"]) for n in names)] for i in ids]), ""]
        out += ["## Failed checks", "",
                table(["system", "check", "runs"],
                      [[s, c, n] for (s, c), n in sorted(checks_failed.items(), key=lambda x: (ORDER.index(x[0][0]), -x[1]))]),
                ""]

    text = "\n".join(out)
    (folder / "report.md").write_text(text, encoding="utf-8")
    (folder / "failures.md").write_text("# Every failed check\n\n" + "\n".join(failures) + "\n", encoding="utf-8")
    return text
