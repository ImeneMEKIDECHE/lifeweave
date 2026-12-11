"""
app_lifeweave.py — LifeWeave main application.

Turns accumulated knowledge into human possibilities.
Connects fragmented experiences, ambitions, capabilities and discoveries
to reveal opportunities that were previously invisible.

Entry point for the Relate hackathon submission.
Runs entirely without an API key (LLM narrative synthesis is optional).

Run:
    streamlit run app_lifeweave.py --server.port 8501
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ── Redirect to Nora's DB before any relate_graph operations ─────────────────
# Each Streamlit session runs in its own thread. relate_graph connections are
# thread-affine; get_conn() handles reconnection when the thread changes.
_NORA_DB = str(Path(__file__).parent / "lifeweave_nora.rl")

import relate_graph as rg  # noqa: E402

if rg._DB_FILE != _NORA_DB:
    if rg._conn is not None:
        try:
            rg._conn.close()
        except Exception:
            pass
    rg._conn = None
    rg._conn_thread_id = None
    rg._DB_FILE = _NORA_DB

import streamlit as st  # noqa: E402
import impact_engine as ie  # noqa: E402
import demo_nora as demo  # noqa: E402
import llm_research as llm_r  # noqa: E402
from datetime import datetime  # noqa: E402

IS_PUBLIC = os.getenv("LIFEWEAVE_PUBLIC", "0") == "1"

st.set_page_config(
    page_title="lifeweave",
    page_icon=None,
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Design system ─────────────────────────────────────────────────────────────
# Palette: deep forest, muted sage, warm sand, pale sage, warm ivory.
# Editorial, organic, timeless. No emojis. No neon. No dark backgrounds.

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Inter:wght@300;400;500&display=swap');

:root {
    --forest: #263D35;
    --sage:   #829381;
    --sand:   #C1A080;
    --pale:   #E4E6DD;
    --ivory:  #F5F3EE;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

h1, h2, h3 {
    font-family: 'Lora', serif !important;
    color: #263D35 !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, .stDeployButton, [data-testid="stToolbar"] {
    visibility: hidden !important;
}
[data-testid="stSidebar"] { display: none !important; }

/* Narrow editorial column */
.block-container {
    max-width: 760px !important;
    padding-top: 2.5rem !important;
    padding-bottom: 4rem !important;
}

/* Brand header */
.lw-brand {
    font-family: 'Lora', serif;
    font-size: 0.85rem;
    font-weight: 600;
    color: #829381;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}
.lw-headline {
    font-family: 'Lora', serif;
    font-size: 1.5rem;
    font-weight: 400;
    font-style: italic;
    color: #263D35;
    line-height: 1.45;
    margin: 0;
    padding-bottom: 1.75rem;
    border-bottom: 1px solid #E4E6DD;
}

/* Section labels */
.lw-label {
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #829381;
    margin: 2.25rem 0 0.9rem 0;
}

/* Stats row */
.lw-stats {
    display: flex;
    gap: 0;
    border: 1px solid #E4E6DD;
    border-radius: 4px;
    overflow: hidden;
    margin: 1.5rem 0;
}
.lw-stat {
    flex: 1;
    padding: 1.1rem 1.25rem;
    text-align: center;
    border-right: 1px solid #E4E6DD;
    background: white;
}
.lw-stat:last-child { border-right: none; }
.lw-stat-num {
    font-family: 'Lora', serif;
    font-size: 2rem;
    color: #263D35;
    line-height: 1;
}
.lw-stat-lbl {
    font-size: 0.7rem;
    color: #829381;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 0.3rem;
}

/* Discovery banner */
.lw-banner {
    background: #263D35;
    border-radius: 5px;
    padding: 1.5rem 1.75rem;
    margin: 1.75rem 0;
}
.lw-banner-label {
    font-size: 0.65rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #C1A080;
    margin-bottom: 0.5rem;
}
.lw-banner-title {
    font-family: 'Lora', serif;
    font-size: 1.05rem;
    color: #F5F3EE;
    margin-bottom: 0.6rem;
}
.lw-banner-body {
    font-size: 0.85rem;
    color: #E4E6DD;
    line-height: 1.65;
}

/* Impact cards */
.lw-card {
    border: 1px solid #E4E6DD;
    border-left: 3px solid #C1A080;
    border-radius: 4px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 0.9rem;
    background: white;
}
.lw-card-title {
    font-family: 'Lora', serif;
    font-size: 1rem;
    font-weight: 600;
    color: #263D35;
    margin-bottom: 0.3rem;
}
.lw-card-meta {
    font-size: 0.75rem;
    color: #829381;
    margin-bottom: 0.65rem;
}
.lw-card-body {
    font-size: 0.875rem;
    color: #263D35;
    line-height: 1.65;
    margin-bottom: 0.6rem;
}
.lw-card-remainder {
    font-size: 0.8rem;
    color: #829381;
    margin-top: 0.5rem;
}

/* Evidence path */
.lw-path {
    font-family: monospace;
    font-size: 0.78rem;
    color: #829381;
    background: #F5F3EE;
    border: 1px solid #E4E6DD;
    border-radius: 3px;
    padding: 0.5rem 0.75rem;
    margin-top: 0.6rem;
    line-height: 1.5;
}

/* Status pills */
.lw-pill {
    display: inline-block;
    font-size: 0.65rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 2px 9px;
    border-radius: 20px;
    margin-left: 0.6rem;
    vertical-align: middle;
}
.lw-pill-feasible  { background: #E8F5E9; color: #2E7D32; }
.lw-pill-partial   { background: #FFF8E1; color: #F57F17; }
.lw-pill-resolved  { background: #EDE7F6; color: #4527A0; }
.lw-pill-contra    { background: #FBE9E7; color: #BF360C; }
.lw-pill-dormant   { background: #ECEFF1; color: #546E7A; }

/* Action items */
.lw-action {
    padding: 1rem 1.25rem;
    border: 1px solid #E4E6DD;
    border-radius: 4px;
    margin-bottom: 0.75rem;
    background: white;
}
.lw-action-title {
    font-weight: 500;
    color: #263D35;
    margin-bottom: 0.3rem;
    font-size: 0.9rem;
}
.lw-action-body {
    font-size: 0.82rem;
    color: #829381;
    line-height: 1.6;
}

/* Timeline */
.lw-timeline-item {
    border-left: 2px solid #E4E6DD;
    padding: 0 0 1.5rem 1.5rem;
    position: relative;
}
.lw-timeline-item::before {
    content: '';
    width: 8px; height: 8px;
    background: #C1A080;
    border-radius: 50%;
    position: absolute;
    left: -5px; top: 4px;
}
.lw-timeline-date {
    font-size: 0.7rem;
    color: #829381;
    font-weight: 500;
    letter-spacing: 0.06em;
    margin-bottom: 0.25rem;
}
.lw-timeline-title {
    font-size: 0.88rem;
    font-weight: 500;
    color: #263D35;
    margin-bottom: 0.3rem;
}
.lw-timeline-excerpt {
    font-size: 0.8rem;
    color: #829381;
    line-height: 1.55;
}

/* Atom list */
.lw-atom-row {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    padding: 0.6rem 0;
    border-bottom: 1px solid #E4E6DD;
}
.lw-atom-name { font-size: 0.85rem; font-weight: 500; color: #263D35; }
.lw-atom-desc { font-size: 0.78rem; color: #829381; margin-top: 0.1rem; line-height: 1.45; }

/* Notice */
.lw-notice {
    font-size: 0.78rem;
    color: #829381;
    border-left: 2px solid #E4E6DD;
    padding: 0.5rem 0.75rem;
    margin: 1.25rem 0;
    line-height: 1.6;
}

/* Tab override */
.stTabs [data-baseweb="tab-list"] {
    gap: 0 !important;
    border-bottom: 1px solid #E4E6DD !important;
    background: transparent !important;
}
.stTabs [data-baseweb="tab"] {
    color: #829381 !important;
    font-size: 0.8rem !important;
    padding: 0.6rem 1.1rem !important;
    border-radius: 0 !important;
    background: transparent !important;
}
[data-baseweb="tab"][aria-selected="true"] {
    color: #263D35 !important;
    border-bottom: 2px solid #C1A080 !important;
    font-weight: 500 !important;
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

TYPE_LABEL = {
    "Project":    "Project",
    "Constraint": "Constraint",
    "Resource":   "Resource",
    "Decision":   "Decision",
    "Fact":       "Fact",
    "Idea":       "Idea",
}

STATUS_PILL = {
    "feasible":          ("lw-pill-feasible",  "Fully actionable"),
    "partially-feasible":("lw-pill-partial",   "Partially possible"),
    "resolved":          ("lw-pill-resolved",  "Resolved"),
    "potentially-obsolete": ("lw-pill-contra", "Contradicted"),
    "active":            ("lw-pill-dormant",   "Active"),
    "dormant":           ("lw-pill-dormant",   "Dormant"),
}


def _pill(status: str) -> str:
    cls, label = STATUS_PILL.get(status, ("lw-pill-dormant", status))
    return f'<span class="lw-pill {cls}">{label}</span>'


def _path_html(impact) -> str:
    """Render evidence path as inline chain."""
    if not impact.path_steps:
        return f"{impact.trigger_name} → {impact.affected_name}"
    parts = [impact.path_steps[0]["from_name"]]
    for step in impact.path_steps:
        rel_colors = {
            "ENABLES":    "#2E7D32",
            "BLOCKS":     "#C62828",
            "CONTRADICTS":"#BF360C",
            "RELATED_TO": "#829381",
        }
        c = rel_colors.get(step["rel"], "#829381")
        parts.append(
            f' <span style="color:{c}">→[{step["rel"]}]→</span> {step["to_name"]}'
        )
    return "".join(parts)


def _get_or_compute_impacts():
    """Return cached impacts or recompute from graph if discovery already ingested."""
    if "nora_impacts" in st.session_state:
        return st.session_state["nora_impacts"]
    if demo.is_discovery_ingested():
        impacts = ie.analyze_impact(["T002", "T001"])
        st.session_state["nora_impacts"] = impacts
        return impacts
    return None


def _leverage_points(impacts):
    """Find active Resources that ENABLE feasibility-changed projects."""
    affected_ids = {
        r.affected_id for r in impacts
        if r.impact_type == "FEASIBILITY_CHANGE"
    }
    rels = rg.get_all_relationships()
    seen = set()
    result = []
    for rel in rels:
        if (
            rel["rel_type"] == "ENABLES"
            and rel["to_id"] in affected_ids
            and rel["from_id"] not in seen
        ):
            atom = rg.get_katom(rel["from_id"])
            if atom and atom["type"] == "Resource" and atom["status"] == "active":
                seen.add(rel["from_id"])
                target = rg.get_katom(rel["to_id"])
                result.append({"resource": atom, "target_name": target["name"] if target else rel["to_id"]})
    return result


# ── Initialise ────────────────────────────────────────────────────────────────

def init():
    if not rg.is_available():
        st.error("Could not connect to Relate database.")
        st.stop()
    if not rg.is_seeded():
        with st.spinner("Loading context..."):
            demo.seed_research_graph()


# ── Header ────────────────────────────────────────────────────────────────────

def _header():
    st.markdown(
        '<div class="lw-brand">lifeweave</div>'
        '<div class="lw-headline">'
        "What becomes possible when everything you know comes together?"
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="lw-notice">'
        "<b>Fictional scenario.</b> All people, projects, organisations and situations in "
        "this demonstration are entirely invented. The graph connections are found by "
        "deterministic Relate traversal — not language model inference."
        "</div>",
        unsafe_allow_html=True,
    )


# ── Tab 1: Discover ───────────────────────────────────────────────────────────

def tab_discover():
    impacts = _get_or_compute_impacts()

    if impacts is None:
        _discover_pre()
    else:
        _discover_post(impacts)


def _discover_pre():
    katoms     = rg.get_all_katoms()
    dormant    = [a for a in katoms if a["status"] == "dormant"]
    active_c   = [a for a in katoms if a["type"] == "Constraint" and a["status"] == "active"]

    st.markdown(
        f"""
        <div class="lw-stats">
          <div class="lw-stat">
            <div class="lw-stat-num">{len(katoms)}</div>
            <div class="lw-stat-lbl">Things recorded</div>
          </div>
          <div class="lw-stat">
            <div class="lw-stat-num">{len(dormant)}</div>
            <div class="lw-stat-lbl">Dormant ideas</div>
          </div>
          <div class="lw-stat">
            <div class="lw-stat-num">{len(active_c)}</div>
            <div class="lw-stat-lbl">Active constraints</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="lw-banner">
          <div class="lw-banner-label">Today's discovery</div>
          <div class="lw-banner-title">New tools may change what was previously impossible</div>
          <div class="lw-banner-body">
            Voice AI platforms and rapid application development tools have become
            accessible without specialist technical expertise. Before you read this,
            things in your context were blocked by those exact barriers.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_btn, col_note = st.columns([2, 3])
    with col_btn:
        if st.button("See what changed", type="primary", use_container_width=True):
            with st.spinner("Tracing connections through your context..."):
                result  = demo.ingest_new_discovery()
                impacts = ie.analyze_impact(result["new_katom_ids"])
                ie.apply_status_updates(impacts)
                st.session_state["nora_impacts"] = impacts
            st.rerun()
    with col_note:
        st.caption(
            "No API key required. Connections are found by graph traversal "
            "through your Relate knowledge base, not by language model inference."
        )


def _discover_post(impacts):
    fc = [r for r in impacts if r.impact_type == "FEASIBILITY_CHANGE"]
    cr = [r for r in impacts if r.impact_type == "CONSTRAINT_RESOLVED"]
    ct = [r for r in impacts if r.impact_type == "CONTRADICTION"]

    # Summary line
    n_changed = len(fc)
    st.markdown(
        f'<p class="lw-label">'
        f"{'One thing' if n_changed == 1 else f'{n_changed} things'} changed"
        f"</p>",
        unsafe_allow_html=True,
    )

    # Feasibility changes — most compelling first (feasible before partial)
    fc_sorted = sorted(fc, key=lambda r: 0 if r.after_status == "feasible" else 1)

    st.markdown('<p class="lw-label">What became possible</p>', unsafe_allow_html=True)
    for r in fc_sorted:
        pill = _pill(r.after_status)
        remainder = ""
        if r.remaining_constraints:
            names = ", ".join(r.remaining_constraints)
            remainder = (
                f'<div class="lw-card-remainder">'
                f"Still blocked by: {names}"
                f"</div>"
            )
        st.markdown(
            f"""
            <div class="lw-card">
              <div class="lw-card-title">{r.affected_name}{pill}</div>
              <div class="lw-card-meta">
                Was {r.before_status} &nbsp;·&nbsp;
                {r.hop_count()} steps of reasoning &nbsp;·&nbsp;
                {int(r.confidence * 100)}% confidence
              </div>
              <div class="lw-card-body">{r.description}</div>
              <div class="lw-path">{_path_html(r)}</div>
              {remainder}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Barriers removed
    if cr:
        st.markdown('<p class="lw-label">Barriers removed</p>', unsafe_allow_html=True)
        for r in cr:
            pill = _pill("resolved")
            src_note = f" &nbsp;·&nbsp; from: {r.evidence_source}" if r.evidence_source else ""
            st.markdown(
                f"""
                <div class="lw-card">
                  <div class="lw-card-title">{r.affected_name}{pill}</div>
                  <div class="lw-card-meta">
                    This constraint was blocking downstream work since it was first recorded{src_note}.
                  </div>
                  <div class="lw-path">{_path_html(r)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Contradictions
    if ct:
        st.markdown('<p class="lw-label">Assumptions reconsidered</p>', unsafe_allow_html=True)
        for r in ct:
            pill = _pill("potentially-obsolete")
            st.markdown(
                f"""
                <div class="lw-card">
                  <div class="lw-card-title">{r.affected_name}{pill}</div>
                  <div class="lw-card-meta">
                    This assumption was recorded in your context. Today's discovery contradicts it.
                  </div>
                  <div class="lw-path">{_path_html(r)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Where to focus
    st.markdown('<p class="lw-label">Where to focus</p>', unsafe_allow_html=True)
    _render_actions(impacts)

    # LLM narrative (optional, requires API key)
    st.markdown('<p class="lw-label">Narrative synthesis (optional)</p>', unsafe_allow_html=True)
    has_key = bool(os.getenv("ANTHROPIC_API_KEY", ""))
    if not has_key:
        st.caption(
            "Set ANTHROPIC_API_KEY to generate a plain-language briefing from these findings. "
            "All impact cards above are computed without it."
        )
    elif "nora_narrative" in st.session_state:
        st.markdown(st.session_state["nora_narrative"])
    else:
        if st.button("Generate narrative (Claude)"):
            with st.spinner("Synthesising..."):
                st.session_state["nora_narrative"] = llm_r.synthesise_impact_narrative(
                    impacts, "December 2026 — Discovery note"
                )
            st.rerun()


def _render_actions(impacts):
    leverage = _leverage_points(impacts)

    # Resources that enable feasibility-changed projects
    seen_resource = set()
    for item in leverage:
        r = item["resource"]
        if r["id"] in seen_resource:
            continue
        seen_resource.add(r["id"])
        st.markdown(
            f"""
            <div class="lw-action">
              <div class="lw-action-title">{r['name']}</div>
              <div class="lw-action-body">{r['content'][:220]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Shared constraint note (C003 blocks multiple projects)
    shared_blockers: dict = {}
    for r in impacts:
        if r.impact_type == "FEASIBILITY_CHANGE":
            for c in r.remaining_constraints:
                shared_blockers[c] = shared_blockers.get(c, 0) + 1
    shared = [name for name, cnt in shared_blockers.items() if cnt > 1]

    if shared:
        st.markdown(
            f"""
            <div class="lw-action">
              <div class="lw-action-title">The smallest next step</div>
              <div class="lw-action-body">
                <em>{shared[0]}</em> limits all partially-possible projects equally.
                That constraint does not need to be solved to begin.
                One session is enough to build a voice prototype and test whether the
                idea holds — before making any commitment.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ── Tab 2: My Context ─────────────────────────────────────────────────────────

def tab_context():
    st.markdown("### Context")
    st.markdown(
        "Everything recorded across four years — sources, extracted knowledge, "
        "connections."
    )

    # Source timeline
    st.markdown('<p class="lw-label">Source timeline</p>', unsafe_allow_html=True)

    snap    = rg.get_graph_snapshot()
    katoms  = snap["atoms"]
    all_src = []

    conn = rg.get_conn()
    if conn:
        try:
            cur = conn.execute(
                "MATCH (s:Source) RETURN s.id AS id, s.type AS type, "
                "s.title AS title, s.date AS date, s.content AS content "
                "ORDER BY s.date"
            )
            all_src = [dict(r) for r in cur]
        except Exception:
            pass

    if all_src:
        for src in all_src:
            # Find atoms from this source
            src_atoms = [a for a in katoms if a.get("source_id") == src["id"]]
            atom_names = ", ".join(a["name"] for a in src_atoms[:4])
            if len(src_atoms) > 4:
                atom_names += f" +{len(src_atoms)-4} more"

            st.markdown(
                f"""
                <div class="lw-timeline-item">
                  <div class="lw-timeline-date">{src.get('date', '')} &nbsp;·&nbsp; {src.get('type','')}</div>
                  <div class="lw-timeline-title">{src.get('title','')}</div>
                  <div class="lw-timeline-excerpt">{src.get('content','')[:240]}…</div>
                  {'<div style="font-size:0.72rem;color:#C1A080;margin-top:0.3rem">Extracted: ' + atom_names + '</div>' if atom_names else ''}
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Knowledge atoms by type
    st.markdown('<p class="lw-label">Knowledge atoms</p>', unsafe_allow_html=True)

    type_order = ["Project", "Idea", "Constraint", "Resource", "Decision", "Fact"]
    type_icons = {
        "Project":    "Project",
        "Idea":       "Idea",
        "Constraint": "Constraint",
        "Resource":   "Resource",
        "Decision":   "Decision",
        "Fact":       "Fact",
    }
    grouped: dict = {}
    for a in katoms:
        grouped.setdefault(a["type"], []).append(a)

    for t in type_order:
        items = grouped.get(t, [])
        if not items:
            continue
        with st.expander(f"{type_icons[t]}s — {len(items)}"):
            for a in items:
                pill_cls, pill_lbl = STATUS_PILL.get(a["status"], ("lw-pill-dormant", a["status"]))
                st.markdown(
                    f"""
                    <div class="lw-atom-row">
                      <div style="flex:1">
                        <div class="lw-atom-name">
                          {a['name']}
                          <span class="lw-pill {pill_cls}" style="font-size:0.6rem">{pill_lbl}</span>
                        </div>
                        <div class="lw-atom-desc">{a['content'][:180]}…</div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# ── Tab 3: Explore ────────────────────────────────────────────────────────────

def tab_explore():
    st.markdown("### Explore")

    impacts = _get_or_compute_impacts()

    if not impacts:
        st.info(
            "No impact analysis yet. Go to Discover and load today's discovery "
            "to see evidence paths."
        )
        return

    fc = [r for r in impacts if r.impact_type == "FEASIBILITY_CHANGE"]

    # Evidence path explorer
    st.markdown('<p class="lw-label">Evidence paths</p>', unsafe_allow_html=True)
    st.caption(
        "Each path is a chain of typed graph relationships found by Relate traversal. "
        "Nodes and relationships are explicitly stored — not inferred by a language model."
    )

    names = [r.affected_name for r in fc]
    if names:
        sel = st.selectbox("Select a project or idea", names, key="explore_sel")
        chosen = next((r for r in fc if r.affected_name == sel), None)
        if chosen:
            pill_cls, pill_lbl = STATUS_PILL.get(chosen.after_status, ("lw-pill-dormant", chosen.after_status))
            st.markdown(
                f"""
                <div class="lw-card">
                  <div class="lw-card-title">
                    {chosen.affected_name}
                    <span class="lw-pill {pill_cls}">{pill_lbl}</span>
                  </div>
                  <div class="lw-card-meta">
                    Before: {chosen.before_status} &nbsp;·&nbsp;
                    After: {chosen.after_status} &nbsp;·&nbsp;
                    Triggered by: {chosen.trigger_name}
                  </div>
                  <div class="lw-card-body">{chosen.description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Step-by-step path
            st.markdown('<p class="lw-label">Step-by-step evidence</p>', unsafe_allow_html=True)
            if chosen.path_steps:
                for i, step in enumerate(chosen.path_steps, 1):
                    rel_desc = {
                        "ENABLES":    "makes the following possible",
                        "BLOCKS":     "was blocking",
                        "CONTRADICTS":"contradicts",
                        "RELATED_TO": "is connected to",
                    }.get(step["rel"], step["rel"])
                    st.markdown(
                        f"**Hop {i}:** `{step['from_name']}` *{rel_desc}* `{step['to_name']}`"
                    )
            else:
                st.markdown(f"Direct: `{chosen.trigger_name}` enables `{chosen.affected_name}`")

            # Remaining constraints
            if chosen.remaining_constraints:
                st.markdown('<p class="lw-label">Remaining constraints</p>', unsafe_allow_html=True)
                for c in chosen.remaining_constraints:
                    st.markdown(
                        f"""
                        <div class="lw-action">
                          <div class="lw-action-title">{c}</div>
                          <div class="lw-action-body">
                            This constraint is still active in the graph. Addressing it would
                            change the feasibility assessment for this project.
                          </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.success(
                    "No remaining constraints found in the graph for this project. "
                    "Note: the graph model may be incomplete — this does not imply "
                    "global feasibility."
                )

            # Resources connected to this project
            st.markdown('<p class="lw-label">Connected resources</p>', unsafe_allow_html=True)
            rels = rg.get_all_relationships()
            connected = [
                r for r in rels
                if r["rel_type"] == "ENABLES" and r["to_id"] == chosen.affected_id
            ]
            if connected:
                for rel in connected:
                    atom = rg.get_katom(rel["from_id"])
                    if atom:
                        pill_cls2, pill_lbl2 = STATUS_PILL.get(
                            atom["status"], ("lw-pill-dormant", atom["status"])
                        )
                        st.markdown(
                            f"""
                            <div class="lw-atom-row">
                              <div style="flex:1">
                                <div class="lw-atom-name">
                                  {atom['name']}
                                  <span class="lw-pill {pill_cls2}" style="font-size:0.6rem">{pill_lbl2}</span>
                                </div>
                                <div class="lw-atom-desc">{atom['content'][:160]}…</div>
                              </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
            else:
                st.caption("No enabling resources recorded for this project.")

    # Contradiction scan
    contradictions = ie.scan_contradictions()
    if contradictions:
        st.markdown('<p class="lw-label">Contradictions in context</p>', unsafe_allow_html=True)
        for c in contradictions:
            st.markdown(
                f"""
                <div class="lw-card">
                  <div class="lw-card-title">{c.affected_name}
                    <span class="lw-pill lw-pill-contra">Contradicted</span>
                  </div>
                  <div class="lw-card-meta">Contradicted by: {c.trigger_name}</div>
                  <div class="lw-path">{_path_html(c)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ── Tab 4: Add Context ────────────────────────────────────────────────────────

def tab_add():
    st.markdown("### Add context")
    st.markdown(
        "Add a note, email, observation or discovery to your context. "
        "With an API key, Claude extracts structured knowledge atoms. "
        "Without one, only the pre-built demo path is available."
    )

    has_key = bool(os.getenv("ANTHROPIC_API_KEY", ""))

    source_type  = st.selectbox("Type", ["Journal", "Email", "Conversation", "Report", "Other"])
    source_title = st.text_input("Title", placeholder="2026 conversation with...")
    source_date  = st.text_input("Date", value=datetime.now().strftime("%Y-%m-%d"))
    content      = st.text_area(
        "Content",
        height=180,
        placeholder=(
            "Paste any text — a journal note, email, meeting summary, article excerpt. "
            "The system will extract knowledge atoms and find what changes in your context."
        ),
    )

    if IS_PUBLIC and not has_key:
        st.caption("Public mode — only the pre-built demo path is available.")

    if st.button("Extract and analyse", type="primary"):
        if not content.strip():
            st.error("Please add some content.")
            return

        if not has_key:
            st.warning(
                "An Anthropic API key is required to extract knowledge from free text. "
                "Set ANTHROPIC_API_KEY and restart to enable this. "
                "The pre-built Nora scenario in the Discover tab does not need a key."
            )
            return

        with st.spinner("Claude extracting knowledge atoms..."):
            extracted = llm_r.extract_katoms(content, source_type, source_date)

        katoms = extracted.get("katoms", [])
        rels   = extracted.get("relationships", [])

        if not katoms:
            st.warning("No knowledge atoms extracted. Try a more descriptive text.")
            return

        st.markdown("**Extracted atoms:**")
        for k in katoms:
            st.markdown(f"- **{k.get('name','?')}** ({k.get('type','?')}) — {k.get('content','')[:120]}")

        src_id = f"SC_{abs(hash(content[:40])) % 100000:05d}"
        rg.add_source(src_id, source_type, source_title or "Untitled", source_date, content)
        new_ids = []
        name_to_id: dict = {}
        for k in katoms:
            kid = k.get("id", f"AUTO_{abs(hash(k['name'])) % 100000:05d}")
            rg.add_katom(
                id=kid, type_=k.get("type", "Fact"),
                name=k.get("name", "?"), content=k.get("content", ""),
                status=k.get("status", "active"), domain=k.get("domain", "general"),
                confidence=k.get("confidence", 0.85), source_id=src_id,
                is_inferred=k.get("is_inferred", False),
            )
            rg.add_source_mention(src_id, kid)
            new_ids.append(kid)
            name_to_id[k.get("name", "?")] = kid
        for r in rels:
            fi = name_to_id.get(r.get("from", ""))
            ti = name_to_id.get(r.get("to", ""))
            if fi and ti:
                rg.add_relationship(fi, ti, r.get("type", "RELATED_TO"), r.get("description", ""))

        with st.spinner("Analysing impact..."):
            new_impacts = ie.analyze_impact(new_ids)
            ie.apply_status_updates(new_impacts)

        if new_impacts:
            st.success(f"{len(new_ids)} atoms added · {len(new_impacts)} impacts detected")
            for imp in new_impacts:
                st.markdown(f"- **{imp.impact_type}** on {imp.affected_name}")
            # Invalidate cached impacts
            if "nora_impacts" in st.session_state:
                del st.session_state["nora_impacts"]
        else:
            st.info(f"{len(new_ids)} atoms added. No new impacts detected on existing context.")


# ── Tab 5: Under the Hood ─────────────────────────────────────────────────────

def tab_hood():
    st.markdown("### Under the hood")
    st.markdown(
        "The connections shown in Discover are found by deterministic graph traversal "
        "through a Relate embedded graph database. No language model is used to discover "
        "or fabricate paths — only to extract atoms from free text (optional) and to "
        "synthesise narrative summaries (optional)."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Knowledge atoms", rg.get_katom_count())
        st.metric("Sources", rg.get_source_count())
    with col2:
        st.caption(f"Database: `lifeweave_nora.rl`")
        st.caption("Engine: Relate embedded graph (relate-db==1.6.0)")
        st.caption("Traversal: variable-length Cypher `[*1..3]`")
        st.caption("Impact types: FEASIBILITY_CHANGE · CONSTRAINT_RESOLVED · CONTRADICTION · OPPORTUNITY")

    # Validation tests
    st.markdown('<p class="lw-label">Validation</p>', unsafe_allow_html=True)
    st.caption(
        "23 tests cover multi-hop detection, contradiction, duplicate ingestion, "
        "persistence, provenance and false-positive prevention. "
        "All run against in-memory Relate — no API key needed."
    )

    if st.button("Run 23 validation tests"):
        import subprocess
        with st.spinner("Running tests..."):
            result = subprocess.run(
                [
                    "/Library/Frameworks/Python.framework/Versions/3.14/bin/python3",
                    "-m", "pytest", "tests/test_impact.py",
                    "-v", "--tb=short", "--no-header",
                ],
                capture_output=True, text=True,
                cwd=os.path.dirname(os.path.abspath(__file__)),
            )
        output = result.stdout + result.stderr
        passed = output.count(" PASSED")
        failed = output.count(" FAILED")
        if failed == 0:
            st.success(f"{passed}/{passed + failed} tests passed")
        else:
            st.error(f"{failed} tests failed — {passed}/{passed + failed} passed")
        st.code(output, language="text")

    # Demo controls
    if not IS_PUBLIC:
        st.markdown('<p class="lw-label">Demo controls</p>', unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Reset to pre-discovery", use_container_width=True):
                if st.session_state.get("confirm_reset"):
                    demo.reset_to_pre_discovery()
                    for k in list(st.session_state.keys()):
                        del st.session_state[k]
                    st.rerun()
                else:
                    st.session_state["confirm_reset"] = True
                    st.warning("Click again to confirm")
        with col_b:
            if st.button("Full re-seed", use_container_width=True):
                if st.session_state.get("confirm_reseed"):
                    rg.clear_research_graph()
                    demo.seed_research_graph()
                    for k in list(st.session_state.keys()):
                        del st.session_state[k]
                    st.rerun()
                else:
                    st.session_state["confirm_reseed"] = True
                    st.warning("Click again to confirm")

    # Scientific scenario reference
    st.markdown('<p class="lw-label">Scientific scenario (secondary demonstration)</p>', unsafe_allow_html=True)
    st.markdown(
        """
        The original hackathon submission also includes a scientific research scenario —
        a quantum medical imaging project abandoned as infeasible in 2024,
        detected as partially feasible after a 2026 discovery on room-temperature
        quantum coherence. This runs on a separate database and port:

        ```bash
        streamlit run app_research.py --server.port 8502
        ```

        Both scenarios use the same Relate engine and impact classification logic.
        """
    )

    # Graph statistics
    st.markdown('<p class="lw-label">Graph statistics</p>', unsafe_allow_html=True)
    snap = rg.get_graph_snapshot()
    atoms = snap["atoms"]
    rels  = snap["relations"]

    by_type   = {}
    by_status = {}
    by_rel    = {}
    for a in atoms:
        by_type[a["type"]]     = by_type.get(a["type"], 0) + 1
        by_status[a["status"]] = by_status.get(a["status"], 0) + 1
    for r in rels:
        by_rel[r["rel_type"]] = by_rel.get(r["rel_type"], 0) + 1

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**By type**")
        for t, n in sorted(by_type.items()):
            st.markdown(f"- {t}: **{n}**")
    with c2:
        st.markdown("**By status**")
        for s, n in sorted(by_status.items()):
            st.markdown(f"- {s}: **{n}**")
    with c3:
        st.markdown("**By relationship**")
        for rel, n in sorted(by_rel.items()):
            st.markdown(f"- {rel}: **{n}**")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    init()
    _header()

    t1, t2, t3, t4, t5 = st.tabs([
        "Discover",
        "My context",
        "Explore",
        "Add context",
        "Under the hood",
    ])

    with t1: tab_discover()
    with t2: tab_context()
    with t3: tab_explore()
    with t4: tab_add()
    with t5: tab_hood()


if __name__ == "__main__":
    main()
