"""
app_research.py — LifeWeave Research Mode: Relate-powered knowledge impact engine.

Standalone hackathon demo. Requires ONLY Anthropic API + local Relate DB.
No Neo4j credentials needed.

Run:
  ANTHROPIC_API_KEY=sk-ant-... streamlit run app_research.py

Demo scenario: Quantum-enhanced medical imaging.
An abandoned project becomes feasible after a new technical discovery.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Public demo mode: set RESEARCH_MODE_PUBLIC=1 to disable all graph mutations
# and block arbitrary LLM-based text ingestion (API cost + shared state risk).
IS_PUBLIC = os.getenv("RESEARCH_MODE_PUBLIC", "0") == "1"

import streamlit as st
from datetime import datetime

import relate_graph as rg
import impact_engine as ie
import demo_researcher as demo
import llm_research as llm_r

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LifeWeave — Research Mode",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Design tokens ─────────────────────────────────────────────────────────────
TYPE_COLORS = {
    "Fact":       "#6366f1",
    "Idea":       "#0891b2",
    "Project":    "#2563eb",
    "Constraint": "#dc2626",
    "Decision":   "#d97706",
    "Resource":   "#16a34a",
}
STATUS_COLORS = {
    "active":              "#4ade80",
    "dormant":             "#64748b",
    "infeasible":          "#ef4444",
    "feasible":            "#22c55e",
    "resolved":            "#a3e635",
    "obsolete":            "#475569",
    "potentially-active":  "#fbbf24",
    "partially-feasible":  "#f97316",
    "potentially-obsolete":"#94a3b8",
}
IMPACT_COLORS = {
    "FEASIBILITY_CHANGE":  "#22c55e",
    "CONSTRAINT_RESOLVED": "#a3e635",
    "CONTRADICTION":       "#ef4444",
    "OPPORTUNITY":         "#f59e0b",
}
IMPACT_ICONS = {
    "FEASIBILITY_CHANGE":  "⚡",
    "CONSTRAINT_RESOLVED": "✅",
    "CONTRADICTION":       "⚠️",
    "OPPORTUNITY":         "💡",
}
REL_COLORS = {
    "BLOCKS":      "#ef4444",
    "ENABLES":     "#22c55e",
    "CONTRADICTS": "#f97316",
    "DEPENDS_ON":  "#f59e0b",
    "RELATED_TO":  "#64748b",
    "SUPERSEDES":  "#a855f7",
}

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.rw-header {
    background: linear-gradient(135deg, #0a0a1a 0%, #0f1535 50%, #0a1a10 100%);
    border: 1px solid #3730a3;
    border-radius: 14px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.25rem;
}
.rw-header h1 { color: #e0d7ff; font-size: 1.9rem; font-weight: 700; margin: 0; }
.rw-header p  { color: #94a3b8; margin: 0.4rem 0 0 0; font-size: 0.9rem; }
.rw-badge {
    display: inline-block;
    background: #1e3a5f;
    color: #93c5fd;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    margin-right: 6px;
}
.impact-card {
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.6rem;
    border-left: 4px solid;
}
.evidence-path {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    font-family: monospace;
    font-size: 0.82rem;
    color: #94a3b8;
    line-height: 1.6;
    margin: 0.5rem 0;
}
.evidence-step { color: #e2e8f0; }
.evidence-rel  { color: #f59e0b; }
.section-title {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #6366f1;
    margin: 1.25rem 0 0.5rem 0;
}
.stat-box {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
}
.stat-num  { font-size: 2rem; font-weight: 700; color: #e2e8f0; }
.stat-lbl  { font-size: 0.75rem; color: #64748b; text-transform: uppercase; }
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
.stTabs [data-baseweb="tab"] { padding: 0.5rem 1.25rem; border-radius: 8px 8px 0 0; }
</style>
""", unsafe_allow_html=True)


# ── Init ──────────────────────────────────────────────────────────────────────
def init():
    if not rg.is_available():
        st.error("Relate DB unavailable. Check installation.")
        st.stop()
    if not rg.is_seeded():
        with st.spinner("Seeding research knowledge graph…"):
            demo.seed_research_graph()


# ── Sidebar ───────────────────────────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        st.markdown("### 🔬 LifeWeave Research")
        st.caption("Relate-powered knowledge impact engine")
        st.divider()

        col1, col2 = st.columns(2)
        col1.metric("KAtoms",   rg.get_katom_count())
        col2.metric("Sources",  rg.get_source_count())

        st.divider()
        st.markdown("**Relate DB**")
        st.markdown("🟢 Connected")
        db_path = rg._DB_FILE
        st.caption(f"`{os.path.basename(db_path)}`")

        st.divider()
        st.markdown("**Demo Controls**")
        if IS_PUBLIC:
            st.caption("🔒 Public mode — mutations disabled")
        else:
            if st.button("🔄 Reset to Pre-Discovery State", use_container_width=True):
                if st.session_state.get("confirm_reset_r"):
                    demo.reset_to_pre_discovery()
                    for k in list(st.session_state.keys()):
                        del st.session_state[k]
                    st.rerun()
                else:
                    st.session_state["confirm_reset_r"] = True
                    st.warning("Click again to confirm reset")

            if st.button("🗑️ Full Reset (re-seed)", use_container_width=True):
                if st.session_state.get("confirm_full_reset"):
                    rg.clear_research_graph()
                    demo.seed_research_graph()
                    for k in list(st.session_state.keys()):
                        del st.session_state[k]
                    st.rerun()
                else:
                    st.session_state["confirm_full_reset"] = True
                    st.warning("Click again to confirm")


# ── Graph visualiser ──────────────────────────────────────────────────────────
def _build_graph_html(atoms, rels, highlight_ids=None, changed_ids=None):
    """
    Build pyvis Network HTML string.
    highlight_ids: newly added node IDs (shown in gold)
    changed_ids:   nodes whose status changed (shown with green border)
    """
    from pyvis.network import Network
    import tempfile

    highlight_ids = set(highlight_ids or [])
    changed_ids   = set(changed_ids   or [])

    net = Network(height="520px", width="100%", bgcolor="#070711",
                  font_color="#ffffff", directed=True)
    net.set_options("""{
      "nodes": {
        "font": {"size": 11, "color": "#e2e8f0", "strokeWidth": 2, "strokeColor": "#070711"},
        "borderWidth": 2, "borderWidthSelected": 4,
        "shadow": {"enabled": true, "size": 5}
      },
      "edges": {
        "arrows": {"to": {"enabled": true, "scaleFactor": 0.5}},
        "smooth": {"enabled": true, "type": "dynamic"},
        "width": 1.5, "font": {"size": 0}
      },
      "physics": {
        "solver": "barnesHut",
        "barnesHut": {
          "gravitationalConstant": -9000,
          "centralGravity": 0.3,
          "springLength": 160,
          "springConstant": 0.04,
          "avoidOverlap": 1
        },
        "stabilization": {"enabled": true, "iterations": 300, "fit": true}
      },
      "interaction": {"hover": true, "tooltipDelay": 100, "zoomView": true}
    }""")

    atom_map = {a["id"]: a for a in atoms}

    for a in atoms:
        is_new     = a["id"] in highlight_ids
        is_changed = a["id"] in changed_ids

        base_color = TYPE_COLORS.get(a["type"], "#64748b")
        if is_new:
            node_color = {"background": "#fbbf24", "border": "#f59e0b"}
        elif is_changed:
            node_color = {"background": "#22c55e", "border": "#16a34a"}
        else:
            node_color = {
                "background": base_color,
                "border": "#ffffff" if a["status"] in ("active", "feasible") else "#475569",
            }

        status_color = STATUS_COLORS.get(a["status"], "#64748b")
        inferred_tag = " [inferred]" if a.get("is_inferred") else ""
        hover = (
            f"<b>{a['name']}</b>{inferred_tag}<br>"
            f"Type: {a['type']} | Domain: {a.get('domain','')}<br>"
            f"Status: <span style='color:{status_color}'>{a['status']}</span><br>"
            f"Confidence: {a.get('confidence', 1.0):.0%}<br><br>"
            f"{a['content'][:200]}…"
        )
        label = a["name"] if len(a["name"]) <= 22 else a["name"][:20] + "…"
        size  = 32 if a["type"] in ("Project", "Constraint") else 22
        if is_new:
            size = 36

        net.add_node(
            a["id"], label=label, color=node_color,
            size=size, title=hover, font={"color": "#ffffff"},
            shape="ellipse" if not is_new else "star",
        )

    for r in rels:
        if r["from_id"] in atom_map and r["to_id"] in atom_map:
            ec = REL_COLORS.get(r["rel_type"], "#64748b")
            is_inferred_edge = bool(r.get("is_inferred", False))
            hover_title = (
                f"<b>{r['rel_type']}</b>"
                + ("<br><i>inferred (not explicitly stated in source)</i>"
                   if is_inferred_edge else "")
            )
            net.add_edge(
                r["from_id"], r["to_id"],
                color={"color": ec, "highlight": "#ffffff", "hover": "#ffffff"},
                title=hover_title,
                dashes=(r["rel_type"] in ("RELATED_TO", "SUPERSEDES") or is_inferred_edge),
            )

    with tempfile.NamedTemporaryFile(suffix=".html", delete=False,
                                     mode="w", encoding="utf-8") as f:
        fname = f.name
    net.save_graph(fname)
    html = open(fname, encoding="utf-8").read()
    os.unlink(fname)

    fit_js = """
<script>
document.addEventListener("DOMContentLoaded", function() {
  var check = setInterval(function() {
    if (typeof network !== 'undefined') {
      clearInterval(check);
      network.on("stabilizationIterationsDone", function() {
        network.setOptions({physics: {enabled: false}});
        network.fit({animation: {duration: 600, easingFunction: "easeInOutQuad"}});
      });
    }
  }, 80);
});
</script>"""
    return html.replace("</body>", fit_js + "</body>")


# ── Evidence path renderer ────────────────────────────────────────────────────
def render_evidence_path(impact):
    steps = impact.path_steps
    if not steps:
        return "<em>(direct)</em>"
    parts = [f'<span class="evidence-step">{steps[0]["from_name"]}</span>']
    for step in steps:
        rel_color = REL_COLORS.get(step["rel"], "#f59e0b")
        parts.append(
            f' <span class="evidence-rel" style="color:{rel_color}">→[{step["rel"]}]→</span> '
            f'<span class="evidence-step">{step["to_name"]}</span>'
        )
    return "".join(parts)


# ── Tab 1: Knowledge Graph ────────────────────────────────────────────────────
def tab_graph():
    st.markdown("## 🔬 Research Knowledge Graph")
    st.caption("Relate-persisted graph — node size reflects entity type · hover for detail")

    snap  = rg.get_graph_snapshot()
    atoms = snap["atoms"]
    rels  = snap["relations"]

    new_ids     = st.session_state.get("last_new_ids", [])
    changed_ids = st.session_state.get("last_changed_ids", [])

    # Legend
    type_swatches = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:4px;margin-right:12px;font-size:0.78rem;color:#cbd5e1">'
        f'<span style="width:12px;height:12px;border-radius:50%;background:{c};display:inline-block"></span>{t}</span>'
        for t, c in TYPE_COLORS.items()
    )
    st.markdown(
        f'<div style="margin-bottom:0.75rem">{type_swatches}'
        f'<span style="font-size:0.78rem;color:#fbbf24;margin-left:8px">★ New node</span>'
        f'<span style="font-size:0.78rem;color:#22c55e;margin-left:12px">● Status changed</span>'
        f'<span style="font-size:0.78rem;color:#94a3b8;margin-left:12px">- - Inferred/weak edge</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Filters
    fc1, fc2 = st.columns([2, 2])
    with fc1:
        type_filter = st.multiselect(
            "Node types",
            options=list(TYPE_COLORS.keys()),
            default=list(TYPE_COLORS.keys()),
            key="g_types",
        )
    with fc2:
        status_filter = st.multiselect(
            "Status",
            options=["active","dormant","infeasible","feasible","resolved","obsolete"],
            default=["active","dormant","infeasible","feasible"],
            key="g_status",
        )

    filtered_atoms = [a for a in atoms
                      if a["type"] in type_filter and a["status"] in status_filter]
    filtered_ids   = {a["id"] for a in filtered_atoms}
    filtered_rels  = [r for r in rels
                      if r["from_id"] in filtered_ids and r["to_id"] in filtered_ids]

    try:
        html_content = _build_graph_html(
            filtered_atoms, filtered_rels,
            highlight_ids=new_ids, changed_ids=changed_ids,
        )
        st.components.v1.html(html_content, height=540)
    except ImportError:
        st.info("Install pyvis for interactive graph: `pip install pyvis`")
        for a in filtered_atoms:
            c = TYPE_COLORS.get(a["type"], "#64748b")
            sc = STATUS_COLORS.get(a["status"], "#64748b")
            st.markdown(
                f"<span style='color:{c}'>[{a['type']}]</span> "
                f"**{a['name']}** — "
                f"<span style='color:{sc}'>{a['status']}</span>",
                unsafe_allow_html=True,
            )

    # Entity table
    st.divider()
    st.markdown('<p class="section-title">All Knowledge Atoms</p>', unsafe_allow_html=True)
    grouped: dict = {}
    for a in atoms:
        grouped.setdefault(a["type"], []).append(a)

    for t, items in sorted(grouped.items()):
        with st.expander(f"{t}s — {len(items)}"):
            for a in items:
                sc  = STATUS_COLORS.get(a["status"], "#64748b")
                new = " ⭐ NEW" if a["id"] in new_ids else ""
                st.markdown(
                    f"<b>{a['name']}</b>{new} "
                    f"<span style='color:{sc};font-size:0.8rem'>● {a['status']}</span>  \n"
                    f"<small style='color:#64748b'>{a['content'][:160]}…</small>",
                    unsafe_allow_html=True,
                )


# ── Tab 2: Ingest Discovery ───────────────────────────────────────────────────
def tab_ingest():
    st.markdown("## ⚡ Ingest New Discovery")

    col_in, col_demo = st.columns([3, 1])

    with col_demo:
        st.markdown('<p class="section-title">Demo Scenario</p>', unsafe_allow_html=True)
        st.markdown(
            """
            **Before (pre-loaded):**
            - MedQuantum project: **infeasible**
            - Blocked by: cryogenic constraint + error rate
            - 3 sources, 14 knowledge atoms

            **New trigger:**
            Paste the Dec 2026 paper below, or click **Load Demo Discovery** ↓
            """
        )
        already_ingested = any(a["id"] in ("F005", "F006", "F007")
                               for a in rg.get_all_katoms())
        if not already_ingested:
            if st.button("📄 Load Demo Discovery", use_container_width=True, type="primary"):
                st.session_state["demo_text"] = demo.NEW_DISCOVERY_SOURCE["content"]
                st.session_state["demo_source_title"] = demo.NEW_DISCOVERY_SOURCE["title"]
                st.session_state["demo_date"] = demo.NEW_DISCOVERY_SOURCE["date"]
                st.rerun()
        else:
            st.success("Demo discovery already ingested.\nSee Impact Analysis tab.")

    with col_in:
        st.markdown('<p class="section-title">Source Document</p>', unsafe_allow_html=True)
        source_type  = st.selectbox("Type", ["Paper","Report","Journal","Email","Meeting","Other"])
        source_title = st.text_input(
            "Title",
            value=st.session_state.get("demo_source_title", ""),
            placeholder="2026 Nature Physics: Room-Temperature Quantum Coherence…",
        )
        source_date = st.text_input(
            "Date",
            value=st.session_state.get("demo_date", datetime.now().strftime("%Y-%m-%d")),
        )
        content = st.text_area(
            "Content",
            value=st.session_state.get("demo_text", ""),
            height=200,
            placeholder=(
                "Paste a research paper abstract, meeting notes, or any discovery text. "
                "Claude will extract structured knowledge atoms and the graph engine will "
                "identify what existing knowledge is impacted."
            ),
        )

    if st.button("🔬 Extract & Analyse Impact", type="primary", use_container_width=True):
        if not content.strip():
            st.error("Please add content.")
            return

        # Check if this is the demo scenario (use pre-built data for reliability)
        is_demo = "diamond nv" in content.lower() or "NV center" in content

        # Public mode: block arbitrary LLM ingestion to prevent API cost and
        # shared-state corruption. Only the pre-built demo path is allowed.
        if IS_PUBLIC and not is_demo:
            st.warning(
                "Public demo mode — only the pre-built demo discovery is available. "
                "Run locally with `RESEARCH_MODE_PUBLIC=0` to ingest custom text."
            )
            return

        if is_demo:
            with st.spinner("Ingesting demo discovery into Relate graph…"):
                discovery = demo.ingest_new_discovery()
                new_ids = discovery["new_katom_ids"]
        else:
            with st.spinner("Claude extracting knowledge atoms…"):
                extracted = llm_r.extract_katoms(content, source_type, source_date)

            katoms = extracted.get("katoms", [])
            rels   = extracted.get("relationships", [])

            if not katoms:
                st.warning("No knowledge atoms extracted. Try a more descriptive text.")
                return

            # Show extraction preview
            st.markdown("**Extracted atoms:**")
            for k in katoms:
                tc = TYPE_COLORS.get(k.get("type","Fact"), "#64748b")
                st.markdown(
                    f"<span style='color:{tc}'>[{k.get('type','?')}]</span> "
                    f"**{k.get('name','?')}** — {k.get('content','')[:120]}…",
                    unsafe_allow_html=True,
                )

            # Persist to Relate
            with st.spinner("Writing to Relate graph…"):
                # Add source
                src_id = f"S_CUSTOM_{abs(hash(content[:50])) % 10000:04d}"
                rg.add_source(src_id, source_type, source_title or "Untitled",
                              source_date, content)
                # Add atoms
                new_ids = []
                name_to_id: dict = {}
                for k in katoms:
                    kid = k.get("id", f"AUTO_{abs(hash(k['name'])) % 100000:05d}")
                    rg.add_katom(
                        id=kid, type_=k.get("type","Fact"),
                        name=k.get("name","?"), content=k.get("content",""),
                        status=k.get("status","active"),
                        domain=k.get("domain","general"),
                        confidence=k.get("confidence",0.85),
                        source_id=src_id,
                        is_inferred=k.get("is_inferred", False),
                    )
                    rg.add_source_mention(src_id, kid)
                    new_ids.append(kid)
                    name_to_id[k.get("name","?")] = kid
                # Add relationships between extracted atoms
                for r in rels:
                    from_id = name_to_id.get(r.get("from",""))
                    to_id   = name_to_id.get(r.get("to",""))
                    if from_id and to_id:
                        rg.add_relationship(from_id, to_id, r.get("type","RELATED_TO"),
                                           r.get("description",""))

        # Analyse impact
        with st.spinner("Running multi-hop impact analysis (Relate graph traversal)…"):
            impacts = ie.analyze_impact(new_ids)
            changes = ie.apply_status_updates(impacts)

        changed_ids = [r.affected_id for r in impacts
                       if r.after_status in ("feasible","resolved")]

        st.session_state["last_new_ids"]     = new_ids
        st.session_state["last_changed_ids"] = changed_ids
        st.session_state["last_impacts"]     = impacts
        st.session_state["last_new_source"]  = source_title or "New discovery"

        # Summary
        st.success(
            f"✓ {len(new_ids)} atoms ingested · "
            f"{len(impacts)} impacts detected · "
            f"{sum(changes.values())} statuses updated"
        )
        st.markdown("**→ See the Impact Analysis tab for full results.**")


# ── Tab 3: Impact Analysis ────────────────────────────────────────────────────
def tab_impact():
    st.markdown("## 📊 Impact Analysis")

    impacts = st.session_state.get("last_impacts", [])
    new_src  = st.session_state.get("last_new_source", "")

    if not impacts:
        st.info(
            "No impact analysis yet. Go to **Ingest Discovery** and add a discovery document, "
            "or click **Load Demo Discovery** to run the quantum imaging scenario."
        )
        return

    # Top metrics
    type_counts = {}
    for r in impacts:
        type_counts[r.impact_type] = type_counts.get(r.impact_type, 0) + 1

    cols = st.columns(len(IMPACT_ICONS))
    for i, (itype, icon) in enumerate(IMPACT_ICONS.items()):
        cnt = type_counts.get(itype, 0)
        with cols[i]:
            color = IMPACT_COLORS[itype]
            st.markdown(
                f'<div class="stat-box" style="border-top:3px solid {color}">'
                f'<div class="stat-num" style="color:{color}">{cnt}</div>'
                f'<div class="stat-lbl">{icon} {itype.replace("_"," ")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # LLM narrative synthesis — opt-in so the demo runs without an API key.
    # The graph impact cards above are fully deterministic and require no API key.
    st.divider()
    st.markdown('<p class="section-title">Impact Narrative (Claude — optional)</p>',
                unsafe_allow_html=True)
    has_key = bool(os.getenv("ANTHROPIC_API_KEY", ""))
    if not has_key:
        st.caption("ℹ️ Set ANTHROPIC_API_KEY to enable LLM narrative synthesis. "
                   "All impact cards above are computed without it.")
    elif "narrative_cache" in st.session_state:
        st.markdown(st.session_state["narrative_cache"])
    elif new_src:
        if st.button("Generate Narrative", key="gen_narrative"):
            with st.spinner("Synthesising impact narrative (Claude)…"):
                st.session_state["narrative_cache"] = llm_r.synthesise_impact_narrative(
                    impacts, new_src
                )
            st.rerun()

    # Detailed impact cards
    st.divider()
    st.markdown('<p class="section-title">Detected Impacts — Full Evidence</p>',
                unsafe_allow_html=True)

    for r in impacts:
        color = IMPACT_COLORS.get(r.impact_type, "#64748b")
        icon  = IMPACT_ICONS.get(r.impact_type, "•")
        sc_b  = STATUS_COLORS.get(r.before_status, "#64748b")
        sc_a  = STATUS_COLORS.get(r.after_status,  "#22c55e")

        with st.expander(
            f"{icon} [{r.impact_type.replace('_',' ')}]  "
            f"{r.affected_name}  —  {r.hop_count()} hop(s)",
            expanded=True,
        ):
            left, right = st.columns([3, 1])

            with left:
                st.markdown(r.description, unsafe_allow_html=True)
                st.markdown(
                    f"**Triggered by:** {r.trigger_name}  \n"
                    f"**Affected:** {r.affected_name} ({r.affected_type})"
                )

                st.markdown("**Evidence path:**")
                path_html = render_evidence_path(r)
                st.markdown(
                    f'<div class="evidence-path">{path_html}</div>',
                    unsafe_allow_html=True,
                )

                # Path steps table
                if r.path_steps:
                    with st.expander("Path step detail"):
                        for i, step in enumerate(r.path_steps, 1):
                            rc = REL_COLORS.get(step["rel"], "#f59e0b")
                            st.markdown(
                                f"**Hop {i}:** `{step['from_name']}` "
                                f"<span style='color:{rc}'>→[{step['rel']}]→</span> "
                                f"`{step['to_name']}`",
                                unsafe_allow_html=True,
                            )

                # Source provenance
                if r.evidence_source:
                    st.caption(f"📄 Source evidence: *{r.evidence_source}*")

                # Remaining constraints
                if r.remaining_constraints:
                    st.markdown("**⚠️ Remaining unresolved constraints:**")
                    for c in r.remaining_constraints:
                        st.markdown(f"- 🔴 {c}")

            with right:
                st.markdown(
                    f'<div style="text-align:center;padding:1rem">'
                    f'<div style="font-size:2rem">{icon}</div>'
                    f'<div style="margin:0.5rem 0">'
                    f'<small style="color:{sc_b}">● {r.before_status}</small><br>'
                    f'<small>→</small><br>'
                    f'<small style="color:{sc_a}">● {r.after_status}</small>'
                    f'</div>'
                    f'<div style="color:#94a3b8;font-size:0.75rem">'
                    f'Confidence<br>'
                    f'<b style="color:#e2e8f0;font-size:1.1rem">{r.confidence:.0%}</b>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    # Contradictions from full graph scan
    contradictions = ie.scan_contradictions()
    if contradictions:
        st.divider()
        st.markdown('<p class="section-title">⚠️ Contradiction Scan (Full Graph)</p>',
                    unsafe_allow_html=True)
        for c in contradictions:
            st.markdown(
                f"**{c.trigger_name}** contradicts **{c.affected_name}**  \n"
                f"<small style='color:#64748b'>"
                f"Evidence: {c.path_string()}</small>",
                unsafe_allow_html=True,
            )


# ── Tab 4: Validation ─────────────────────────────────────────────────────────
def tab_validation():
    st.markdown("## 🧪 Technical Validation")
    st.markdown(
        "Automated tests covering multi-hop detection, contradiction, duplicate ingestion, "
        "persistence, provenance and false-positive prevention. "
        "All tests run against a fresh in-memory Relate DB — no LLM calls."
    )

    if st.button("▶ Run Tests", type="primary", use_container_width=True):
        import subprocess
        with st.spinner("Running 23 tests…"):
            result = subprocess.run(
                [
                    "/Library/Frameworks/Python.framework/Versions/3.14/bin/python3",
                    "-m", "pytest",
                    "tests/test_impact.py",
                    "-v", "--tb=short", "--no-header",
                ],
                capture_output=True,
                text=True,
                cwd=os.path.dirname(os.path.abspath(__file__)),
            )
        output = result.stdout + result.stderr
        passed = output.count(" PASSED")
        failed = output.count(" FAILED")
        total  = passed + failed

        if failed == 0:
            st.success(f"✅ {passed}/{total} tests passed")
        else:
            st.error(f"❌ {failed} tests failed — {passed}/{total} passed")

        st.code(output, language="text")

    st.divider()
    st.markdown('<p class="section-title">Graph vs Keyword Retrieval Baseline</p>',
                unsafe_allow_html=True)
    st.markdown(
        """
        **Baseline method:** exact token matching against atom content and names
        (not semantic search, not vector similarity — a keyword baseline only).

        **Scenario:** New fact content: *"Diamond NV centres at room temperature"*

        | | Keyword baseline | Graph traversal |
        |---|---|---|
        | Finds "MedQuantum Project" | ❌ No token overlap | ✅ 2-hop: F005→[ENABLES]→C001→[BLOCKS]→P001 |
        | Finds "FDA Certification constraint" | ❌ No token overlap | ✅ Via remaining blockers of P001 |
        | Finds "Dr Chen" (resource) | ❌ Not in text | ✅ Via R001→[ENABLES]→P001 |
        | Evidence path | ✗ None | ✅ Full typed hop trace |
        | False positives | Possible (lexical noise) | Low (typed, explicit relationships) |

        Graph traversal finds **3 entities** that keyword search cannot reach due to
        zero lexical overlap. Note: a semantic / vector-similarity baseline might
        outperform keyword search, but would still lack explicit hop-by-hop evidence paths.
        The graph advantage is traceability, not just retrieval coverage.
        """
    )

    st.divider()
    st.markdown('<p class="section-title">Graph Statistics</p>', unsafe_allow_html=True)
    snap  = rg.get_graph_snapshot()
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
        st.markdown("**By Type**")
        for t, cnt in sorted(by_type.items()):
            tc = TYPE_COLORS.get(t, "#64748b")
            st.markdown(
                f"<span style='color:{tc}'>■</span> {t}: **{cnt}**",
                unsafe_allow_html=True,
            )
    with c2:
        st.markdown("**By Status**")
        for s, cnt in sorted(by_status.items()):
            sc = STATUS_COLORS.get(s, "#64748b")
            st.markdown(
                f"<span style='color:{sc}'>●</span> {s}: **{cnt}**",
                unsafe_allow_html=True,
            )
    with c3:
        st.markdown("**By Relationship**")
        for rel, cnt in sorted(by_rel.items()):
            rc = REL_COLORS.get(rel, "#64748b")
            st.markdown(
                f"<span style='color:{rc}'>→</span> {rel}: **{cnt}**",
                unsafe_allow_html=True,
            )


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    init()

    st.markdown("""
    <div class="rw-header">
      <h1>🔬 LifeWeave Research Mode</h1>
      <p>
        <span class="rw-badge">Relate DB</span>
        <span class="rw-badge">Multi-hop Impact Analysis</span>
        <span class="rw-badge">Evidence Provenance</span>
        <span class="rw-badge">Deterministic Graph Logic</span>
        A graph-powered engine that discovers how new knowledge changes
        the feasibility of previously acquired knowledge.
      </p>
    </div>""", unsafe_allow_html=True)

    st.info(
        "**Synthetic demo dataset** — all knowledge atoms, sources, organisations, "
        "people, numerical findings and research projects in this demo are entirely "
        "fictional and generated for demonstration purposes.  "
        "Graph traversal is deterministic. "
        "LLM-based atom extraction (custom text ingestion) is not deterministic "
        "and may contain extraction errors.",
        icon="⚠️",
    )

    sidebar()

    t1, t2, t3, t4 = st.tabs([
        "🔬  Knowledge Graph",
        "⚡  Ingest Discovery",
        "📊  Impact Analysis",
        "🧪  Validation",
    ])

    with t1: tab_graph()
    with t2: tab_ingest()
    with t3: tab_impact()
    with t4: tab_validation()


if __name__ == "__main__":
    main()
