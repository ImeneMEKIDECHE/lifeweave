# LifeWeave

**What becomes possible when everything you know comes together?**

LifeWeave turns accumulated knowledge into human possibilities. It connects fragmented
experiences, ambitions, capabilities, resources, decisions and discoveries to reveal
opportunities that were previously invisible — using a Relate graph database and
deterministic multi-hop traversal.

---

## [Open the live atlas](https://lifeweave-atlas.onrender.com/)

No signup or credentials required. Open Nora’s latest note and choose **Weave into the atlas**. Follow the voice idea back to 2022, then explore what would change if Nora had more time.

The [free Render service](https://render.com/docs/free) can take about a minute to wake after 15 minutes idle. The [Relate seed](fixtures/nora-atlas.rl) ships with every build. Public session progress can reset when the service sleeps, restarts or redeploys. The local version keeps session files across restarts.

## Run the submission atlas

Use CPython 3.14 in the repository root. No API credentials are required.

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-atlas.txt
.venv/bin/python -m unittest discover
.venv/bin/python atlas.py
```

Open [Nora’s atlas](http://127.0.0.1:8504/). Select an ambition, read its source, then weave in the latest journal entry. The entry is pre-mapped. Relate supplies the evidence paths used for discovery and the blocker data used for future previews.

For an optional local-only **Weave something new** preview with Claude, see [live intake](ATLAS.md#optional-local-claude-intake). Paid extraction is disabled in the public demo.

See [the atlas guide](ATLAS.md) for the walkthrough, persistent fixture, architecture, limits, deployment and verification. The remaining sections describe the earlier Streamlit editions. DEMO.md, STATUS.md and DEVPOST.md are historical material for those editions.

## Earlier Streamlit editions

**Submission:** Relate by Neo4j Hackathon, December 2026

### Primary demo — The possibilities we leave behind

LifeWeave connects fragmented personal knowledge — journal notes, emails, conversations,
professional logs — and finds what a new discovery changes across all of it.

**The signature demonstration (Nora scenario):** a voice-first idea for isolated elderly
people, abandoned in 2022 as technically impossible, has no remaining recorded blockers after a
December 2026 discovery about accessible voice AI — via a 2-hop graph path with full
evidence provenance. Two larger projects become partially possible. One 2022 assumption is
contradicted. All connections found by Relate traversal, not LLM inference.

### What it does

When a new discovery note is ingested, the engine traverses the knowledge graph to find
which existing projects, constraints and dormant ideas are affected — using bounded
multi-hop Cypher paths through a Relate embedded graph database.

**Streamlit entry point:** `app_lifeweave.py` (port 8503) — human scenario, editorial UI.
**Secondary:** `app_research.py` (port 8502) — scientific quantum imaging scenario,
technical graph view, same engine.

### Use case

Someone accumulates knowledge across years — notes, skills, contacts, decisions, blockers.
A new discovery arrives. The question: **what does this change?**
Which previously blocked ideas become possible? Which assumptions are contradicted?
What is the highest-leverage next action?

LifeWeave answers that question by traversing the knowledge graph — not by asking an LLM
to guess.

### How it uses Relate

**Mode:** single-file embedded graph (Relate's default mode — no server, no network).

**Why this mode:** the application runs entirely locally, with no external infrastructure.
One Python process connects to one `.rl` file on disk. Judges can clone the repository
and run the demo without any database server or cloud credentials.

**What the graph models:**

| Node label | Description |
|-----------|-------------|
| `KAtom` | A discrete knowledge unit. Type is one of: `Fact`, `Idea`, `Project`, `Constraint`, `Decision`, `Resource`. Carries: `status`, `domain`, `confidence`, `is_inferred`. |
| `Source` | A raw source document that produced knowledge atoms. |

| Relationship | Direction | Meaning |
|-------------|-----------|---------|
| `BLOCKS` | `KAtom → KAtom` | A prevents B from progressing |
| `ENABLES` | `KAtom → KAtom` | A resolves or unlocks B |
| `CONTRADICTS` | `KAtom → KAtom` | A is factually inconsistent with B |
| `DEPENDS_ON` | `KAtom → KAtom` | A requires B |
| `RELATED_TO` | `KAtom → KAtom` | Semantic connection (weak/inferred) |
| `SUPERSEDES` | `KAtom → KAtom` | A replaces B |
| `MENTIONS` | `Source → KAtom` | Provenance: source produced this atom |

**Core Cypher pattern** (multi-hop feasibility traversal):
```cypher
MATCH p=(a:KAtom {id: $id})-[*1..3]->(b:KAtom)
RETURN nodes(p) AS ns, relationships(p) AS rs,
       b.id AS end_id, b.status AS end_status
```

**Where the data lives:**

| File | Contents |
|------|----------|
| `lifeweave_nora.rl` | **Streamlit demo store** — Nora personal scenario, pre-discovery state (13 KAtoms, 5 sources) |
| `lifeweave_research.rl` | **Secondary demo store** — quantum imaging scenario, pre-discovery state (14 KAtoms, 5 sources) |

Both are committed in pre-discovery state. The apps read from and write to these files at runtime.

### Setup and run

> **No Anthropic API key required** for the core demo.
> An API key enables optional LLM narrative synthesis and free-text ingestion only.

```bash
git clone https://github.com/ImeneMEKIDECHE/lifeweave.git
cd lifeweave
pip install -r requirements.txt    # includes relate-db==1.6.0

# PRIMARY: Human scenario — Nora (editorial UI)
streamlit run app_lifeweave.py --server.port 8503

# SECONDARY: Scientific scenario — quantum imaging (technical graph view)
streamlit run app_research.py --server.port 8502

# Optional: enable LLM narrative synthesis
export ANTHROPIC_API_KEY="sk-ant-..."
streamlit run app_lifeweave.py --server.port 8503

# Public demo mode
LIFEWEAVE_PUBLIC=1 streamlit run app_lifeweave.py --server.port 8503

# Run all 23 tests (no API key needed)
python3 -m pytest tests/test_impact.py -v
```

**Primary demo sequence (Nora — no API key):**
1. App loads at `http://localhost:8503` — Discover tab, 13 atoms, pre-discovery state
2. Click "See what changed" — graph traversal finds 6 impacts
3. Read: Multilingual Voice Navigation (fully actionable), two projects (partially possible)
4. Explore tab — step-by-step evidence paths, remaining constraints
5. Under the Hood — run 23 tests

**Secondary demo sequence (scientific — no API key):**
1. `http://localhost:8502` — Knowledge Graph tab, 14 atoms, MedQuantum = infeasible
2. Ingest Discovery — Load Demo Discovery — Extract & Analyse Impact
3. Impact Analysis — FEASIBILITY_CHANGE, CONSTRAINT_RESOLVED, CONTRADICTION cards
4. Validation — Run Tests — 23 pass

> **All data in the Research Mode demo is entirely synthetic.** All organisations,
> people, numerical findings, and projects are fictional.

### Research Mode — Key files

| File | Role |
|------|------|
| `lifeweave_research.rl` | **Persistent Relate store** — committed, pre-seeded, synthetic |
| `relate_graph.py` | Relate engine: KAtom/Source nodes, multi-hop Cypher traversal |
| `impact_engine.py` | Deterministic impact classifier (no LLM for path finding) |
| `demo_researcher.py` | Reproducible synthetic quantum imaging scenario |
| `llm_research.py` | Claude for atom extraction + narrative synthesis only |
| `app_research.py` | Standalone Streamlit UI (4 tabs), port 8502 |
| `tests/test_impact.py` | 23 tests: multi-hop, contradiction, persistence, provenance |

### Relate package

The embedded graph engine is published as `relate-db` on PyPI (not `relate`).
Import as `import relate` once installed.  Tested on `relate-db==1.6.0`.

---

> **⚠️ Demo dataset notice:** All knowledge fragments, entities, goals, projects, people, and figures in this application are entirely fictional and generated for demonstration purposes. Any resemblance to real persons, organisations, or situations is coincidental.

## 🌐 Live Demo (Personal App — original entry)

Demo runs on a live Neo4j Aura graph with 15 synthetic knowledge fragments and 33 entities pre-loaded.

---

## The Problem

Personal knowledge is fragmented across journals, voice notes, emails, meeting notes, and book annotations. Each fragment exists in isolation. The result: forgotten opportunities, invisible blockers, decisions made without awareness of dependencies, and goals that slowly drift out of focus.

No existing tool reasons *across* your knowledge — connecting a dormant idea to an active resource, tracing why a goal is blocked three levels deep, or telling you what changed when you add a new constraint.

---

## Product Vision

LifeWeave is a personal intelligence layer, not a note-taking app. It:

1. **Preserves** every fragment as a source of truth (no destructive summarization)
2. **Extracts** structured knowledge (entities + relationships) using Claude
3. **Persists** that knowledge as a graph in Neo4j — including temporal history
4. **Reasons** over the graph with Cypher queries to find blockers, opportunities, and dependencies
5. **Guides** daily action with Claude-generated roadmaps and briefings grounded in your actual graph

The key demo: **adding a new constraint or opportunity visibly changes the roadmap without losing any prior knowledge.**

---

## Architecture

```mermaid
flowchart TD
    subgraph INPUT["📥 Knowledge Sources"]
        F1[Journal Entry]
        F2[Voice Note]
        F3[Meeting Notes]
        F4[Email / Draft]
        F5[Weekly Review]
    end

    subgraph LAYER1["Layer 1 — Personal Knowledge Engine"]
        E[Claude Haiku\nEntity Extraction]
        N[(Neo4j Aura\nKnowledge Graph)]
        F1 & F2 & F3 & F4 & F5 --> E
        E -->|"JSON: entities + relationships"| N
    end

    subgraph LAYER2["Layer 2 — Personal Intelligence Engine"]
        Q[Cypher Queries\nGraph Reasoning]
        N --> Q
        Q -->|"Blockers, opportunities,\ndependencies, decisions"| CTX[Context Object]
    end

    subgraph LAYER3["Layer 3 — Life Guidance Engine"]
        R[Claude Haiku\nRoadmap Generator]
        G[Claude Haiku\nDaily Guidance]
        I[Claude Haiku\nImpact Analyser]
        CTX --> R & G & I
    end

    subgraph UI["🖥️ Streamlit Interface"]
        T1[🗺️ My Roadmap]
        T2[🌅 Today's Guidance]
        T3[🔮 Knowledge Graph]
        T4[➕ Add New Context]
        R --> T1
        G --> T2
        N --> T3
        I --> T4
    end
```

---

## Neo4j Data Model

### Node types

| Label | Properties | Description |
|---|---|---|
| `Fragment` | `id`, `source_type`, `date`, `content`, `ingested_at` | Raw source — never modified after ingestion |
| `Entity` | `name`, `type`, `description`, `status`, `priority`, `updated_at` | Extracted knowledge unit |

### Entity types (`:Entity.type`)

| Type | Meaning |
|---|---|
| `Goal` | Desired outcome |
| `Project` | Specific initiative with actions |
| `Decision` | A choice that needs to be made or was made |
| `Constraint` | A limitation, fear, or blocker |
| `Resource` | Skill, person, tool, opportunity, or money |
| `Idea` | Not yet committed to — dormant potential |

### Relationship types

| Relationship | Direction | Meaning |
|---|---|---|
| `MENTIONS` | `(Fragment)→(Entity)` | Source traceability — links raw fragment to extracted entity |
| `BLOCKS` | `(Entity)→(Entity)` | A constraint or state preventing another entity |
| `ENABLES` | `(Entity)→(Entity)` | Completing one thing unlocks another |
| `DEPENDS_ON` | `(Entity)→(Entity)` | Hard prerequisite — must happen first |
| `RELATED_TO` | `(Entity)→(Entity)` | Semantic connection without hard dependency |

### Key Cypher patterns

```cypher
-- Find what is actively blocking high-priority goals
MATCH (blocker:Entity)-[:BLOCKS]->(blocked:Entity)
WHERE blocker.status = 'active'
RETURN blocker.name, blocked.name, blocked.priority
ORDER BY CASE blocked.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END

-- Surface dormant ideas connected to active resources
MATCH (resource:Entity {status:'active'})--(idea:Entity {status:'dormant'})
WHERE idea.type IN ['Idea','Goal','Project']
WITH idea, collect(DISTINCT resource.name) AS resources
RETURN idea.name, resources

-- Find high-leverage actions (enable the most high-priority outcomes)
MATCH (enabler:Entity)-[:ENABLES]->(target:Entity {priority:'high'})
WITH enabler, count(target) AS impact, collect(target.name) AS targets
RETURN enabler.name, impact, targets
ORDER BY impact DESC
```

---

## AI Reasoning Workflow

### 1. Entity Extraction (on every new fragment)

```
Text fragment (any source, any date)
    ↓
Claude Haiku prompt: structured extraction
    ↓
JSON: { entities: [{name, type, description, status, priority}],
        relationships: [{from, to, type, description}] }
    ↓
Neo4j MERGE (idempotent — preserves history, never deletes)
```

Claude is instructed to use short memorable names (2–5 words) and follow strict type/status/priority enums, ensuring consistent graph schema even from freeform text.

### 2. Graph-Based Reasoning (before every roadmap/guidance generation)

```
Cypher queries pull:
  - All entities grouped by type + status
  - All relationships (BLOCKS / ENABLES / DEPENDS_ON / RELATED_TO)
  - Active blockers with their downstream impact
  - Dormant opportunities connected to active resources
  - Pending decisions
  - 5 most recent fragments
    ↓
Compiled into a structured plain-text context object
```

No vector search. No embeddings. Pure graph traversal — relationships are explicit and human-readable.

### 3. Guidance Generation

```
Context object → Claude Haiku → Roadmap (This Week / Next Month / 3-Month Horizon / Critical Path / Risks)
Context object → Claude Haiku → Daily Brief (#1 Priority / 3 Actions / What to Protect / Hidden Opportunity)
New fragment + context → Claude Haiku → Impact Analysis (what changed, priority shifts, immediate action)
```

All outputs reference actual entity names from the graph — no hallucinated goals or invented actions.

---

## Demo Scenario

The app loads with **15 pre-seeded synthetic fragments** spanning September–December 2026, representing a fictional software engineer transitioning to independent consulting:

| Date | Source | Key content |
|---|---|---|
| Sep 1 | Journal | Decides to go independent by end of next year |
| Sep 10 | Voice Note | YouTube channel idea — but zero audience today |
| Sep 18 | Meeting Notes | Jordan proposes a joint workshop series |
| Oct 12 | Email Draft | $6000 audit proposal unsent for 3 weeks |
| Nov 25 | Voice Note | Insight: visibility avoidance is the central blocker |
| Dec 1 | Email | Former colleague Alex offers a $9000 freelance project |
| Dec 7 | Reflection | Remote work trip contingent on first retainer client |

**The key demo** — go to **"Add New Context"** and paste:

> *"I just received a $14,000 contract offer starting February, but it overlaps with Alex's project timeline. The client needs an answer by Friday."*

Observe: Claude extracts entities and relationships, the graph updates, and the impact analysis shows exactly which existing goals are affected, what moves up in priority, and the one action to take right now.

---

## Installation

### Prerequisites

- Python 3.11+
- A [Neo4j Aura Free](https://neo4j.com/cloud/aura/) instance
- An [Anthropic API key](https://console.anthropic.com/)

### Setup

```bash
git clone https://github.com/imenemekideche/lifeweave.git
cd lifeweave
pip install -r requirements.txt
```

### Credentials

Create a `.env`-style file or export environment variables. The app reads credentials from two sources:

**Neo4j** — place your Aura credentials file at:
```
~/Downloads/Neo4j-<instance-id>-Created-<date>.txt
```
(The file downloaded automatically when creating an Aura instance.)

**Anthropic** — set in your shell:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Run

```bash
streamlit run app.py
```

The first run seeds the Neo4j database with synthetic demo data automatically.

### Public mode (hides the Reset button)

```bash
LIFEWEAVE_PUBLIC=1 streamlit run app.py
```

---

## Technologies

| Component | Technology | Role |
|---|---|---|
| Graph database | [Neo4j Aura Free](https://neo4j.com/cloud/aura/) | Persistent knowledge graph with relationships |
| LLM | [Claude Haiku 4.5](https://anthropic.com/) via Anthropic API | Entity extraction, roadmap and guidance generation |
| UI framework | [Streamlit](https://streamlit.io/) | Interactive web interface |
| Graph visualization | [Pyvis](https://pyvis.readthedocs.io/) + vis.js | Interactive knowledge graph with Cloudflare QUIC tunnel |
| Python Neo4j driver | [neo4j-driver](https://neo4j.com/docs/python-manual/current/) | Bolt protocol connection to Aura |
| Tunneling (demo) | [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/) | Public HTTPS without infrastructure |

---

## Current Limitations

- **Single user** — no authentication. The public demo is read-only (Reset is disabled via `LIFEWEAVE_PUBLIC=1`).
- **Session-scoped cache** — roadmap and guidance are generated once per session. Adding new context invalidates the cache and triggers regeneration on next view.
- **Tunnel uptime** — the live demo runs on a Cloudflare quick tunnel (no SLA). If unavailable, run locally.
- **No conflict detection** — when two fragments produce the same entity name with different types, the last write wins (Neo4j `MERGE` on name).
- **English-optimized prompts** — Claude extraction prompts are in English; non-English fragments will still work but entity names may be inconsistently cased.
- **No authentication on Neo4j** — credentials are loaded from a local file path and environment variable, suitable for personal/demo use only.

---

## Project Structure

```
lifeweave/
├── app.py            # Streamlit UI — 4 tabs: Roadmap, Guidance, Graph, Add Context
├── config.py         # Credential loader (Aura file + env var, never commits secrets)
├── graph.py          # Neo4j driver, schema setup, CRUD operations
├── intelligence.py   # Cypher queries: blockers, opportunities, dependencies, context
├── llm.py            # Claude calls: extraction, roadmap, guidance, impact analysis
├── seed.py           # 15 synthetic fragments + 33 entities + 32 relationships
├── requirements.txt
└── .gitignore        # Excludes all credentials and Aura files
```

---

## Built at

Hackathon project — December 2026.
Stack: Neo4j · Anthropic Claude · Streamlit · Python.
