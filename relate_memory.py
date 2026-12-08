"""
Relate memory layer — optional, local-only, zero-server.
Stores previous AI guidance so Claude can reason about continuity.
Falls back silently if Relate is unavailable or the DB file is corrupted.
"""

from __future__ import annotations
import os
from datetime import datetime
from pathlib import Path

_RELATE_AVAILABLE = False
_conn = None

# Persist to a local file alongside the app so guidance survives restarts.
_DB_PATH = str(Path(__file__).parent / "lifeweave_memory.rl")


def _get_conn():
    global _conn, _RELATE_AVAILABLE
    if _conn is not None:
        return _conn
    try:
        import relate
        _conn = relate.connect(_DB_PATH)
        _conn.execute("""
            CREATE INDEX guidance_ts IF NOT EXISTS
            FOR (g:Guidance) ON (g.ts)
        """)
        _RELATE_AVAILABLE = True
        return _conn
    except Exception:
        return None


def save_guidance(guidance_type: str, content: str) -> bool:
    """
    Persist a guidance output to the local Relate graph.
    guidance_type: 'roadmap' | 'daily' | 'impact'
    Returns True on success, False on any failure.
    """
    conn = _get_conn()
    if conn is None:
        return False
    try:
        conn.execute(
            "CREATE (:Guidance {type: $type, content: $content, date: $date, ts: $ts})",
            {
                "type": guidance_type,
                "content": content[:4000],  # cap stored size
                "date": datetime.now().strftime("%Y-%m-%d"),
                "ts": int(datetime.now().timestamp()),
            },
        )
        return True
    except Exception:
        return False


def get_recent_guidance(guidance_type: str, n: int = 2) -> list[dict]:
    """
    Retrieve the n most recent guidance outputs of a given type.
    Returns a list of dicts with keys: type, content, date.
    Returns [] on any failure.
    """
    conn = _get_conn()
    if conn is None:
        return []
    try:
        cur = conn.execute(
            """
            MATCH (g:Guidance {type: $type})
            RETURN g.content AS content, g.date AS date
            ORDER BY g.ts DESC
            LIMIT $n
            """,
            {"type": guidance_type, "n": n},
        )
        return [{"content": row["content"], "date": row["date"]} for row in cur]
    except Exception:
        return []


def is_available() -> bool:
    return _get_conn() is not None


def guidance_count() -> int:
    conn = _get_conn()
    if conn is None:
        return 0
    try:
        cur = conn.execute("MATCH (g:Guidance) RETURN count(g) AS cnt")
        return list(cur)[0]["cnt"]
    except Exception:
        return 0
