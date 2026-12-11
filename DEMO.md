# LifeWeave Research Mode — 90-Second Demo Script

> For judges: every impact shown is computed by deterministic Relate graph traversal.
> No LLM is involved in path finding. All paths are inspectable.

---

## Setup (before recording)

```bash
export ANTHROPIC_API_KEY=sk-ant-...
streamlit run app_research.py --server.port 8502
```

Browser: `http://localhost:8502`

---

## Timed Narration

### [0:00–0:10] — Hook

**Screen:** App loads. Sidebar shows "0 atoms / 0 sources".

**Narration:**
> "In research, discoveries don't happen in isolation. A finding in one field can unblock
> a stalled project in another — but only if someone connects the dots.
> LifeWeave Research Mode does that automatically, using a live knowledge graph."

---

### [0:10–0:25] — Seed the graph

**Action:** Click **"Seed Demo Graph"** in sidebar.

**Screen:** Graph tab shows 14 KAtom nodes. `MedQuantum Project` node is red (infeasible).
Sidebar: "14 atoms / 5 sources".

**Narration:**
> "We load a research landscape: 14 knowledge atoms across quantum physics, medical imaging,
> and regulatory compliance. The MedQuantum imaging project is flagged infeasible —
> blocked by three hard constraints: cryogenic cooling, error rate limits, and FDA approval.
> The project was abandoned in 2024."

---

### [0:25–0:45] — Ingest a new discovery

**Action:** Click **⚡ Ingest Discovery** tab → click **"Load Demo Discovery"**.

**Screen:** Text box fills with the Nature Physics 2026 abstract about room-temperature
quantum coherence via diamond NV centers.

**Action:** Click **"Ingest & Analyse"**.

**Screen:** Progress: "Extracting atoms… Analysing impact…"
Result: 3 new atoms extracted, 6 relationships added, 3 impacts detected.

**Narration:**
> "We ingest a new paper: room-temperature quantum coherence via diamond NV centers.
> Claude extracts 3 knowledge atoms. The graph engine then runs bounded multi-hop traversal —
> pure Relate Cypher, no LLM — to find what this discovery touches."

---

### [0:45–1:05] — Inspect the impacts

**Action:** Click **📊 Impact Analysis** tab.

**Screen:** Three impact cards:

```
⚡ FEASIBILITY_CHANGE  ·  MedQuantum Project (P001)
   infeasible → feasible
   Path: NV Centers (F005) —[ENABLES]→ Cryogenic Cooling (C001) —[BLOCKS]→ MedQuantum Project

🔓 CONSTRAINT_RESOLVED  ·  Coherence Error Rate (C002)
   active → resolved
   Path: Error Rate 8.3×10⁻⁸ (F006) —[ENABLES]→ Coherence Error Rate

⚠️ CONTRADICTION  ·  Cryogenic Requirement Absolute (F001)
   Path: NV Centers (F005) —[CONTRADICTS]→ Cryogenic Requirement Absolute
```

**Narration:**
> "Three impacts, each with a full evidence path. The MedQuantum project — abandoned for
> two years — is now feasible. The error rate constraint is resolved. And a core assumption
> from 2022 is flagged as contradicted. One constraint remains: FDA Class II approval."

---

### [1:05–1:15] — LLM narrative

**Action:** Click **"Generate Full Narrative"**.

**Screen:** A concise markdown synthesis appears, grounded in the graph evidence.

**Narration:**
> "Claude synthesises a plain-language briefing — but only after the graph finds the paths.
> The narrative can't hallucinate connections that aren't in the graph."

---

### [1:15–1:30] — Validation

**Action:** Click **🧪 Validation** tab → **"Run All Tests"**.

**Screen:** 17 green checkmarks. Table appears:

| Search method | Can find MedQuantum? | Evidence |
|---------------|----------------------|----------|
| Text search   | ❌ No                | No shared keywords |
| Graph (3-hop) | ✅ Yes               | NV Centers → C001 → P001 |

**Narration:**
> "17 tests pass. The last row is the core argument: text search cannot find the project,
> because 'diamond NV centers' and 'MedQuantum' share no keywords.
> Only the graph knows they're connected. That's what Relate enables."

---

### [1:30] — End card

**Screen:** Graph tab with gold starred new nodes, green changed nodes, red remaining constraint.

**Narration:**
> "LifeWeave Research Mode: a knowledge graph that finds the impact of every new discovery,
> across domains, across time — powered by Relate."

---

## Key Talking Points for Judges

1. **Relate is the engine, not a store.** Variable-length Cypher `[*1..3]` with `nodes(p)` / `relationships(p)` does the traversal. No vector search, no fuzzy matching.

2. **Zero hallucination on path finding.** LLM runs twice: atom extraction + narrative. Everything in between is deterministic Cypher.

3. **Inspectable evidence.** Every impact card shows the exact relationship chain that produced it. Judges can verify any claim by reading the graph.

4. **Idempotent ingestion.** Ingest the same paper twice — the graph state doesn't change. Tested in T5.

5. **Text search comparison.** The benchmark tab shows the case text search can never make: a 3-hop cross-domain connection with zero lexical overlap.

---

## Fallback (if Streamlit is unavailable)

Run from terminal:

```bash
python3 demo_researcher.py
```

This seeds the graph, ingests the new discovery, and prints all impacts to stdout without any UI.
