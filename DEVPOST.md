# DEVPOST — LifeWeave Research Mode

> **Hackathon:** Relate by Neo4j Hackathon, December 2026
> **Branch:** `hackathon`
> **Repository:** https://github.com/ImeneMEKIDECHE/lifeweave/tree/hackathon

---

## Inspiration

Research discoveries don't happen in isolation. A finding in quantum physics can unblock
a stalled medical imaging project — but only if someone connects the dots across years of
archived documents. Manual literature review can't scale. Text search lacks the structural
knowledge to reason over multi-hop dependencies. Existing knowledge management tools store
information but don't reason over it.

The question: **can a graph engine automatically detect when new knowledge changes the
feasibility of something that was previously blocked?**

---

## What it does

LifeWeave Research Mode ingests research documents, extracts structured knowledge atoms
(Facts, Constraints, Projects, Decisions, Resources, Ideas), stores them as a graph in
Relate, then runs bounded multi-hop Cypher traversal to find every piece of existing
knowledge that is affected.

**The signature result:** a quantum medical imaging project abandoned in 2024 as *infeasible*
is detected as *partially feasible* after a 2026 paper is ingested — via a 2-hop graph path
with full typed evidence:

```
Diamond NV Centers Coherent at 300K
  →[ENABLES]→ Cryogenic Infrastructure Hospital Incompatibility
  →[BLOCKS]→  MedQuantum — Quantum-Enhanced Medical Imaging
```

One constraint (FDA Class III certification) remains unresolved. The system correctly
reports `partially-feasible`, not `feasible`. It never overstates.

**Impact types detected:**
- `FEASIBILITY_CHANGE` — a blocking constraint is addressed; partial vs full distinguished
- `CONSTRAINT_RESOLVED` — an active constraint is directly addressed (1–2 hops)
- `CONTRADICTION` — new fact is inconsistent with an existing fact
- `OPPORTUNITY` — dormant resource or idea connected to now-enabled paths

---

## How we built it

### Relate as the primary engine

Relate is not a cache — it **is** the graph engine. Every critical operation uses native Cypher:

```cypher
-- Multi-hop feasibility traversal (the core)
MATCH p=(a:KAtom {id: $id})-[*1..3]->(b:KAtom)
RETURN nodes(p) AS ns, relationships(p) AS rs,
       b.id AS end_id, b.name AS end_name, b.type AS end_type,
       b.status AS end_status

-- Remaining constraint check (single-hop, deterministic)
MATCH (blocker:KAtom)-[:BLOCKS]->(target:KAtom {id: $id})
RETURN blocker.id AS id, blocker.name AS name, blocker.status AS status

-- Source provenance (who produced this knowledge atom?)
MATCH (s:Source)-[:MENTIONS]->(k:KAtom {id: $id})
RETURN s.id AS id, s.title AS title LIMIT 1
```

### Division of labour

| Component | Technology | Role |
|-----------|-----------|------|
| Graph engine | `relate-db==1.6.0` | Node/edge storage, variable-length path traversal |
| Impact classification | Python (rule-based) | FEASIBILITY_CHANGE, CONSTRAINT_RESOLVED, etc. |
| Atom extraction | Claude Haiku (LLM) | Converts free text → structured JSON — **not** used for path finding |
| Impact narrative | Claude Haiku (LLM) | Human-readable synthesis of graph-found paths — optional |
| UI | Streamlit | 4-tab interface (Graph, Ingest, Impact, Validation) |
| Graph visualisation | Pyvis | Interactive node-edge canvas with before/after highlighting |

### Why no LLM for path finding

LLMs can suggest plausible connections — but they cannot guarantee structural correctness
or provide hop-by-hop evidence. Every impact card in this application shows the exact
typed relationship chain from the Relate graph. The claim is not "Claude thinks this is
related." The claim is "this path exists in the graph."

**Important caveat:** atom extraction via Claude is not deterministic and may contain
errors (wrong type classification, missed relationships, inaccurate content). Graphs built
from LLM extraction should be treated as probabilistic models, not ground truth.

---

## Challenges

**Relate's exclusive file lock.** `relate-db` holds an exclusive OS-level lock on the
`.rl` file. Only one process can connect at a time. Calling `close()` before every
reconnect is mandatory. This required redesigning the test isolation strategy
(each test class uses an in-memory connection, with explicit `close()` in persistence tests).

**Variable-length relationship filtering.** `MATCH (a)-[*1..3 {rel:'BLOCKS'}]->(b)`
silently returns empty — there is no `rel` property on relationship objects. The correct
pattern for BLOCKS is a single-hop explicit type: `MATCH (a)-[:BLOCKS]->(b)`.

**Partial vs global feasibility.** A graph model cannot prove global feasibility — it can
only show that modeled constraints are addressed. The `remaining_constraints` list shows
what the graph still sees as blocking, but the graph may be incomplete. Confidence scores
reflect this: 0.65 for partially-feasible (constraints remain), 0.82 for
"no modeled constraint remains" (which still does not imply global feasibility).

**Package name discrepancy.** The PyPI package is `relate-db`, not `relate`.
Import uses `import relate`. Pin `relate-db==1.6.0` in requirements.

---

## Accomplishments

- 23 automated tests covering multi-hop detection, constraint resolution, contradiction,
  duplicate ingestion, persistence, evidence provenance, false positives, depth limits,
  keyword baseline comparison, custom end-to-end ingestion, and inferred/observed
  distinction — all passing in 0.63 seconds
- Impact paths that text/keyword search cannot find (zero lexical overlap between trigger
  and affected entity)
- Full evidence provenance: every impact traces back to a named source document
- `is_inferred` flag distinguishes LLM-deduced relationships from explicitly stated facts
- Idempotent MERGE throughout — safe to ingest the same document multiple times
- Two separate DB files: `lifeweave_research.rl` (demo) and `lifeweave_memory.rl`
  (personal app) — no data leakage between modes

---

## What we learned

- Graph engines like Relate enable a category of queries that text search cannot: "what
  does this new fact affect, three structural steps away?" Text retrieval answers "what
  does this look like?" Graph traversal answers "what does this change?"
- Keyword search is a valid baseline, but the graph advantage is traceability, not just
  coverage. Even a perfect semantic search would not provide hop-by-hop evidence paths.
- LLM extraction and graph reasoning should be explicitly separated. Conflating them
  leads to overclaiming determinism.

---

## What's next

- Bidirectional traversal (what blocks the new atom, not just what it enables)
- User-defined graph schemas beyond the fixed KAtom type enum
- Multi-user collaboration with per-session graph isolation
- Semantic similarity for initial atom matching before Cypher traversal

---

## Technical validation

```
$ python3 -m pytest tests/test_impact.py -v
========================= 23 passed, 1 warning in 0.63s =========================
```

| Test class | Coverage | Result |
|------------|----------|--------|
| TestMultiHopImpact | 3-hop feasibility path detection | ✅ 3/3 |
| TestConstraintResolution | 2-hop constraint resolution | ✅ 2/2 |
| TestContradiction | 1-hop contradiction detection + scan | ✅ 3/3 |
| TestRemainingConstraints | Partial vs full feasibility | ✅ 1/1 |
| TestDuplicateIngestion | MERGE idempotency | ✅ 2/2 |
| TestPersistence | File DB close + reconnect | ✅ 1/1 |
| TestEvidenceProvenance | Source traceability via MENTIONS | ✅ 2/2 |
| TestFalsePositives | Isolated atom → 0 impacts | ✅ 1/1 |
| TestDepthLimit | max_hops=3 stops at correct depth | ✅ 1/1 |
| TestGraphVsTextRetrieval | Keyword baseline vs graph traversal | ✅ 1/1 |
| TestCustomIngestion | Non-demo dynamic atoms + negative control | ✅ 2/2 |
| TestInferredDistinction | is_inferred flag on nodes and edges | ✅ 4/4 |

---

## Setup

```bash
git clone https://github.com/ImeneMEKIDECHE/lifeweave.git
cd lifeweave
git checkout hackathon
pip install -r requirements.txt    # relate-db==1.6.0

export ANTHROPIC_API_KEY="sk-ant-..."
streamlit run app_research.py --server.port 8502

# Public demo mode (no mutations, no arbitrary LLM ingestion)
RESEARCH_MODE_PUBLIC=1 streamlit run app_research.py --server.port 8502
```

> **Synthetic data notice:** All organisations, people, numerical findings, research
> projects and sources in this demo are entirely fictional. Any resemblance to real
> entities is coincidental.

---

## Team

Solo project — Imène Mekideche
Stack: Relate (relate-db) · Anthropic Claude Haiku · Streamlit · Pyvis · Python 3.14
