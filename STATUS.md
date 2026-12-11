# LifeWeave Research Mode — Project Status

> Branch: `hackathon` | Last updated: 2026-12-11 | Deadline: 2026-12-11 18:00 PST

---

## Test Results

```
$ python3 -m pytest tests/test_impact.py -v
========================= 23 passed, 1 warning in 0.63s =========================
```

| ID | Test | Class | Result |
|----|------|-------|--------|
| T1a | 3-hop path F005→C001→P001 reachable | TestMultiHopImpact | ✅ |
| T1b | Path contains ENABLES then BLOCKS | TestMultiHopImpact | ✅ |
| T1c | FEASIBILITY_CHANGE detected for P001 | TestMultiHopImpact | ✅ |
| T2a | 2-hop F006→C002 reachable via ENABLES | TestConstraintResolution | ✅ |
| T2b | CONSTRAINT_RESOLVED detected | TestConstraintResolution | ✅ |
| T3a | CONTRADICTS relationship exists (F005→F001) | TestContradiction | ✅ |
| T3b | CONTRADICTION impact detected | TestContradiction | ✅ |
| T3c | scan_contradictions finds all CONTRADICTS edges | TestContradiction | ✅ |
| T4 | P001 is partially-feasible; C001 NOT in remaining; P002 is fully feasible | TestRemainingConstraints | ✅ |
| T5a | Duplicate KAtom MERGE is idempotent | TestDuplicateIngestion | ✅ |
| T5b | Duplicate relationship MERGE is idempotent | TestDuplicateIngestion | ✅ |
| T6 | Data survives Relate close() + reconnect | TestPersistence | ✅ |
| T7a | ImpactResult carries source evidence | TestEvidenceProvenance | ✅ |
| T7b | Source traceable via MENTIONS edge | TestEvidenceProvenance | ✅ |
| T8 | Isolated unrelated atom → 0 impacts | TestFalsePositives | ✅ |
| T10 | max_hops=3 stops at correct depth | TestDepthLimit | ✅ |
| T9 | Keyword baseline cannot find P001; graph finds it | TestGraphVsTextRetrieval | ✅ |
| T11a | Custom non-demo atom with ENABLES triggers CONSTRAINT_RESOLVED | TestCustomIngestion | ✅ |
| T11b | RELATED_TO-only path → 0 FEASIBILITY_CHANGE (negative control) | TestCustomIngestion | ✅ |
| T12a | is_inferred=True stored on inferred KAtom nodes | TestInferredDistinction | ✅ |
| T12b | is_inferred=False stored on observed KAtom nodes | TestInferredDistinction | ✅ |
| T12c | is_inferred=True + confidence stored on relationships | TestInferredDistinction | ✅ |
| T12d | Mixed graph: inferred vs observed correctly distinguishable | TestInferredDistinction | ✅ |

---

## Architecture

```
app_research.py          ← Streamlit UI (standalone, port 8502)
    │
    ├── demo_researcher.py   ← Synthetic demo scenario (quantum imaging, 100% fictional)
    │
    ├── relate_graph.py      ← PRIMARY: relate-db==1.6.0 embedded graph engine
    │       KAtom nodes + Source nodes + typed relationships
    │       Multi-hop variable-length Cypher: MATCH p=(a)-[*1..N]->(b)
    │       Idempotent MERGE throughout
    │       File: lifeweave_research.rl (separate from lifeweave_memory.rl)
    │
    ├── impact_engine.py     ← Deterministic impact classifier
    │       ImpactResult dataclass
    │       partially-feasible vs feasible distinction (addresses constraint #1)
    │       _find_remaining_constraints uses addressed_constraint_id (not new atom ID)
    │
    └── llm_research.py      ← LLM scope (Claude Haiku) limited to:
            1. KAtom JSON extraction from free text  [NOT deterministic]
            2. Impact narrative synthesis after graph finds paths  [optional]
            3. Contradiction explanation  [optional]
```

### Why Relate is the primary component

- Variable-length traversal: `MATCH p=(a:KAtom {id:$id})-[*1..3]->(b:KAtom)` with
  `nodes(p)` / `relationships(p)` — native Relate Cypher, no workarounds
- Idempotent MERGE for all writes (KAtoms, Sources, relationships)
- Exclusive file lock respected (`conn.close()` mandatory before reconnect)
- `type(r)` for relationship classification within paths
- `is_inferred` flag stored on both nodes and relationships
- Two isolated DB files prevent personal data leakage into demo mode

---

## Package Information

| Package | PyPI name | Import | Version tested |
|---------|-----------|--------|---------------|
| Relate graph engine | `relate-db` | `import relate` | `1.6.0` |
| LLM | `anthropic` | `import anthropic` | `>=0.100.0` |
| UI | `streamlit` | — | `>=1.40.0` |
| Graph viz | `pyvis` | — | `>=0.3.2` |

**Note:** The PyPI package name is `relate-db`, NOT `relate`. Installing `pip install relate`
would install a different unrelated package. The `requirements.txt` has been corrected to
`relate-db==1.6.0`.

---

## Critical Bugs Fixed (adversarial review)

| # | Issue | Root Cause | Fix |
|---|-------|-----------|-----|
| 1 | FEASIBILITY_CHANGE overclaimed full feasibility | `_find_remaining_constraints` passed new atom ID instead of constraint ID → all blockers included as remaining | Pass `steps[-1]["from_id"]` (addressed constraint); distinguish `partially-feasible` (remaining > 0, conf 0.65) vs `feasible` (no remaining, conf 0.82) with explicit "verify graph completeness" caveat |
| 2 | Synthetic data not prominently labeled | No UI banner | Added `st.info()` banner to main() with synthetic data notice |
| 3 | "Zero hallucination" claim | Incorrect — extraction uses LLM | Replaced with scoped claim: "graph traversal is deterministic; extraction may contain errors" |
| 4 | "Text Retrieval Benchmark" misleading | Implied RAG/semantic comparison | Relabeled "Keyword Retrieval Baseline"; added note that semantic/vector comparison would differ |
| 5 | `relate>=0.1.0` wrong package name | PyPI package is `relate-db` | Fixed to `relate-db==1.6.0` |
| 6 | Tests only covered pre-seeded demo paths | Custom ingestion untested | Added T11a (custom ENABLES path), T11b (RELATED_TO negative control) |
| 7 | Inferred distinction not tested | No test for `is_inferred` flag | Added T12a–T12d covering atoms and relationships |
| 8 | README described personal app only | Research Mode not surfaced | Added Research Mode section at top of README; created DEVPOST.md |
| 9 | Public mode guard missing | Any user could mutate graph, trigger LLM API calls | Added `RESEARCH_MODE_PUBLIC=1` env var: disables reset buttons, blocks LLM ingestion |

---

## Accurate Claims (post-fix)

| Claim | Accuracy |
|-------|---------|
| Graph path finding is deterministic | ✅ True — Cypher traversal given fixed graph state |
| Impact classification is deterministic | ✅ True — rule-based on rel_sequence |
| LLM extraction is deterministic | ❌ False — not stated anywhere now |
| Keyword baseline cannot find MedQuantum | ✅ True — zero token overlap proven in T9 |
| Graph advantage over semantic search | ⚠️ Partial — semantic search might find the atom; still lacks typed hop evidence |
| `partially-feasible` = globally feasible | ❌ False — not stated; explicitly disclaimed |
| `feasible` (no modeled constraints) = globally feasible | ❌ False — explicitly caveated in description and UI |

---

## Known Limitations (for judges)

1. **Extraction quality depends on LLM.** Claude Haiku may misclassify atom types,
   miss relationships, or summarise content inaccurately. Relationships created from
   LLM extraction should be treated as probabilistic.

2. **Graph completeness is not verified.** The impact engine finds impacts from
   MODELED constraints only. If a constraint is missing from the graph, the engine
   will not detect it.

3. **Single-user Relate file.** The `.rl` file is shared by all browser sessions on
   the same Streamlit process. Concurrent resets from multiple users would conflict.
   Use `RESEARCH_MODE_PUBLIC=1` for public deployment.

4. **`relate-db` exclusive lock.** Only one process can hold the Relate connection
   at a time. Running tests while the app is running against the same file would fail.
   Tests use `:memory:` or separate temp files.

5. **Keyword baseline, not semantic baseline.** T9 and the validation table compare
   graph traversal against exact token matching. A semantic or vector-similarity
   retrieval system would outperform keyword matching but would still lack explicit
   typed evidence paths.

6. **Demo data is 100% fictional.** All numbers (error rates, coherence times),
   organisations, people, and journal names are invented for demonstration purposes.

---

## Running the Demo

```bash
# 1. Install (note: relate-db, not relate)
pip install relate-db==1.6.0 anthropic streamlit pyvis pytest

# 2. Set API key
export ANTHROPIC_API_KEY=sk-ant-...

# 3. Run app
streamlit run app_research.py --server.port 8502

# 4. Run tests
python3 -m pytest tests/test_impact.py -v

# 5. Demo sequence
# a. App auto-seeds on first load (14 atoms, 5 sources)
# b. ⚡ Ingest Discovery → Load Demo Discovery → Extract & Analyse Impact
# c. 📊 Impact Analysis → see FEASIBILITY_CHANGE with remaining constraints
# d. 🧪 Validation → Run Tests → all 23 pass
```

---

## Next Required Owner Action

**Imène** — film the 90-second demo following DEMO.md, then submit on Devpost before 18:00 PST.

```bash
# App already running at:
http://localhost:8502
```

Do not merge `hackathon` → `main` or `feature/relate-memory` without approval.
