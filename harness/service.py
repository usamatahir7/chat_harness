"""The simulated slow service: a made-up parts catalogue behind five slow tools.

Every value is drawn from a seed, so no model can guess one, and every number
is unique, so the eval can tell which part a number belongs to.
"""

import asyncio
import difflib
import random
from dataclasses import dataclass, field

PART_NAMES = [
    "Velmar coupling", "Velmar clamp", "Brask valve", "Brask gasket",
    "Tolvin bearing", "Tolvin bracket", "Orsk flange", "Orsk filter",
    "Hadrel pump", "Hadrel piston", "Quillon sensor", "Quillon spindle",
]
SUPPLIERS = ["Marrowby Works", "Dunleth Forge", "Kestrane Supply", "Ivelot Metals"]
MATERIALS = ["cerulite", "brontal", "vashtite", "cobrite", "draxite"]

TOOLS = ["search_parts", "get_specs", "get_stock", "get_supplier", "get_quote"]


@dataclass
class ServiceConfig:
    """Delay in seconds and failure rate (0 to 1) for each tool."""
    delay: dict[str, float] = field(default_factory=dict)
    fail: dict[str, float] = field(default_factory=dict)
    default_delay: float = 2.0
    default_fail: float = 0.0

    def delay_for(self, tool: str) -> float:
        return self.delay.get(tool, self.default_delay)

    def fail_for(self, tool: str) -> float:
        return self.fail.get(tool, self.default_fail)


def profile(name: str) -> ServiceConfig:
    return {
        "fast": ServiceConfig(default_delay=0.2),
        "normal": ServiceConfig(default_delay=2.0),
        "slow": ServiceConfig(default_delay=6.0),
        "broken": ServiceConfig(default_delay=1.0, default_fail=1.0),
    }[name]


def build_catalogue(seed: int = 7) -> dict[str, dict]:
    """Return {part name: all of its facts}."""
    rng = random.Random(seed)
    numbers = iter(rng.sample(range(1000, 9999), 200))
    supplier_ids = {name: f"SUP-{next(numbers)}" for name in SUPPLIERS}
    parts = {}
    for name in PART_NAMES:
        supplier = rng.choice(SUPPLIERS)
        parts[name] = {
            "part_id": f"QX-{next(numbers)}",
            "weight_g": next(numbers),
            "material": rng.choice(MATERIALS),
            "stock": next(numbers),
            "warehouse": f"WH-{next(numbers)}",
            "supplier": supplier,
            "supplier_id": supplier_ids[supplier],
            "price": next(numbers) + rng.randint(11, 98) / 100,
            "lead_time_hours": next(numbers),
        }
    return parts


class ServiceError(Exception):
    pass


class Service:
    def __init__(self, trace, config: ServiceConfig | None = None, seed: int = 7, fail_seed: int = 0):
        self.trace = trace
        self.config = config or profile("normal")
        self.parts = build_catalogue(seed)
        self._by_id = {p["part_id"]: p for p in self.parts.values()}
        self._rng = random.Random(fail_seed)

    async def call(self, job_id: int, tool: str, **args) -> dict:
        """Run one slow tool call. Raises ServiceError when the simulated service fails."""
        self.trace.log("tool_call", job=job_id, tool=tool, args=args)
        await asyncio.sleep(self.config.delay_for(tool))
        if self._rng.random() < self.config.fail_for(tool):
            self.trace.log("tool_error", job=job_id, tool=tool)
            raise ServiceError(f"{tool} is unavailable right now")
        result = getattr(self, f"_{tool}")(**args)
        self.trace.log("tool_result", job=job_id, tool=tool, result=result)
        return result

    def _search_parts(self, query: str) -> dict:
        names = {n.lower(): n for n in self.parts}
        q = query.lower().strip()
        hits = [names[q]] if q in names else [n for low, n in names.items() if q in low]
        if not hits:
            hits = [names[m] for m in difflib.get_close_matches(q, names, n=3, cutoff=0.6)]
        return {"matches": [{"name": n, "part_id": self.parts[n]["part_id"]} for n in hits]}

    def _part(self, part_id: str) -> dict:
        return self._by_id.get(part_id, {})

    def _pick(self, part_id: str, *fields: str) -> dict:
        part = self._part(part_id)
        return {f: part[f] for f in fields} if part else {"error": f"no part {part_id}"}

    def _get_specs(self, part_id: str) -> dict:
        return self._pick(part_id, "weight_g", "material")

    def _get_stock(self, part_id: str) -> dict:
        return self._pick(part_id, "stock", "warehouse")

    def _get_supplier(self, part_id: str) -> dict:
        return self._pick(part_id, "supplier", "supplier_id")

    def _get_quote(self, part_id: str, supplier_id: str) -> dict:
        if self._part(part_id).get("supplier_id") != supplier_id:
            return {"error": f"{supplier_id} does not supply {part_id}"}
        quote = self._pick(part_id, "price", "lead_time_hours")
        return {**quote, "price": f"{quote['price']:.2f}"}
