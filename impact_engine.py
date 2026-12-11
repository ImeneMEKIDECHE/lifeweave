"""
impact_engine.py — Deterministic multi-hop impact analysis engine.

Given a set of newly ingested knowledge atoms, finds all existing knowledge
that is affected using bounded graph traversal through Relate.

Impact classification is DETERMINISTIC (pure graph logic).
Evidence text synthesis uses Claude only after paths are found.
No LLM is used to discover or fabricate graph paths.

IMPORTANT — scope of "deterministic":
  Graph traversal and impact classification are fully deterministic given
  the graph state.  LLM-based atom extraction (see llm_research.py) is NOT
  deterministic and may contain extraction errors.  Impact paths are only
  as correct as the relationships in the graph.

Impact types (in priority order):
  FEASIBILITY_CHANGE  — a blocking constraint is addressed by new knowledge.
                        "partially-feasible" when other constraints remain.
                        "feasible" only when NO modeled constraint remains
                        (does not imply global feasibility — the graph model
                        may be incomplete).
  CONSTRAINT_RESOLVED — an active constraint is directly addressed (1–2 hops)
  CONTRADICTION       — new fact is inconsistent with an existing fact
  OPPORTUNITY         — dormant node connected to now-enabled resources
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import relate_graph as rg


# ── Data model ────────────────────────────────────────────────────────────────

@dataclass
class ImpactResult:
    impact_type: str               # FEASIBILITY_CHANGE | CONTRADICTION |
                                   # CONSTRAINT_RESOLVED | OPPORTUNITY
    affected_id: str
    affected_name: str
    affected_type: str
    trigger_id: str                # new atom that caused this impact
    trigger_name: str
    path_steps: list               # [{from_name, rel, to_name, ...}]
    confidence: float              # 0.0–1.0
    description: str               # one-line human description
    before_status: str
    after_status: str              # projected status post-impact
    remaining_constraints: list[str] = field(default_factory=list)  # unresolved blockers
    evidence_source: Optional[str] = None  # source title if traceable

    def path_string(self) -> str:
        """Human-readable evidence path like A →[ENABLES]→ B →[BLOCKS]→ C"""
        if not self.path_steps:
            return "(direct)"
        parts = [self.path_steps[0]["from_name"]]
        for step in self.path_steps:
            parts.append(f" →[{step['rel']}]→ {step['to_name']}")
        return "".join(parts)

    def hop_count(self) -> int:
        return len(self.path_steps)


# ── Core analysis ─────────────────────────────────────────────────────────────

IMPACT_PRIORITY = {
    "FEASIBILITY_CHANGE":  0,
    "CONSTRAINT_RESOLVED": 1,
    "CONTRADICTION":       2,
    "OPPORTUNITY":         3,
}


def analyze_impact(new_katom_ids: list[str], max_hops: int = 3) -> list[ImpactResult]:
    """
    Deterministic multi-hop impact analysis.

    For each newly ingested atom, traverses the graph up to max_hops.
    Classifies each reachable node by impact type.
    Deduplicates by (impact_type, affected_id), keeping highest confidence.
    Returns results sorted by impact priority then confidence (desc).

    Pure graph logic — no LLM involvement.
    """
    raw: list[ImpactResult] = []

    for new_id in new_katom_ids:
        new_atom = rg.get_katom(new_id)
        if not new_atom:
            continue

        paths = rg.find_impact_paths(new_id, max_hops=max_hops)

        for path in paths:
            result = _classify(new_atom, path)
            if result:
                raw.append(result)

    # Deduplicate: keep highest confidence per (impact_type, affected_id)
    best: dict[tuple, ImpactResult] = {}
    for r in raw:
        key = (r.impact_type, r.affected_id)
        if key not in best or r.confidence > best[key].confidence:
            best[key] = r

    return sorted(
        best.values(),
        key=lambda x: (IMPACT_PRIORITY.get(x.impact_type, 99), -x.confidence),
    )


def _classify(new_atom: dict, path: dict) -> Optional[ImpactResult]:
    """
    Classify the impact of new_atom on the atom at the end of this path.
    Returns None if the path does not indicate a meaningful impact.
    """
    end_id     = path["end_id"]
    end_name   = path["end_name"]
    end_type   = path["end_type"]
    end_status = path["end_status"]
    steps      = path["path_steps"]
    hops       = path["hops"]

    rel_sequence = [s["rel"] for s in steps]

    # ── CONTRADICTION ─────────────────────────────────────────────────────────
    # Pattern: new_fact --CONTRADICTS--> existing_fact
    if "CONTRADICTS" in rel_sequence:
        # Check it's the first hop (direct contradiction)
        if rel_sequence[0] == "CONTRADICTS" and hops == 1:
            src = rg.get_source_for_katom(end_id)
            return ImpactResult(
                impact_type="CONTRADICTION",
                affected_id=end_id,
                affected_name=end_name,
                affected_type=end_type,
                trigger_id=new_atom["id"],
                trigger_name=new_atom["name"],
                path_steps=steps,
                confidence=0.95,
                description=(
                    f"**{new_atom['name']}** directly contradicts "
                    f"**{end_name}** — existing knowledge may be obsolete."
                ),
                before_status=end_status,
                after_status="potentially-obsolete",
                evidence_source=src["title"] if src else None,
            )

    # ── CONSTRAINT_RESOLVED ───────────────────────────────────────────────────
    # Pattern: new_fact --ENABLES--> active_constraint
    if (
        end_type == "Constraint"
        and end_status == "active"
        and hops <= 2
        and "ENABLES" in rel_sequence
        and rel_sequence[0] == "ENABLES"
    ):
        src = rg.get_source_for_katom(end_id)
        return ImpactResult(
            impact_type="CONSTRAINT_RESOLVED",
            affected_id=end_id,
            affected_name=end_name,
            affected_type=end_type,
            trigger_id=new_atom["id"],
            trigger_name=new_atom["name"],
            path_steps=steps,
            confidence=0.88,
            description=(
                f"**{new_atom['name']}** directly addresses constraint "
                f"**{end_name}**, which was blocking downstream projects."
            ),
            before_status="active",
            after_status="resolved",
            evidence_source=src["title"] if src else None,
        )

    # ── FEASIBILITY_CHANGE ────────────────────────────────────────────────────
    # Pattern: ... --ENABLES--> constraint --BLOCKS--> project/idea
    # The path contains both ENABLES (new atom enabling something) and BLOCKS
    # (that something was blocking the end node).
    if (
        end_type in ("Project", "Idea")
        and end_status in ("infeasible", "dormant", "blocked")
        and "ENABLES" in rel_sequence
        and "BLOCKS" in rel_sequence
    ):
        # Verify structural order: ENABLES must come before BLOCKS in the path
        idx_enables = next((i for i, r in enumerate(rel_sequence) if r == "ENABLES"), -1)
        idx_blocks  = next((i for i, r in enumerate(rel_sequence) if r == "BLOCKS"),  -1)
        if idx_enables < idx_blocks:
            # The constraint being addressed is the node that directly BLOCKS the
            # end node — the from_id of the last step in the path.
            addressed_constraint_id = steps[-1]["from_id"] if steps else new_atom["id"]
            remaining = _find_remaining_constraints(
                end_id, addressed_constraint_id=addressed_constraint_id
            )
            n_rem = len(remaining)
            if not remaining:
                confidence = 0.82
                after = "feasible"
                desc = (
                    f"**{new_atom['name']}** resolves the last modeled blocking "
                    f"constraint on **{end_name}**. No further constraints detected "
                    f"in this graph — verify graph completeness before concluding "
                    f"global feasibility."
                )
            else:
                confidence = 0.65
                after = "partially-feasible"
                desc = (
                    f"**{new_atom['name']}** addresses one blocking constraint on "
                    f"**{end_name}** but {n_rem} constraint(s) remain unresolved "
                    f"in the graph. Project is not yet globally feasible."
                )
            src = rg.get_source_for_katom(end_id)
            return ImpactResult(
                impact_type="FEASIBILITY_CHANGE",
                affected_id=end_id,
                affected_name=end_name,
                affected_type=end_type,
                trigger_id=new_atom["id"],
                trigger_name=new_atom["name"],
                path_steps=steps,
                confidence=confidence,
                description=desc,
                before_status=end_status,
                after_status=after,
                remaining_constraints=remaining,
                evidence_source=src["title"] if src else None,
            )

    # ── OPPORTUNITY ───────────────────────────────────────────────────────────
    # Pattern: new_fact --ENABLES--> dormant resource/idea (short path)
    if (
        end_type in ("Resource", "Idea")
        and end_status == "dormant"
        and hops <= 2
        and "ENABLES" in rel_sequence
    ):
        src = rg.get_source_for_katom(end_id)
        return ImpactResult(
            impact_type="OPPORTUNITY",
            affected_id=end_id,
            affected_name=end_name,
            affected_type=end_type,
            trigger_id=new_atom["id"],
            trigger_name=new_atom["name"],
            path_steps=steps,
            confidence=0.72,
            description=(
                f"**{new_atom['name']}** creates a new opportunity for "
                f"**{end_name}** — previously dormant knowledge is now relevant."
            ),
            before_status=end_status,
            after_status="potentially-active",
            evidence_source=src["title"] if src else None,
        )

    return None


def _find_remaining_constraints(
    katom_id: str, addressed_constraint_id: str
) -> list[str]:
    """
    Return names of constraints still blocking katom_id,
    excluding the one constraint being directly addressed by the current path.

    addressed_constraint_id is the ID of the constraint node that BLOCKS
    katom_id and is being enabled by the new atom (steps[-1]["from_id"]).

    Uses single-hop [:BLOCKS] query for determinism.
    Note: only constraints currently modeled in the graph are considered.
    The result does NOT imply global feasibility.
    """
    blockers = rg.find_blockers_of(katom_id)
    remaining = []
    for b in blockers:
        if b["status"] == "active" and b["id"] != addressed_constraint_id:
            remaining.append(b["name"])
    return remaining


# ── Contradiction scan (across the full graph) ────────────────────────────────

def scan_contradictions() -> list[ImpactResult]:
    """
    Find all existing CONTRADICTS relationships in the graph.
    Returns ImpactResult list for display — deterministic.
    """
    rels = [r for r in rg.get_all_relationships() if r["rel_type"] == "CONTRADICTS"]
    results = []
    for rel in rels:
        src = rg.get_source_for_katom(rel["to_id"])
        results.append(
            ImpactResult(
                impact_type="CONTRADICTION",
                affected_id=rel["to_id"],
                affected_name=rel["to_name"],
                affected_type=rel["to_type"],
                trigger_id=rel["from_id"],
                trigger_name=rel["from_name"],
                path_steps=[{
                    "from_name": rel["from_name"],
                    "from_id": rel["from_id"],
                    "from_type": rel["from_type"],
                    "rel": "CONTRADICTS",
                    "to_name": rel["to_name"],
                    "to_id": rel["to_id"],
                    "to_type": rel["to_type"],
                }],
                confidence=rel.get("confidence") or 0.9,
                description=(
                    f"**{rel['from_name']}** contradicts "
                    f"**{rel['to_name']}** — both are recorded facts."
                ),
                before_status="active",
                after_status="potentially-obsolete",
                evidence_source=src["title"] if src else None,
            )
        )
    return results


def apply_status_updates(results: list[ImpactResult]) -> dict[str, int]:
    """
    Apply status changes to the graph for confirmed impacts.
    Returns count of updates by type.
    """
    counts: dict[str, int] = {}
    for r in results:
        if r.impact_type == "CONSTRAINT_RESOLVED":
            if rg.update_katom_status(r.affected_id, "resolved"):
                counts["CONSTRAINT_RESOLVED"] = counts.get("CONSTRAINT_RESOLVED", 0) + 1
        elif r.impact_type == "FEASIBILITY_CHANGE" and r.after_status == "feasible":
            if rg.update_katom_status(r.affected_id, "feasible"):
                counts["FEASIBILITY_CHANGE"] = counts.get("FEASIBILITY_CHANGE", 0) + 1
    return counts
