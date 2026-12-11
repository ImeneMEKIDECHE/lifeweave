# LifeWeave Research Mode — 90-Second Demo Script

> **All data in this demo is entirely synthetic.** All organisations, people, numerical
> findings, sources and projects are fictional and generated for demonstration purposes.
>
> Graph path traversal is deterministic. LLM-based atom extraction is not deterministic
> and may contain extraction errors. Treat LLM-extracted content as probabilistic, not
> ground truth.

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

**Screen:** App loads. Synthetic data notice visible. Sidebar shows "0 atoms / 0 sources".

**Narration:**
> "In research, discoveries don't happen in isolation. A finding in one field can unblock
> a stalled project in another — but only if someone connects the dots.
> LifeWeave Research Mode does that automatically, using a live knowledge graph
> powered by Relate."

---

### [0:10–0:25] — Seed the graph

**Action:** Let the app auto-seed (or trigger manually via sidebar if needed).

**Screen:** 🔬 Knowledge Graph tab. 14 KAtom nodes appear. `MedQuantum Project` node is
red (infeasible). Dashed edges indicate inferred or weak links.

**Narration:**
> "We load a synthetic research landscape: 14 knowledge atoms across quantum physics,
> medical imaging, and regulatory compliance. The MedQuantum imaging project is flagged
> infeasible — blocked by three constraints: cryogenic cooling, error rate limits, and
> FDA approval. The project was abandoned in 2024."

---

### [0:25–0:45] — Ingest a new discovery

**Action:** Click ⚡ **Ingest Discovery** tab → click **Load Demo Discovery**.

**Screen:** Text box fills with the fictional 2026 Nature Physics abstract about
room-temperature quantum coherence.

**Action:** Click **Extract & Analyse Impact**.

**Screen:** "Ingesting demo discovery into Relate graph…"
Result: 3 new atoms, 6 relationships, impacts detected.

**Narration:**
> "We ingest a fictional 2026 paper on room-temperature quantum coherence. The app writes
> three new knowledge atoms to Relate, then runs bounded multi-hop Cypher traversal —
> pure graph logic — to find what this discovery touches."

---

### [0:45–1:05] — Inspect the impacts

**Action:** Click 📊 **Impact Analysis** tab.

**Screen:** Six impact cards (highlight the three below for narration):

```
⚡ FEASIBILITY_CHANGE  ·  MedQuantum — Quantum-Enhanced Medical Imaging (P001)
   infeasible → partially-feasible  ·  confidence 65%
   Path: NV Centers (F005) —[ENABLES]→ Cryogenic Infrastructure (C001) —[BLOCKS]→ MedQuantum
   Remaining (at analysis time): FDA Class III Certification, Quantum Error Rate

⚡ FEASIBILITY_CHANGE  ·  Portable Quantum Sensor Array (P002)
   dormant → feasible  ·  confidence 82%
   Path: NV Centers (F005) —[ENABLES]→ Cryogenic Infrastructure (C001) —[BLOCKS]→ P002
   (C001 was P002's only constraint — now fully feasible by graph model)

✅ CONSTRAINT_RESOLVED  ·  Cryogenic Infrastructure Hospital Incompatibility (C001)
✅ CONSTRAINT_RESOLVED  ·  Quantum Error Rate Exceeds Clinical Threshold (C002)

⚠️ CONTRADICTION  ·  Quantum Decoherence Requires Cryogenic Temps (F001)
💡 OPPORTUNITY     ·  Quantum Sensing via Diamond NV Centers (I001)
```

> **Note on batch ordering:** The FEASIBILITY_CHANGE card for P001 shows C002 (Quantum
> Error Rate) as remaining at analysis time — because all three new atoms are analysed
> before any status updates are applied. C002 is simultaneously resolved by F006 (shown
> as CONSTRAINT_RESOLVED). After `apply_status_updates` runs, C002 becomes "resolved" in
> the graph. Only **FDA Class III certification (C003) remains unresolved** for P001.
> C002 will not appear as remaining on a second analysis.

**Narration:**
> "Six impacts detected, each with a typed evidence path.
> The MedQuantum project moves from infeasible to partially feasible — FDA certification
> remains unresolved regardless of hardware. The portable sensor concept becomes fully
> feasible: its only constraint was the cryogenic one. F001, the 2022 assumption that
> quantum systems require 15mK, is flagged as contradicted. The system does not claim
> global feasibility — it shows what the graph model says changed."

---

### [1:05–1:15] — LLM narrative (optional)

**Screen:** Impact Synthesis section shows Claude's narrative.

**Narration:**
> "Claude synthesises a plain-language briefing from the graph-found paths.
> This step requires an API key — the graph cards above do not.
> The narrative is a summary aid, not authoritative. Atom extraction errors are possible."

---

### [1:15–1:30] — Validation

**Action:** Click 🧪 **Validation** tab → **Run Tests**.

**Screen:** 23 green checkmarks. Keyword baseline table:

| Method | Finds MedQuantum? | Evidence |
|--------|-------------------|----------|
| Keyword baseline | ❌ No token overlap | — |
| Graph (2-hop) | ✅ F005→C001→P001 | Full typed path |

**Narration:**
> "23 tests pass. The comparison shows what keyword search cannot do: 'diamond NV centres'
> and 'MedQuantum' share no tokens. Only the graph knows they're connected.
> Note: this is a keyword baseline, not a comparison against semantic or vector search.
> The graph advantage is typed, hop-by-hop evidence — not just retrieval coverage."

---

### [1:30] — End

**Screen:** Knowledge Graph tab with gold-starred new nodes, green status-changed nodes,
red remaining constraint (FDA).

**Narration:**
> "LifeWeave Research Mode: a knowledge graph that finds the structural impact of every
> new discovery — across domains, across time — powered by Relate."

---

## Key Talking Points for Judges

1. **Relate is the engine.** Variable-length Cypher `[*1..3]` with `nodes(p)` /
   `relationships(p)` performs the traversal. No vector search, no fuzzy matching.

2. **Deterministic path finding.** Once the graph is built, traversal results are
   reproducible. The LLM runs only for extraction (before graph write) and narrative
   synthesis (after graph read). It does not influence which paths are found.

3. **Partial vs global feasibility.** `partially-feasible` = at least one modeled
   constraint is addressed but others remain. `feasible` (confidence 0.82) = no
   modeled constraint remains — still does not prove global feasibility.

4. **Inspectable evidence.** Every impact card shows the exact relationship chain.
   Judges can verify any claim by reading the graph directly.

5. **is_inferred flag.** Dashed edges indicate LLM-inferred relationships.
   Solid edges are explicitly stated in a source document. Test T12 verifies the flag.

6. **Synthetic data.** The entire quantum imaging scenario — including "Nature Physics 2026,"
   the error rates, the lab names, and "Dr Sarah Chen" — is entirely fictional.

7. **Keyword baseline, not RAG.** The comparison table uses exact token matching. A
   semantic/vector baseline might partially close the gap — but would still lack
   typed, hop-by-hop evidence paths.

---

## Fallback (if Streamlit is unavailable)

```bash
python3 -c "
import sys; sys.path.insert(0, '.')
import demo_researcher as demo
import impact_engine as ie

demo.seed_research_graph()
discovery = demo.ingest_new_discovery()
impacts = ie.analyze_impact(discovery['new_katom_ids'])
for r in impacts:
    print(r.impact_type, r.affected_name, '->', r.after_status)
    print(' Path:', r.path_string())
    if r.remaining_constraints:
        print(' Remaining:', r.remaining_constraints)
"
```
