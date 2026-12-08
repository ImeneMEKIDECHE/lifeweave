import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import uuid
from datetime import date

from graph import (setup_schema, is_seeded, get_entity_count, get_fragment_count,
                   get_graph_data, add_fragment, add_entity, link_fragment_to_entity,
                   add_entity_relationship, get_all_entities, get_all_fragments, clear_data)
from intelligence import (find_blockers, find_opportunities, find_urgent_decisions,
                          find_project_dependencies, find_high_impact_actions, get_full_context_for_llm)
from llm import extract_entities, generate_roadmap, generate_daily_guidance, generate_impact_analysis
from seed import seed_database
import relate_memory

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="LifeWeave", page_icon="🕸️", layout="wide",
                   initial_sidebar_state="expanded")

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Typography & base */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Header banner */
.lw-header {
    background: linear-gradient(135deg, #0f0a2e 0%, #1a1050 40%, #0a1628 100%);
    border: 1px solid #3730a3;
    border-radius: 14px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.5rem;
}
.lw-header h1 { color: #e0d7ff; font-size: 2rem; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
.lw-header p  { color: #a5b4fc; margin: 0.4rem 0 0 0; font-size: 0.95rem; }

/* Cards */
.card {
    background: #12111f;
    border: 1px solid #1e1b3a;
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.6rem;
}
.card-blocker  { border-left: 3px solid #ef4444; background: #160a0a; }
.card-decision { border-left: 3px solid #f59e0b; background: #161008; }
.card-opp      { border-left: 3px solid #22c55e; background: #091608; }
.card-insight  {
    background: linear-gradient(135deg, #0f0a2e, #0a1628);
    border: 1px solid #3730a3;
    border-radius: 10px;
    padding: 1.25rem 1.5rem;
    line-height: 1.7;
}

/* Entity chips */
.chip {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    margin: 1px;
}
.chip-Goal       { background: #3b1d8a; color: #c4b5fd; }
.chip-Project    { background: #1d3a8a; color: #93c5fd; }
.chip-Decision   { background: #78350f; color: #fcd34d; }
.chip-Constraint { background: #7f1d1d; color: #fca5a5; }
.chip-Resource   { background: #14532d; color: #86efac; }
.chip-Idea       { background: #0c4a6e; color: #7dd3fc; }

/* Status dots */
.dot-active   { color: #4ade80; }
.dot-dormant  { color: #64748b; }
.dot-blocked  { color: #ef4444; }
.dot-complete { color: #a3e635; }

/* Fragment source label */
.src-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: #818cf8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* Card text — explicit readable colours */
.card strong          { color: #e2e8f0; }
.card-blocker strong  { color: #fecaca; }
.card-decision strong { color: #fef08a; }
.card-opp strong      { color: #bbf7d0; }
.card-blocker small   { color: #cbd5e1 !important; }
.card-decision small  { color: #cbd5e1 !important; }
.card-opp small       { color: #cbd5e1 !important; }

/* Legend row */
.legend-row { display: flex; gap: 1rem; flex-wrap: wrap; align-items: center; margin: 0.5rem 0; }
.legend-item { display: flex; align-items: center; gap: 0.35rem; font-size: 0.8rem; color: #cbd5e1; }
.legend-swatch { width: 14px; height: 14px; border-radius: 3px; flex-shrink: 0; }
.legend-line   { width: 22px; height: 3px; border-radius: 2px; flex-shrink: 0; }

/* Misc */
.section-title {
    font-size: 0.8rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #6366f1;
    margin: 1.25rem 0 0.5rem 0;
}
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
.stTabs [data-baseweb="tab-list"] { gap: 0.25rem; }
.stTabs [data-baseweb="tab"] { padding: 0.5rem 1.25rem; border-radius: 8px 8px 0 0; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
TYPE_COLORS = {"Goal": "#7c3aed", "Project": "#2563eb", "Decision": "#d97706",
               "Constraint": "#dc2626", "Resource": "#16a34a", "Idea": "#0891b2"}
REL_COLORS  = {"BLOCKS": "#ef4444", "ENABLES": "#22c55e",
               "DEPENDS_ON": "#f59e0b", "RELATED_TO": "#64748b"}
STATUS_ICON = {"active": "●", "dormant": "○", "blocked": "⊗", "completed": "✓"}
PRI_ICON    = {"high": "🔴", "medium": "🟡", "low": "🔵"}
SRC_ICON    = {"Journal": "📔", "Voice Note": "🎙️", "Meeting Notes": "📋",
               "Weekly Review": "📊", "Book Note": "📚", "Email Draft": "📧",
               "Email": "📧", "Project Note": "🗂️", "Reflection": "💭", "Other": "📝"}

# ── Init ──────────────────────────────────────────────────────────────────────
def init():
    setup_schema()
    if not is_seeded():
        with st.spinner("Building knowledge base from 15 fragments…"):
            seed_database()

# ── Sidebar ───────────────────────────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        st.markdown("### 🕸️ LifeWeave")
        st.caption("Personal Intelligence System")
        st.divider()

        col1, col2 = st.columns(2)
        col1.metric("Fragments", get_fragment_count())
        col2.metric("Entities",  get_entity_count())

        st.divider()
        st.markdown("**Status**")
        st.markdown("🟢 Neo4j Aura")
        st.markdown("🟢 Claude API")
        st.markdown("🟢 Knowledge Base")
        if relate_memory.is_available():
            count = relate_memory.guidance_count()
            st.markdown(f"🟣 Relate Memory ({count} stored)")
        else:
            st.markdown("⚫ Relate Memory (off)")

        if not os.environ.get("LIFEWEAVE_PUBLIC"):
            st.divider()
            st.caption("⚠️ Danger Zone")
            if st.button("🗑️ Reset Knowledge Base", type="secondary", use_container_width=True):
                if st.session_state.get("confirm_reset"):
                    clear_data()
                    seed_database()
                    for k in ["roadmap_cache", "guidance_cache", "confirm_reset"]:
                        st.session_state.pop(k, None)
                    st.rerun()
                else:
                    st.session_state["confirm_reset"] = True
                    st.warning("Click again to confirm")

# ── Tab: Roadmap ──────────────────────────────────────────────────────────────
def tab_roadmap():
    st.markdown("## 🗺️ My Roadmap")

    left, right = st.columns([3, 2])

    with right:
        st.markdown('<p class="section-title">🚨 Active Blockers</p>', unsafe_allow_html=True)
        blockers = find_blockers()
        if blockers:
            for b in blockers[:5]:
                st.markdown(f"""
                <div class="card card-blocker">
                  <strong>{PRI_ICON.get(b['priority'],'')} {b['blocker']}</strong><br>
                  <small style="color:#94a3b8">↳ blocking: <em>{b['blocked']}</em></small>
                </div>""", unsafe_allow_html=True)
        else:
            st.success("No active blockers!")

        st.markdown('<p class="section-title">⚡ Pending Decisions</p>', unsafe_allow_html=True)
        for d in find_urgent_decisions()[:3]:
            st.markdown(f"""
            <div class="card card-decision">
              <strong>{PRI_ICON.get(d['priority'],'')} {d['name']}</strong>
            </div>""", unsafe_allow_html=True)

        st.markdown('<p class="section-title">💡 Dormant Opportunities</p>', unsafe_allow_html=True)
        for o in find_opportunities()[:3]:
            resources = ", ".join(o["connected_resources"][:2])
            st.markdown(f"""
            <div class="card card-opp">
              <strong>{o['idea']}</strong><br>
              <small style="color:#86efac">Connected to: {resources}</small>
            </div>""", unsafe_allow_html=True)

    with left:
        if "roadmap_cache" not in st.session_state:
            with st.spinner("Claude is generating your roadmap…"):
                st.session_state["roadmap_cache"] = generate_roadmap(get_full_context_for_llm())

        st.markdown(st.session_state["roadmap_cache"])

        if st.button("🔄 Regenerate", key="regen_roadmap"):
            st.session_state.pop("roadmap_cache", None)
            st.rerun()

    st.divider()
    deps = find_project_dependencies()
    if deps:
        st.markdown('<p class="section-title">🔗 Project Dependencies</p>', unsafe_allow_html=True)
        dep_map = {}
        for d in deps:
            dep_map.setdefault(d["project"], {"status": d["project_status"], "deps": []})
            dep_map[d["project"]]["deps"].append((d["depends_on"], d["dep_status"]))

        cols = st.columns(min(3, len(dep_map)))
        for i, (proj, info) in enumerate(dep_map.items()):
            sc = "#ef4444" if info["status"] == "blocked" else "#4ade80"
            with cols[i % 3]:
                st.markdown(f"**{proj}**")
                st.markdown(f"<small style='color:{sc}'>● {info['status']}</small>", unsafe_allow_html=True)
                for dep, dstat in info["deps"]:
                    ds = "#ef4444" if dstat == "blocked" else "#94a3b8"
                    st.markdown(f"<small style='color:{ds}'>↳ {dep}</small>", unsafe_allow_html=True)

# ── Tab: Guidance ─────────────────────────────────────────────────────────────
def tab_guidance():
    st.markdown(f"## 🌅 Today's Guidance")
    st.caption(date.today().strftime("%A, %B %d, %Y"))

    if "guidance_cache" not in st.session_state:
        with st.spinner("Claude is preparing your daily brief…"):
            st.session_state["guidance_cache"] = generate_daily_guidance(get_full_context_for_llm())

    st.markdown(f"""
    <div class="card-insight">
    {st.session_state["guidance_cache"].replace(chr(10), "<br>")}
    </div>""", unsafe_allow_html=True)

    if st.button("🔄 Refresh Guidance", key="regen_guidance"):
        st.session_state.pop("guidance_cache", None)
        st.rerun()

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-title">🏆 High-Impact Actions</p>', unsafe_allow_html=True)
        for h in find_high_impact_actions()[:5]:
            icon = STATUS_ICON.get(h["status"], "?")
            targets = ", ".join(h["targets"][:3])
            type_color = TYPE_COLORS.get(h["type"], "#94a3b8")
            st.markdown(f"""
            <div class="card">
              <strong>{icon} {h['action']}</strong>
              <span class="chip chip-{h['type']}">{h['type']}</span><br>
              <small style="color:#94a3b8">Unlocks: {targets}</small>
            </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown('<p class="section-title">🌱 Ideas Worth Revisiting</p>', unsafe_allow_html=True)
        for o in find_opportunities()[:4]:
            pi = PRI_ICON.get(o["priority"], "⚪")
            with st.expander(f"{pi} {o['idea']}"):
                st.markdown(f"**Type:** {o['type']} | **Status:** dormant")
                if o.get("idea_desc"):
                    st.markdown(o["idea_desc"])
                st.markdown(f"**Connected to:** {', '.join(o['connected_resources'])}")

# ── Tab: Graph ────────────────────────────────────────────────────────────────
def _build_graph_html(fn, fe):
    """Build a pyvis HTML string with correct layout settings."""
    from pyvis.network import Network
    import tempfile

    net = Network(height="560px", width="100%", bgcolor="#0d0c1a",
                  font_color="#ffffff", directed=True)

    net.set_options("""{
      "nodes": {
        "font": {"size": 12, "color": "#ffffff", "strokeWidth": 2, "strokeColor": "#0d0c1a"},
        "borderWidth": 2,
        "borderWidthSelected": 4,
        "shadow": {"enabled": true, "size": 6, "color": "rgba(0,0,0,0.6)"}
      },
      "edges": {
        "arrows": {"to": {"enabled": true, "scaleFactor": 0.5}},
        "smooth": {"enabled": true, "type": "dynamic"},
        "width": 1.5,
        "selectionWidth": 3,
        "hoverWidth": 2.5,
        "font": {"size": 0}
      },
      "physics": {
        "solver": "barnesHut",
        "barnesHut": {
          "gravitationalConstant": -9000,
          "centralGravity": 0.25,
          "springLength": 170,
          "springConstant": 0.03,
          "damping": 0.1,
          "avoidOverlap": 1
        },
        "stabilization": {"enabled": true, "iterations": 300, "fit": true}
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 120,
        "navigationButtons": false,
        "keyboard": false,
        "zoomView": true
      }
    }""")

    for n in fn:
        color  = TYPE_COLORS.get(n["type"], "#94a3b8")
        size   = 30 if n["priority"] == "high" else 22 if n["priority"] == "medium" else 15
        border = "#ffffff" if n["status"] == "active" else "#64748b"
        label  = n["name"] if len(n["name"]) <= 20 else n["name"][:18] + "…"
        hover  = (f"<b>{n['name']}</b><br>"
                  f"Type: {n['type']}<br>Status: {n['status']}<br>Priority: {n['priority']}")
        net.add_node(n["name"], label=label, color={"background": color, "border": border},
                     size=size, title=hover, font={"color": "#ffffff"})

    for e in fe:
        edge_color = REL_COLORS.get(e["rel_type"], "#64748b")
        net.add_edge(e["source"], e["target"],
                     color={"color": edge_color, "highlight": "#ffffff", "hover": "#ffffff"},
                     title=f"<b>{e['rel_type']}</b>")  # label on hover only

    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        fname = f.name
    net.save_graph(fname)
    html = open(fname, encoding="utf-8").read()
    os.unlink(fname)

    # Inject: auto-fit after stabilisation + disable physics to lock positions
    fit_js = """
<script>
document.addEventListener("DOMContentLoaded", function() {
  var check = setInterval(function() {
    if (typeof network !== 'undefined') {
      clearInterval(check);
      network.on("stabilizationIterationsDone", function() {
        network.setOptions({physics: {enabled: false}});
        network.fit({animation: {duration: 700, easingFunction: "easeInOutQuad"}});
      });
    }
  }, 100);
});
</script>
"""
    html = html.replace("</body>", fit_js + "</body>")
    return html


def tab_graph():
    st.markdown("## 🔮 Knowledge Graph")

    nodes, edges = get_graph_data()

    # ── Filters row ───────────────────────────────────────────────────────────
    fc1, fc2, fc3 = st.columns([2, 2, 2])
    with fc1:
        type_filter = st.multiselect("Node types",
            options=["Goal","Project","Decision","Constraint","Resource","Idea"],
            default=["Goal","Project","Decision","Constraint","Resource","Idea"],
            key="gf_types")
    with fc2:
        status_filter = st.multiselect("Status",
            options=["active","dormant","blocked","completed"],
            default=["active","blocked","dormant"],
            key="gf_status")
    with fc3:
        goal_names = sorted(n["name"] for n in nodes if n["type"] == "Goal")
        focus = st.selectbox("🎯 Focus on a Goal",
            options=["(Show all)"] + goal_names, key="gf_focus")

    # ── Filter nodes ──────────────────────────────────────────────────────────
    fn = [n for n in nodes if n["type"] in type_filter and n["status"] in status_filter]

    if focus != "(Show all)":
        connected = {focus}
        for e in edges:
            if e["source"] == focus:
                connected.add(e["target"])
            elif e["target"] == focus:
                connected.add(e["source"])
        fn = [n for n in fn if n["name"] in connected]
        if not any(n["name"] == focus for n in fn):
            # ensure the focused goal node is always present even if filtered by type/status
            focus_node = next((n for n in nodes if n["name"] == focus), None)
            if focus_node:
                fn.insert(0, focus_node)

    fn_names = {n["name"] for n in fn}
    fe = [e for e in edges if e["source"] in fn_names and e["target"] in fn_names]

    # ── Render graph ──────────────────────────────────────────────────────────
    try:
        import pyvis  # noqa: just check availability
        html_content = _build_graph_html(fn, fe)
        st.components.v1.html(html_content, height=580)
    except ImportError:
        st.info("Run `pip install pyvis` for the interactive graph.")
        for n in fn:
            c = TYPE_COLORS.get(n["type"], "#94a3b8")
            st.markdown(
                f"{PRI_ICON.get(n['priority'],'⚪')} "
                f"<span style='color:{c}'>[{n['type']}]</span> **{n['name']}** "
                f"{STATUS_ICON.get(n['status'],'?')}",
                unsafe_allow_html=True)

    # ── Legend ────────────────────────────────────────────────────────────────
    st.markdown("---")
    type_swatches = "".join(
        f'<div class="legend-item">'
        f'<div class="legend-swatch" style="background:{c}"></div>{t}</div>'
        for t, c in TYPE_COLORS.items()
    )
    rel_swatches = "".join(
        f'<div class="legend-item">'
        f'<div class="legend-line" style="background:{c}"></div>{r}</div>'
        for r, c in REL_COLORS.items()
    )
    st.markdown(
        f'<div class="legend-row">'
        f'<span style="font-size:0.75rem;color:#6366f1;font-weight:700;text-transform:uppercase;letter-spacing:1px">Nodes</span>'
        f'{type_swatches}'
        f'<span style="font-size:0.75rem;color:#6366f1;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-left:1rem">Edges</span>'
        f'{rel_swatches}'
        f'</div>'
        f'<div style="font-size:0.75rem;color:#64748b;margin-top:0.25rem">'
        f'Node size = priority · Solid border = active · Faded border = dormant · '
        f'Hover edges to see relationship type</div>',
        unsafe_allow_html=True)

    # ── Entity table ──────────────────────────────────────────────────────────
    st.divider()
    st.markdown('<p class="section-title">All Entities</p>', unsafe_allow_html=True)
    entities = get_all_entities()
    grouped = {}
    for e in entities:
        grouped.setdefault(e["type"], []).append(e)

    for t, items in grouped.items():
        with st.expander(f"{t}s — {len(items)}"):
            for e in items:
                si = STATUS_ICON.get(e["status"], "?")
                pi = PRI_ICON.get(e["priority"], "⚪")
                st.markdown(
                    f"{pi} {si} **{e['name']}**  \n"
                    f"<small style='color:#64748b'>{e['description']}</small>",
                    unsafe_allow_html=True)

# ── Tab: Add Context ──────────────────────────────────────────────────────────
def tab_add():
    st.markdown("## ➕ Add New Context")
    st.markdown(
        "Drop a journal entry, voice note, email, or any observation. "
        "LifeWeave extracts knowledge, updates the graph, and shows you what changes.")

    col1, col2 = st.columns([3, 1])
    with col2:
        source_type = st.selectbox("Source", options=["Journal","Voice Note","Meeting Notes",
            "Email","Weekly Review","Book Note","Project Note","Reflection","Other"])
        fragment_date = st.date_input("Date", value=date.today())

    with col1:
        content = st.text_area("Content", placeholder=(
            "Example: 'Got a call from a potential client today. They want a 6-month engagement "
            "starting February at €12,000 total. This would be a game-changer but conflicts with "
            "the Thomas project timeline. I'd need to decide by next Friday…'"),
            height=180)

    if st.button("⚡ Process & Add to Knowledge Base", type="primary", use_container_width=True):
        if not content.strip():
            st.error("Please add some content first.")
            return

        with st.spinner("Claude is extracting knowledge…"):
            extracted = extract_entities(content, source_type, str(fragment_date))

        entities_found = extracted.get("entities", [])
        rels_found     = extracted.get("relationships", [])

        # Show extraction results
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown('<p class="section-title">🧠 Extracted Entities</p>', unsafe_allow_html=True)
            for e in entities_found:
                tc = TYPE_COLORS.get(e["type"], "#94a3b8")
                pi = PRI_ICON.get(e["priority"], "⚪")
                st.markdown(f"""
                <div class="card" style="border-left:3px solid {tc}">
                  {pi} <strong>{e['name']}</strong>
                  <span class="chip chip-{e['type']}">{e['type']}</span><br>
                  <small style="color:#94a3b8">{e['description']}</small>
                </div>""", unsafe_allow_html=True)

        with col_b:
            st.markdown('<p class="section-title">🔗 Discovered Relationships</p>', unsafe_allow_html=True)
            if rels_found:
                for r in rels_found:
                    rc = REL_COLORS.get(r["type"], "#94a3b8")
                    st.markdown(f"""
                    <div style="margin:0.4rem 0; padding:0.4rem 0.75rem; background:#12111f; border-radius:6px">
                      <small><strong>{r['from']}</strong></small><br>
                      <small style="color:{rc}; padding-left:0.75rem">↓ {r['type']}</small><br>
                      <small><strong>{r['to']}</strong></small>
                    </div>""", unsafe_allow_html=True)
            else:
                st.caption("No relationships found.")

        # Persist to Neo4j
        with st.spinner("Writing to knowledge graph…"):
            fid = str(uuid.uuid4())[:8]
            add_fragment(fid, source_type, str(fragment_date), content)
            for e in entities_found:
                add_entity(e["name"], e["type"], e["description"], e["status"], e["priority"])
                link_fragment_to_entity(fid, e["name"])
            for r in rels_found:
                try:
                    add_entity_relationship(r["from"], r["to"], r["type"])
                except Exception:
                    pass

        # Impact analysis
        with st.spinner("Analysing roadmap impact…"):
            context = get_full_context_for_llm()
            impact  = generate_impact_analysis(content, context)

        st.divider()
        st.markdown('<p class="section-title">📊 Roadmap Impact</p>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card-insight">
        {impact.replace(chr(10), "<br>")}
        </div>""", unsafe_allow_html=True)

        # Invalidate caches
        for k in ["roadmap_cache", "guidance_cache"]:
            st.session_state.pop(k, None)

        st.success(f"✓ Fragment saved · {len(entities_found)} entities extracted · "
                   f"{len(rels_found)} relationships added · Roadmap will regenerate on next view.")

        # Show fragment history
        st.divider()
        st.markdown('<p class="section-title">📚 All Fragments ({} total)</p>'.format(
            get_fragment_count()), unsafe_allow_html=True)
        for f in get_all_fragments()[:5]:
            icon = SRC_ICON.get(f["source_type"], "📝")
            with st.expander(f"{icon} [{f['date']}] {f['source_type']}"):
                st.markdown(f["content"])

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    init()

    st.markdown("""
    <div class="lw-header">
      <h1>🕸️ LifeWeave</h1>
      <p>Personal intelligence system — transforming fragmented knowledge into an evolving life guide</p>
    </div>""", unsafe_allow_html=True)

    sidebar()

    t1, t2, t3, t4 = st.tabs([
        "🗺️  My Roadmap",
        "🌅  Today's Guidance",
        "🔮  Knowledge Graph",
        "➕  Add New Context",
    ])

    with t1: tab_roadmap()
    with t2: tab_guidance()
    with t3: tab_graph()
    with t4: tab_add()


if __name__ == "__main__":
    main()
