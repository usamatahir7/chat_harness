"""One JSON line per event. The eval reads nothing else."""

import json
import time
from pathlib import Path


class Trace:
    def __init__(self, path: Path | None = None):
        self.events: list[dict] = []
        self._start = time.perf_counter()
        self._file = None
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            self._file = path.open("w", encoding="utf-8")

    def now(self) -> float:
        return time.perf_counter() - self._start

    def log(self, kind: str, **data) -> dict:
        event = {"t": round(self.now(), 4), "kind": kind, **data}
        self.events.append(event)
        if self._file:
            self._file.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    def log_usage(self, purpose: str, usage, **data) -> None:
        self.log("model_usage", purpose=purpose, requests=getattr(usage, "requests", 1),
                 input_tokens=usage.input_tokens, output_tokens=usage.output_tokens,
                 cost=cost_usd(usage), **data)

    def cost(self) -> float:
        return sum(e["cost"] for e in self.events if e["kind"] == "model_usage")

    def close(self) -> None:
        if self._file:
            self._file.close()
            self._file = None


def cost_usd(usage) -> float:
    """Estimate for gpt-6-luna. All input is priced at the cache-write rate ($0.125 per
    million), which is above the list price ($0.10), so the budget errs on the safe side."""
    return usage.input_tokens * 0.125e-6 + usage.output_tokens * 0.50e-6
