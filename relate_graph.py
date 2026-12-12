"""
relate_graph.py — Primary Relate graph engine for LifeWeave Research Mode.

Models knowledge atoms (KAtom) and source documents (Source).
Provides multi-hop impact traversal using Relate's native Cypher.
All graph logic is deterministic — no LLM used for path finding.

Node labels:
  KAtom  — a discrete unit of knowledge (Fact, Idea, Project, Constraint,
            Decision, Resource)
  Source — a raw source document that produced knowledge atoms

Relationship types between KAtom nodes:
  BLOCKS       — a prevents b from progressing
  ENABLES      — a makes b achievable / resolves b's constraint
  CONTRADICTS  — a is factually inconsistent with b
  DEPENDS_ON   — a requires b to be true/active first
  RELATED_TO   — semantic connection without hard dependency
  SUPERSEDES   — a replaces b (new knowledge overrides old)

Provenance relationship:
  Source -[:MENTIONS]-> KAtom

Connection model: connect-per-query.
Each public function opens a fresh Relate connection, executes its query,
and closes the connection before returning.  A threading.Lock() serialises
concurrent access, satisfying Relate's exclusive-file-lock requirement
without any thread-affinity bookkeeping.
"""

from __future__ import annotations
from pathlib import Path
from datetime import datetime
from typing import Optional
import threading
from contextlib import contextmanager

_DB_FILE = str(Path(__file__).parent / "lifeweave_research.rl")
_lock = threading.Lock()          # serialise concurrent DB access
_schema_done: set[str] = set()   # track which DB files have been initialised

# Test-injection hook.  Set to an open Relate connection in unit tests to
# bypass the per-query connect/close cycle.  Production code never sets this.
_conn = None


REL_TYPES = frozenset(
    {"BLOCKS", "ENABLES", "CONTRADICTS", "DEPENDS_ON", "RELATED_TO", "SUPERSEDES"}
)
KATOM_TYPES   = frozenset({"Fact", "Idea", "Project", "Constraint", "Decision", "Resource"})
KATOM_STATUSES = frozenset({"active", "dormant", "resolved", "infeasible", "feasible", "obsolete"})


# ── Connection context manager ─────────────────────────────────────────────────

@contextmanager
def _db():
    """
    Open a Relate connection in the current thread, yield it, close it.

    If the test-injection hook ``_conn`` is set, that connection is yielded
    directly (no open/close — the test manages its lifetime).

    Otherwise, the threading.Lock is held for the full duration so that:
    - Only one thread holds an open connection at a time (Relate exclusive lock).
    - The connection is always closed by the thread that opened it
      (Relate thread-affinity constraint).

    Yields None if the connection cannot be opened.
    """
    global _schema_done
    # Test-injection bypass
    if _conn is not None:
        yield _conn
        return

    import relate as _r
    conn = None
    with _lock:
        try:
            conn = _r.connect(_DB_FILE)
            if _DB_FILE not in _schema_done:
                _init_schema(conn)
                _schema_done.add(_DB_FILE)
        except Exception:
            conn = None
        try:
            yield conn
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass


def is_available() -> bool:
    """Return True if the Relate database file is accessible."""
    with _db() as conn:
        return conn is not None


def _init_schema(conn) -> None:
    for stmt in [
        "CREATE INDEX katom_id IF NOT EXISTS FOR (k:KAtom) ON (k.id)",
        "CREATE INDEX katom_type IF NOT EXISTS FOR (k:KAtom) ON (k.type)",
        "CREATE INDEX katom_status IF NOT EXISTS FOR (k:KAtom) ON (k.status)",
        "CREATE INDEX source_id IF NOT EXISTS FOR (s:Source) ON (s.id)",
    ]:
        try:
            conn.execute(stmt)
        except Exception:
            pass


# ── Write operations ──────────────────────────────────────────────────────────

def add_katom(
    id: str,
    type_: str,
    name: str,
    content: str,
    status: str = "active",
    domain: str = "general",
    confidence: float = 1.0,
    source_id: str = "",
    is_inferred: bool = False,
    created_at: Optional[int] = None,
) -> bool:
    """
    Idempotent upsert of a knowledge atom.
    Uses MERGE on id — safe to call multiple times.
    """
    now = created_at or int(datetime.now().timestamp())
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute(
                """
                MERGE (k:KAtom {id: $id})
                SET k.type        = $type,
                    k.name        = $name,
                    k.content     = $content,
                    k.status      = $status,
                    k.domain      = $domain,
                    k.confidence  = $confidence,
                    k.source_id   = $source_id,
                    k.is_inferred = $is_inferred,
                    k.created_at  = $now
                """,
                {
                    "id": id, "type": type_, "name": name,
                    "content": content[:3000], "status": status,
                    "domain": domain, "confidence": confidence,
                    "source_id": source_id, "is_inferred": is_inferred,
                    "now": now,
                },
            )
            return True
        except Exception:
            return False


def add_source(id: str, type_: str, title: str, date_str: str, content: str) -> bool:
    """Idempotent upsert of a source document."""
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute(
                """
                MERGE (s:Source {id: $id})
                SET s.type = $type, s.title = $title, s.date = $date,
                    s.content = $content, s.ingested_at = $now
                """,
                {
                    "id": id, "type": type_, "title": title,
                    "date": date_str, "content": content[:2000],
                    "now": int(datetime.now().timestamp()),
                },
            )
            return True
        except Exception:
            return False


def add_relationship(
    from_id: str,
    to_id: str,
    rel_type: str,
    description: str = "",
    confidence: float = 1.0,
    is_inferred: bool = False,
) -> bool:
    """
    Add a typed directed relationship between two KAtom nodes.
    Idempotent via MERGE on the relationship.
    Returns False if rel_type is not in REL_TYPES.
    """
    if rel_type not in REL_TYPES:
        return False
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute(
                f"""
                MATCH (a:KAtom {{id: $from_id}}), (b:KAtom {{id: $to_id}})
                MERGE (a)-[r:{rel_type}]->(b)
                SET r.description = $desc,
                    r.confidence  = $conf,
                    r.is_inferred = $inf
                """,
                {
                    "from_id": from_id, "to_id": to_id,
                    "desc": description, "conf": confidence, "inf": is_inferred,
                },
            )
            return True
        except Exception:
            return False


def add_source_mention(source_id: str, katom_id: str) -> bool:
    """Create (Source)-[:MENTIONS]->(KAtom) provenance edge."""
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute(
                """
                MATCH (s:Source {id: $sid}), (k:KAtom {id: $kid})
                MERGE (s)-[:MENTIONS]->(k)
                """,
                {"sid": source_id, "kid": katom_id},
            )
            return True
        except Exception:
            return False


def update_katom_status(id: str, new_status: str) -> bool:
    """Update the lifecycle status of a knowledge atom."""
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute(
                "MATCH (k:KAtom {id: $id}) SET k.status = $status",
                {"id": id, "status": new_status},
            )
            return True
        except Exception:
            return False


# ── Read operations ───────────────────────────────────────────────────────────

def get_katom(id: str) -> Optional[dict]:
    with _db() as conn:
        if conn is None:
            return None
        try:
            cur = conn.execute(
                """
                MATCH (k:KAtom {id: $id})
                RETURN k.id AS id, k.type AS type, k.name AS name,
                       k.content AS content, k.status AS status,
                       k.domain AS domain, k.confidence AS confidence,
                       k.source_id AS source_id, k.is_inferred AS is_inferred,
                       k.created_at AS created_at
                """,
                {"id": id},
            )
            rows = list(cur)
            return dict(rows[0]) if rows else None
        except Exception:
            return None


def get_all_katoms() -> list[dict]:
    with _db() as conn:
        if conn is None:
            return []
        try:
            cur = conn.execute(
                """
                MATCH (k:KAtom)
                RETURN k.id AS id, k.type AS type, k.name AS name,
                       k.content AS content, k.status AS status,
                       k.domain AS domain, k.confidence AS confidence,
                       k.source_id AS source_id, k.is_inferred AS is_inferred,
                       k.created_at AS created_at
                ORDER BY k.created_at
                """
            )
            return [dict(row) for row in cur]
        except Exception:
            return []


def get_all_relationships() -> list[dict]:
    with _db() as conn:
        if conn is None:
            return []
        try:
            cur = conn.execute(
                """
                MATCH (a:KAtom)-[r]->(b:KAtom)
                RETURN a.id AS from_id, a.name AS from_name, a.type AS from_type,
                       type(r) AS rel_type, r.description AS description,
                       r.confidence AS confidence, r.is_inferred AS is_inferred,
                       b.id AS to_id, b.name AS to_name, b.type AS to_type,
                       b.status AS to_status
                """
            )
            return [dict(row) for row in cur]
        except Exception:
            return []


def get_source_for_katom(katom_id: str) -> Optional[dict]:
    """Return the source that produced this katom (via MENTIONS)."""
    with _db() as conn:
        if conn is None:
            return None
        try:
            cur = conn.execute(
                """
                MATCH (s:Source)-[:MENTIONS]->(k:KAtom {id: $id})
                RETURN s.id AS id, s.title AS title, s.type AS type,
                       s.date AS date, s.content AS content
                LIMIT 1
                """,
                {"id": katom_id},
            )
            rows = list(cur)
            return dict(rows[0]) if rows else None
        except Exception:
            return None


def get_katom_count() -> int:
    with _db() as conn:
        if conn is None:
            return 0
        try:
            cur = conn.execute("MATCH (k:KAtom) RETURN count(k) AS cnt")
            return list(cur)[0]["cnt"]
        except Exception:
            return 0


def get_source_count() -> int:
    with _db() as conn:
        if conn is None:
            return 0
        try:
            cur = conn.execute("MATCH (s:Source) RETURN count(s) AS cnt")
            return list(cur)[0]["cnt"]
        except Exception:
            return 0


def is_seeded() -> bool:
    return get_katom_count() > 0


def get_all_sources() -> list[dict]:
    """Return all Source nodes ordered by date."""
    with _db() as conn:
        if conn is None:
            return []
        try:
            cur = conn.execute(
                "MATCH (s:Source) "
                "RETURN s.id AS id, s.type AS type, s.title AS title, "
                "s.date AS date, s.content AS content "
                "ORDER BY s.date"
            )
            return [dict(row) for row in cur]
        except Exception:
            return []


def delete_katom(id: str) -> bool:
    """Delete a KAtom and all its relationships."""
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute("MATCH (k:KAtom {id: $id}) DETACH DELETE k", {"id": id})
            return True
        except Exception:
            return False


def delete_source(id: str) -> bool:
    """Delete a Source node and all its relationships."""
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute("MATCH (s:Source {id: $id}) DETACH DELETE s", {"id": id})
            return True
        except Exception:
            return False


def clear_research_graph() -> bool:
    with _db() as conn:
        if conn is None:
            return False
        try:
            conn.execute("MATCH (n:KAtom) DETACH DELETE n")
            conn.execute("MATCH (n:Source) DETACH DELETE n")
            return True
        except Exception:
            return False


# ── Multi-hop traversal ───────────────────────────────────────────────────────

def find_impact_paths(start_id: str, max_hops: int = 3) -> list[dict]:
    """
    Return all KAtom nodes reachable from start_id within max_hops,
    with the full evidence path for each.

    Uses Relate's native variable-length Cypher pattern [*1..N].
    Path nodes and relationships are inspected for type and properties.

    Returns list of dicts:
      end_id, end_name, end_type, end_status, end_domain,
      path_steps: list of {from_name, from_id, rel, to_name, to_id},
      hops: int
    """
    with _db() as conn:
        if conn is None:
            return []
        try:
            cur = conn.execute(
                f"""
                MATCH p=(a:KAtom {{id: $id}})-[*1..{max_hops}]->(b:KAtom)
                RETURN nodes(p) AS ns, relationships(p) AS rs,
                       b.id AS end_id, b.name AS end_name,
                       b.type AS end_type, b.status AS end_status,
                       b.domain AS end_domain, b.content AS end_content
                """,
                {"id": start_id},
            )
            results = []
            seen = set()  # deduplicate by (end_id, path signature)
            for row in cur:
                ns = row["ns"]
                rs_rel = row["rs"]
                steps = []
                for i, r in enumerate(rs_rel):
                    fn = ns[i].properties
                    tn = ns[i + 1].properties
                    steps.append(
                        {
                            "from_name": fn.get("name", fn.get("id", "?")),
                            "from_id":   fn.get("id", ""),
                            "from_type": fn.get("type", ""),
                            "rel":       r.type,
                            "to_name":   tn.get("name", tn.get("id", "?")),
                            "to_id":     tn.get("id", ""),
                            "to_type":   tn.get("type", ""),
                        }
                    )
                sig = (row["end_id"], tuple(s["rel"] for s in steps))
                if sig in seen:
                    continue
                seen.add(sig)
                results.append(
                    {
                        "end_id":      row["end_id"],
                        "end_name":    row["end_name"],
                        "end_type":    row["end_type"],
                        "end_status":  row["end_status"],
                        "end_domain":  row["end_domain"],
                        "end_content": row["end_content"],
                        "path_steps":  steps,
                        "hops":        len(rs_rel),
                    }
                )
            return results
        except Exception:
            return []


def find_blockers_of(katom_id: str) -> list[dict]:
    """Return all KAtom nodes that directly BLOCK the given katom (1-hop)."""
    with _db() as conn:
        if conn is None:
            return []
        try:
            cur = conn.execute(
                """
                MATCH (blocker:KAtom)-[:BLOCKS]->(target:KAtom {id: $id})
                RETURN blocker.id AS id, blocker.name AS name,
                       blocker.status AS status, blocker.type AS type
                """,
                {"id": katom_id},
            )
            return [dict(r) for r in cur]
        except Exception:
            return []


def get_graph_snapshot() -> dict:
    """Return atoms + relationships for visualization."""
    return {
        "atoms":     get_all_katoms(),
        "relations": get_all_relationships(),
    }
