# LifeWeave Research Mode — Project Status

> Branch: `hackathon` | Last updated: 2026-12-11 | Deadline: 2026-12-11 18:00 PST

---

## Test Evidence

```
$ python3 -m pytest tests/test_impact.py -v
========================= 17 passed, 1 warning in 0.20s =========================
```

| ID  | Test                                               | Class                     | Result |
|-----|----------------------------------------------------|---------------------------|--------|
| T1a | 3-hop path F005→C001→P001 reachable                | TestMultiHopImpact        | ✅     |
| T1b | Path contains ENABLES then BLOCKS                  | TestMultiHopImpact        | ✅     |
| T1c | Impact engine detects FEASIBILITY_CHANGE           | TestMultiHopImpact        | ✅     |
| T2a | 2-hop F006→C002 reachable via ENABLES              | TestConstraintResolution  | ✅     |
| T2b | Impact engine detects CONSTRAINT_RESOLVED          | TestConstraintResolution  | ✅     |
| T3a | CONTRADICTS relationship exists (F005→F001)        | TestContradiction         | ✅     |
| T3b | Impact engine detects CONTRADICTION                | TestContradiction         | ✅     |
| T3c | scan_contradictions finds all CONTRADICTS edges    | TestContradiction         | ✅     |
| T4  | Remaining constraints include C002 and C003        | TestRemainingConstraints  | ✅     |
| T5a | Duplicate KAtom MERGE is idempotent                | TestDuplicateIngestion    | ✅     |
| T5b | Duplicate relationship MERGE is idempotent         | TestDuplicateIngestion    | ✅     |
| T6  | Data survives Relate close() + reconnect           | TestPersistence           | ✅     |
| T7a | ImpactResult carries source evidence               | TestEvidenceProvenance    | ✅     |
| T7b | Source traceable via MENTIONS edge                 | TestEvidenceProvenance    | ✅     |
| T8  | Unrelated fact produces zero impacts               | TestFalsePositives        | ✅     |
| T10 | max_hops=3 stops at HOP_C, not HOP_E (5 hops)     | TestDepthLimit            | ✅     |
| T9  | Text search misses P001; graph traversal finds it  | TestGraphVsTextRetrieval  | ✅     |

---

## Architecture

```
app_research.py          ← Streamlit UI (standalone, port 8502)
    │
    ├── demo_researcher.py   ← Synthetic demo graph seeder (quantum imaging scenario)
    │
    ├── relate_graph.py      ← PRIMARY: Relate embedded graph engine
    │       KAtom nodes + Source nodes
    │       Multi-hop Cypher traversal (native variable-length paths)
    │       File: lifeweave_research.rl
    │
    ├── impact_engine.py     ← Deterministic impact classifier
    │       ImpactResult dataclass
    │       Classifies: FEASIBILITY_CHANGE, CONSTRAINT_RESOLVED,
    │                   CONTRADICTION, OPPORTUNITY
    │       Zero LLM calls for path finding
    │
    └── llm_research.py      ← LLM used ONLY for:
            1. KAtom JSON extraction from free text
            2. Impact narrative synthesis (after graph finds paths)
            3. Contradiction explanation
            Model: claude-haiku-4-5
```

### Why Relate is the signature component

Relate is not a cache or optional layer — it **is** the graph engine:

- Multi-hop traversal: `MATCH p=(a:KAtom)-[*1..3]->(b:KAtom)` with `nodes(p)` / `relationships(p)`
- Idempotent MERGE for all writes (KAtoms, Sources, relationships)
- Exclusive file lock + `close()` lifecycle respected across all callers
- Cypher `type(r)` for relationship classification
- `CONTRADICTS` edge detection via `scan_contradictions()`
- All graph paths are inspectable, deterministic, non-hallucinated

---

## Key Architectural Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Path-finding engine | Relate (native Cypher) | Zero LLM hallucination; inspectable evidence |
| LLM scope | Extraction + narrative only | Graph logic stays deterministic |
| Impact classification | Rule-based on rel_sequence | Reproducible; testable; no prompt sensitivity |
| DB isolation | `lifeweave_research.rl` separate from `lifeweave_memory.rl` | Demo doesn't corrupt personal data |
| Relate lock handling | `conn.close()` explicit; singleton per process | Prevents `storage locked` on reconnect |
| Variable-length BLOCKS filter | Single-hop `[:BLOCKS]` only | `[*1..N {rel:'BLOCKS'}]` returns empty silently |
| Test isolation | Each test class: `clear_research_graph()` in setUp | No state leakage between tests |

---

## Blockers Resolved

| Blocker | Root cause | Fix |
|---------|-----------|-----|
| `remaining_constraints` empty | `[*1..3 {rel:'BLOCKS'}]` silently empty (no `rel` property on relationships) | Use single-hop `[:BLOCKS]` pattern |
| Persistence test: `storage locked` | `conn1` still open when `conn2` connected to same file | `conn1.close()` before reconnect |
| Test T1 assertion wrong | Both P001 and P002 get FEASIBILITY_CHANGE; `next()` returned P002 | `assertIn("P001", affected)` |
| Cloudflare tunnel URL expired | Quick tunnels expire ~48h | Restart `cloudflared` for new URL |

---

## Open Items

| Item | Priority | Owner |
|------|----------|-------|
| Start `app_research.py` on port 8502 | HIGH | Imène |
| Restart cloudflared pointing to 8502 | HIGH | Imène |
| Film 90-second demo video | HIGH | Imène |
| Devpost submission form | CRITICAL | Imène |
| Neo4j Aura optional integration | LOW | — |

---

## Running the Demo

```bash
# 1. Install dependencies
pip install relate anthropic streamlit pyvis pytest

# 2. Set API key
export ANTHROPIC_API_KEY=sk-ant-...

# 3. Run app (port 8502 to avoid conflict with app.py on 8501)
streamlit run app_research.py --server.port 8502

# 4. Run tests
python3 -m pytest tests/test_impact.py -v

# 5. Demo sequence
# a. Click "Seed Demo Graph" in sidebar
# b. Go to ⚡ Ingest Discovery → "Load Demo Discovery"
# c. Click "Ingest & Analyse"
# d. Go to 📊 Impact Analysis → see FEASIBILITY_CHANGE on MedQuantum Project
# e. Click "Generate Full Narrative" for LLM synthesis
# f. Go to 🧪 Validation → run tests + see graph vs text benchmark
```

---

## Next Required Owner Action

**Imène** — start the app and film the demo:

```bash
streamlit run /Users/imene_mekideche/lifeweave/app_research.py --server.port 8502
```

Then: Devpost submission before 18:00 PST 2026-12-11.
