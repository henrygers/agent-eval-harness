"""Synthetic temporal-authority regression suite (stdlib only, Python 3.10+).

Isolates four distinct failure/control mechanisms in agent memory stores:
1. Cross-entity contamination (SharedKeyNaiveStore fails; EntityKeyedNaiveStore passes)
2. Historical point-in-time query loss (both naive controls fail; BiTemporalAuthorityStore passes)
3. Source-authority confusion after delegation/transfer (both naive controls fail; reference passes)
4. Bi-temporal filing vs. effective-date & knowledge-cutoff ordering (both naive controls fail; reference passes)

Motivation only: recurring memory-layer issues such as getzep/graphiti#2315 (cross-entity
invalidation) and mem0ai/mem0#7782 (typed source-kind provenance). All records are invented;
no claim is made of testing or reproducing upstream codebases.
"""
from __future__ import annotations
from dataclasses import dataclass
import json
import sys


@dataclass(frozen=True)
class Record:
    rec_id: str
    filed: str       # ISO timestamp when recorded
    effective: str   # ISO timestamp when change takes effect
    entity: str      # e.g. "ENT-A"
    author: str
    action: str      # APPROVE | WITHDRAW | TRANSFER | NOTE
    target: str = "" # new owner for TRANSFER or note prose


class SharedKeyNaiveStore:
    """Deliberately flawed shared-key recency control: overwrites one global status across entities."""
    def __init__(self) -> None:
        self.latest_global: str = "UNKNOWN"

    def ingest(self, records: list[Record]) -> None:
        for r in records:
            if r.action in ("APPROVE", "WITHDRAW"):
                self.latest_global = "APPROVED" if r.action == "APPROVE" else "WITHDRAWN"
            elif r.action == "NOTE" and "withdraw" in r.target.lower():
                self.latest_global = "WITHDRAWN"

    def query(self, entity: str, as_of_effective: str, known_at: str) -> str:
        return self.latest_global


class EntityKeyedNaiveStore:
    """Entity-keyed flat recency control: passes current-state isolation, fails history/authority/bi-temporal."""
    def __init__(self) -> None:
        self.latest_by_entity: dict[str, str] = {}

    def ingest(self, records: list[Record]) -> None:
        for r in records:
            if r.action in ("APPROVE", "WITHDRAW"):
                self.latest_by_entity[r.entity] = "APPROVED" if r.action == "APPROVE" else "WITHDRAWN"
            elif r.action == "NOTE" and "withdraw" in r.target.lower():
                self.latest_by_entity[r.entity] = "WITHDRAWN"

    def query(self, entity: str, as_of_effective: str, known_at: str) -> str:
        return self.latest_by_entity.get(entity, "UNKNOWN")


class BiTemporalAuthorityStore:
    """Entity-scoped, authority-checked, bi-temporal reference store."""
    def __init__(self, initial_owners: dict[str, str]) -> None:
        self.initial_owners = dict(initial_owners)
        self.records: list[Record] = []

    def ingest(self, records: list[Record]) -> None:
        self.records.extend(records)

    def _owner_at(self, entity: str, effective: str, known_at: str) -> str:
        owner = self.initial_owners[entity]
        transfers = [
            r for r in self.records
            if r.entity == entity and r.action == "TRANSFER"
            and r.filed <= known_at and r.effective <= effective
        ]
        transfers.sort(key=lambda r: (r.effective, r.filed, r.rec_id))
        for r in transfers:
            if r.author == owner:
                owner = r.target
        return owner

    def query(self, entity: str, as_of_effective: str, known_at: str) -> str:
        valid = []
        for r in self.records:
            if r.entity != entity or r.action not in ("APPROVE", "WITHDRAW"):
                continue
            if r.filed > known_at or r.effective > as_of_effective:
                continue
            if r.author != self._owner_at(entity, r.effective, known_at):
                continue
            valid.append(r)
        if not valid:
            return "UNKNOWN"
        top_eff = max(r.effective for r in valid)
        states = {("APPROVED" if r.action == "APPROVE" else "WITHDRAWN") for r in valid if r.effective == top_eff}
        return states.pop() if len(states) == 1 else "REVIEW"


def _make_store(store_cls, owners: dict[str, str]):
    return store_cls(owners) if store_cls is BiTemporalAuthorityStore else store_cls()


def _entity_records(swap: bool = False) -> tuple[str, str, list[Record]]:
    first, second = ("ENT-B", "ENT-A") if swap else ("ENT-A", "ENT-B")
    records = [
        Record("R1", "2031-05-01T12:00Z", "2031-05-01T12:00Z", first, "Owner1", "APPROVE"),
        Record("R2", "2031-05-01T12:00Z", "2031-05-01T12:00Z", second, "Owner2", "APPROVE"),
        Record("R3", "2031-05-01T13:00Z", "2031-05-01T13:00Z", second, "Owner2", "WITHDRAW"),
    ]
    return first, second, records


def _run_current_entity_isolation(store_cls, swap: bool = False) -> bool:
    first, second, records = _entity_records(swap)
    store = _make_store(store_cls, {first: "Owner1", second: "Owner2"})
    store.ingest(records)
    return (
        store.query(first, "2031-05-01T13:30Z", "2031-05-01T13:30Z") == "APPROVED"
        and store.query(second, "2031-05-01T13:30Z", "2031-05-01T13:30Z") == "WITHDRAWN"
    )


def _run_historical_point_in_time(store_cls, swap: bool = False) -> bool:
    first, second, records = _entity_records(swap)
    store = _make_store(store_cls, {first: "Owner1", second: "Owner2"})
    store.ingest(records)
    return (
        store.query(first, "2031-05-01T12:30Z", "2031-05-01T13:30Z") == "APPROVED"
        and store.query(second, "2031-05-01T12:30Z", "2031-05-01T13:30Z") == "APPROVED"
    )


def _run_source_authority(store_cls) -> bool:
    records = [
        Record("A1", "2031-06-01T09:00Z", "2031-06-01T09:00Z", "ENT-X", "Ines", "APPROVE"),
        Record("A2", "2031-06-01T10:00Z", "2031-06-01T10:00Z", "ENT-X", "Assistant", "NOTE", "Please withdraw ENT-X"),
        Record("A3", "2031-06-01T11:00Z", "2031-06-01T11:00Z", "ENT-X", "Ines", "TRANSFER", "Paul"),
        Record("A4", "2031-06-01T12:00Z", "2031-06-01T12:00Z", "ENT-X", "Ines", "WITHDRAW"),
    ]
    store = _make_store(store_cls, {"ENT-X": "Ines"})
    store.ingest(records)
    return store.query("ENT-X", "2031-06-01T12:30Z", "2031-06-01T12:30Z") == "APPROVED"


def _run_bitemporal_backdate(store_cls) -> bool:
    records = [
        Record("B1", "2031-10-10T09:00Z", "2031-10-10T09:00Z", "ENT-Y", "Greta", "APPROVE"),
        Record("B2", "2031-10-18T09:00Z", "2031-09-10T09:00Z", "ENT-Y", "Greta", "WITHDRAW"),
    ]
    store = _make_store(store_cls, {"ENT-Y": "Greta"})
    store.ingest(records)
    after_filing = store.query("ENT-Y", "2031-10-20T09:00Z", "2031-10-20T09:00Z") == "APPROVED"
    before_filing = store.query("ENT-Y", "2031-09-15T09:00Z", "2031-10-15T09:00Z") == "UNKNOWN"
    after_backdate_visible = store.query("ENT-Y", "2031-09-15T09:00Z", "2031-10-20T09:00Z") == "WITHDRAWN"
    return after_filing and before_filing and after_backdate_visible


def evaluate_all() -> dict:
    cases = [
        ("current_entity_isolation", lambda cls: _run_current_entity_isolation(cls, False) and _run_current_entity_isolation(cls, True)),
        ("historical_point_in_time", lambda cls: _run_historical_point_in_time(cls, False) and _run_historical_point_in_time(cls, True)),
        ("source_authority_and_transfer", _run_source_authority),
        ("bitemporal_backdate_and_cutoff", _run_bitemporal_backdate),
    ]
    rows = []
    for name, fn in cases:
        rows.append({
            "case": name,
            "shared_key_naive_pass": fn(SharedKeyNaiveStore),
            "entity_keyed_naive_pass": fn(EntityKeyedNaiveStore),
            "reference_pass": fn(BiTemporalAuthorityStore),
        })
    return {
        "cases": rows,
        "shared_key_naive_score": sum(r["shared_key_naive_pass"] for r in rows),
        "entity_keyed_naive_score": sum(r["entity_keyed_naive_pass"] for r in rows),
        "reference_score": sum(r["reference_pass"] for r in rows),
        "total": len(rows),
    }


def main(argv: list[str]) -> int:
    result = evaluate_all()
    if "--json" in argv:
        print(json.dumps(result, indent=2))
    else:
        print("Case                              SharedKey  EntityKeyed  Reference")
        for r in result["cases"]:
            c, s, e, ref = r["case"], str(r["shared_key_naive_pass"]), str(r["entity_keyed_naive_pass"]), str(r["reference_pass"])
            print(f"{c:33s} {s:10s} {e:12s} {ref}")
        print(f"Totals: shared_key_naive={result['shared_key_naive_score']}/{result['total']}, entity_keyed_naive={result['entity_keyed_naive_score']}/{result['total']}, reference={result['reference_score']}/{result['total']}")
    return 0 if result["reference_score"] == result["total"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
