"""
demo_researcher.py — Fictional technology researcher scenario for LifeWeave Research Mode.

Domain: Quantum-enhanced medical imaging (entirely fictional).
Timeline: 2022–2026.

SCENARIO SUMMARY
----------------
A research lab has been studying quantum computing applications in medical
imaging. In 2024, the flagship project (MedQuantum) was suspended due to
two hard technical constraints:
  1. Quantum systems require cryogenic cooling incompatible with hospitals.
  2. Quantum error rates exceed clinical-grade thresholds.

A Dec 2026 discovery paper introduces room-temperature quantum coherence
via diamond NV centers. This changes the feasibility of the suspended
project — but one constraint (FDA certification) remains unresolved.

This scenario demonstrates:
  • 3-hop feasibility impact path
  • 2-hop constraint resolution
  • 1-hop contradiction (NV centers contradict prior cryogenic assumption)
  • Remaining unresolved constraint (regulatory)
  • Full evidence provenance from named sources

All names, organisations, figures and events are entirely fictional.
"""

import relate_graph as rg

# ── Timestamps (deterministic for reproducible tests) ─────────────────────────
T2022 = 1640995200   # 2022-01-01
T2023 = 1672531200   # 2023-01-01
T2024 = 1704067200   # 2024-01-01
T2025 = 1735689600   # 2025-01-01

# ── Sources ───────────────────────────────────────────────────────────────────

SOURCES = [
    {
        "id": "S001",
        "type": "Report",
        "title": "2022 Quantum Computing State-of-Field Review",
        "date": "2022-06-01",
        "content": (
            "Comprehensive survey of quantum computing hardware limitations. "
            "Current quantum processors require cryogenic cooling to 10–20 millikelvin. "
            "Gate fidelity at scale reaches 99.5% at 15mK. "
            "Medical-grade diagnostics require sub-10^-6 error rates and "
            "room-temperature operation."
        ),
    },
    {
        "id": "S002",
        "type": "Report",
        "title": "2023 MedQuantum Project Proposal",
        "date": "2023-03-15",
        "content": (
            "Proposal for a 3-year programme to integrate quantum sensing "
            "into clinical MRI systems. Target: 5x resolution improvement. "
            "Lead: Dr. Sarah Chen (quantum optics). "
            "Risk: hardware temperature incompatibility flagged as critical blocker."
        ),
    },
    {
        "id": "S003",
        "type": "Report",
        "title": "2024 MedQuantum Post-Mortem",
        "date": "2024-08-01",
        "content": (
            "Official suspension of the MedQuantum project after 18 months. "
            "Primary reasons: (1) cryogenic infrastructure incompatible with "
            "hospital deployment; (2) error rates 1000x above clinical threshold. "
            "IP portfolio (7 patents) retained by lab. "
            "Dr. Chen reassigned to adjacent research."
        ),
    },
    {
        "id": "S004",
        "type": "Report",
        "title": "2025 Lab Resource Review",
        "date": "2025-01-10",
        "content": (
            "Dr. Sarah Chen available from Q1 2025 for new projects. "
            "MedQuantum IP retained — 7 patents on quantum-enhanced imaging algorithms. "
            "Clinical partnership with Northgate Hospital still active. "
            "Budget for quantum hardware exploration: $2.1M allocated."
        ),
    },
    {
        "id": "S005",
        "type": "Paper",
        "title": "2025 Adjacent Tech Survey: Topological Qubits",
        "date": "2025-06-20",
        "content": (
            "Survey of alternative qubit architectures. Topological qubits "
            "theoretically operable at 4K — a significant improvement over 15mK "
            "but still far from room temperature. Diamond NV centers show "
            "promise for room-temperature operation but coherence times "
            "remain insufficient for practical use (< 1 microsecond at 300K)."
        ),
    },
]

# ── Knowledge atoms (pre-existing, before the new discovery) ──────────────────

KATOMS = [
    # ── Facts ────────────────────────────────────────────────────────────────
    {
        "id": "F001",
        "type": "Fact",
        "name": "Quantum Decoherence Requires Cryogenic Temps",
        "content": (
            "Superconducting qubit systems lose quantum coherence above 20 millikelvin. "
            "Practical quantum computation requires dilution refrigerators maintaining "
            "15mK — far below any clinical operating environment."
        ),
        "status": "active",
        "domain": "quantum-computing",
        "confidence": 0.98,
        "source_id": "S001",
        "created_at": T2022,
    },
    {
        "id": "F002",
        "name": "Medical MRI Requires Room-Temperature Operation",
        "type": "Fact",
        "content": (
            "Hospital MRI scanners operate at ambient temperature (295–300K). "
            "Clinical deployment mandates standard electrical safety and "
            "no specialised cryogenic infrastructure."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S001",
        "created_at": T2022,
    },
    {
        "id": "F003",
        "name": "Clinical Diagnostics Error Rate Threshold",
        "type": "Fact",
        "content": (
            "FDA Class III medical diagnostic devices require bit-error rates "
            "below 10^-6 per operation. Current quantum hardware achieves 10^-3 "
            "at best — three orders of magnitude too high."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S001",
        "created_at": T2022,
    },
    {
        "id": "F004",
        "name": "Topological Qubits at 4K Promising but Insufficient",
        "type": "Fact",
        "content": (
            "Theoretical models and early prototypes suggest topological qubits "
            "could operate at 4 kelvin, eliminating dilution refrigerators. "
            "However, 4K is still far from hospital room temperature (300K) "
            "and coherence times remain below medical-grade requirements."
        ),
        "status": "active",
        "domain": "quantum-computing",
        "confidence": 0.75,
        "source_id": "S005",
        "created_at": T2025,
    },
    # ── Constraints ───────────────────────────────────────────────────────────
    {
        "id": "C001",
        "name": "Cryogenic Infrastructure Hospital Incompatibility",
        "type": "Constraint",
        "content": (
            "Hospital deployment requires ambient-temperature operation. "
            "Current quantum hardware requires dilution refrigerators at 15mK. "
            "No quantum-ready hospital infrastructure exists. "
            "This constraint makes quantum medical device deployment infeasible."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S003",
        "created_at": T2024,
    },
    {
        "id": "C002",
        "name": "Quantum Error Rate Exceeds Clinical Threshold",
        "type": "Constraint",
        "content": (
            "Current quantum hardware error rates (10^-3) exceed FDA "
            "clinical-grade requirements (10^-6) by three orders of magnitude. "
            "Quantum error correction at scale is unsolved."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S003",
        "created_at": T2024,
    },
    {
        "id": "C003",
        "name": "FDA Class III Certification Required",
        "type": "Constraint",
        "content": (
            "Any quantum-based medical imaging device requires FDA Class III "
            "Pre-Market Approval (PMA). Process takes 3–5 years and requires "
            "extensive clinical trials. This constraint is independent of "
            "hardware readiness."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S002",
        "created_at": T2023,
    },
    # ── Projects ──────────────────────────────────────────────────────────────
    {
        "id": "P001",
        "name": "MedQuantum — Quantum-Enhanced Medical Imaging",
        "type": "Project",
        "content": (
            "3-year programme to integrate quantum sensing into clinical MRI systems. "
            "Goal: 5x spatial resolution improvement using quantum coherence. "
            "Suspended 2024-08 due to hardware constraints. "
            "IP portfolio (7 patents) retained. Team disbandment complete."
        ),
        "status": "infeasible",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S003",
        "created_at": T2023,
    },
    {
        "id": "P002",
        "name": "Portable Quantum Sensor Array",
        "type": "Project",
        "content": (
            "Concept for a miniaturised quantum sensing unit for point-of-care "
            "diagnostics — bedside or ambulance deployment. "
            "Dormant since 2024 due to same cryogenic constraint as MedQuantum."
        ),
        "status": "dormant",
        "domain": "medical-imaging",
        "confidence": 0.8,
        "source_id": "S002",
        "created_at": T2023,
    },
    # ── Decisions ─────────────────────────────────────────────────────────────
    {
        "id": "D001",
        "name": "MedQuantum Suspension Decision",
        "type": "Decision",
        "content": (
            "Formal decision: MedQuantum project suspended indefinitely. "
            "Primary reasons: C001 (cryogenic infrastructure) and C002 "
            "(error rates). IP retained. Revisit if hardware constraints resolved."
        ),
        "status": "resolved",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S003",
        "created_at": T2024,
    },
    # ── Resources ─────────────────────────────────────────────────────────────
    {
        "id": "R001",
        "name": "Dr Sarah Chen — Quantum Optics Lead",
        "type": "Resource",
        "content": (
            "World-leading quantum optics researcher with expertise in "
            "coherence engineering and medical device integration. "
            "Available from Q1 2025. Former MedQuantum technical lead."
        ),
        "status": "active",
        "domain": "quantum-computing",
        "confidence": 1.0,
        "source_id": "S004",
        "created_at": T2025,
    },
    {
        "id": "R002",
        "name": "MedQuantum IP Portfolio — 7 Patents",
        "type": "Resource",
        "content": (
            "Seven issued patents on quantum-enhanced imaging algorithms, "
            "signal processing and noise cancellation for medical applications. "
            "Currently unexploited. Commercially valuable if hardware constraints resolved."
        ),
        "status": "dormant",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S004",
        "created_at": T2024,
    },
    {
        "id": "R003",
        "name": "Northgate Hospital Clinical Partnership",
        "type": "Resource",
        "content": (
            "Active research partnership with Northgate Hospital for medical device "
            "testing and clinical trial protocol development. "
            "Partnership remains active despite MedQuantum suspension."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 1.0,
        "source_id": "S004",
        "created_at": T2025,
    },
    # ── Ideas ─────────────────────────────────────────────────────────────────
    {
        "id": "I001",
        "name": "Quantum Sensing via Diamond NV Centers",
        "type": "Idea",
        "content": (
            "Nitrogen-vacancy (NV) centres in diamond exhibit quantum coherence "
            "at room temperature. Coherence times of 1–2 microseconds at 300K "
            "have been observed but are considered insufficient for medical imaging."
        ),
        "status": "dormant",
        "domain": "quantum-computing",
        "confidence": 0.65,
        "source_id": "S005",
        "created_at": T2025,
    },
]

# ── Pre-existing relationships ─────────────────────────────────────────────────

RELATIONSHIPS = [
    # Constraints blocking projects
    ("C001", "P001", "BLOCKS",      "Cryogenic requirement makes hospital deployment infeasible"),
    ("C002", "P001", "BLOCKS",      "Error rates 1000x above clinical threshold"),
    ("C003", "P001", "BLOCKS",      "FDA certification required regardless of hardware"),
    ("C001", "P002", "BLOCKS",      "Portable device requires ambient temperature operation"),
    # Facts establishing constraints
    ("F001", "C001", "DEPENDS_ON",  "Decoherence fact is the physical basis of the constraint"),
    ("F003", "C002", "DEPENDS_ON",  "Error rate fact establishes the constraint threshold"),
    # Projects depending on resolution
    ("P001", "C001", "DEPENDS_ON",  "Project resolution requires this constraint to be lifted"),
    ("P001", "C002", "DEPENDS_ON",  "Project resolution requires this constraint to be lifted"),
    # Resources enabling project
    ("R001", "P001", "ENABLES",     "Expert availability is essential for project restart"),
    ("R002", "P001", "ENABLES",     "IP portfolio enables faster development if restarted"),
    ("R003", "P001", "ENABLES",     "Clinical partnership enables trial protocols"),
    # Decisions
    ("D001", "P001", "RELATED_TO",  "Suspension decision formally closed MedQuantum"),
    # Topological qubit idea (prior art — now to be contradicted by new discovery)
    ("F004", "C001", "RELATED_TO",  "Topological approach at 4K would partially address cryogenic constraint"),
    ("I001", "P001", "RELATED_TO",  "NV centers were considered as a possible sensing substrate"),
]


# ── New discovery (the trigger for the demo) ──────────────────────────────────

NEW_DISCOVERY_SOURCE = {
    "id": "S006",
    "type": "Paper",
    "title": "2026 Nature Physics: Room-Temperature Quantum Coherence via Diamond NV Centers",
    "date": "2026-12-01",
    "content": (
        "Demonstrated sustained quantum coherence in diamond NV centers "
        "at 300K for 847 microseconds using isotopic purification. "
        "Achieved error rates of 8.3 × 10^-8 — below FDA clinical threshold. "
        "NV centers integrate directly with standard MRI coil architecture "
        "at ambient temperature. No cryogenic infrastructure required. "
        "Replication confirmed at four independent laboratories."
    ),
}

NEW_DISCOVERY_KATOMS = [
    {
        "id": "F005",
        "type": "Fact",
        "name": "Diamond NV Centers Coherent at 300K for 847 µs",
        "content": (
            "Isotopically purified diamond NV centers maintain quantum coherence "
            "at 300K (room temperature) for 847 microseconds. "
            "No cryogenic cooling required. Result replicated at four labs."
        ),
        "status": "active",
        "domain": "quantum-computing",
        "confidence": 0.97,
        "source_id": "S006",
    },
    {
        "id": "F006",
        "type": "Fact",
        "name": "Diamond NV Centers Achieve 8.3×10⁻⁸ Error Rate",
        "content": (
            "Diamond NV center error rates measured at 8.3 × 10^-8 per operation "
            "— below the 10^-6 FDA clinical-grade threshold. "
            "First quantum hardware to meet clinical-grade requirements."
        ),
        "status": "active",
        "domain": "quantum-computing",
        "confidence": 0.97,
        "source_id": "S006",
    },
    {
        "id": "F007",
        "type": "Fact",
        "name": "NV Centers Integrate with Standard MRI Coils at 300K",
        "content": (
            "Diamond NV center sensing arrays are physically compatible with "
            "existing MRI coil geometry and operate at ambient temperature. "
            "No specialised infrastructure required beyond standard electrical supply."
        ),
        "status": "active",
        "domain": "medical-imaging",
        "confidence": 0.94,
        "source_id": "S006",
    },
]

NEW_DISCOVERY_RELATIONSHIPS = [
    # New facts enable resolution of blocking constraints
    ("F005", "C001", "ENABLES",     "Room-temp operation resolves cryogenic hospital constraint"),
    ("F006", "C002", "ENABLES",     "Sub-10^-6 error rate meets clinical-grade threshold"),
    ("F007", "P001", "ENABLES",     "MRI coil compatibility enables direct MedQuantum integration"),
    ("F007", "P002", "ENABLES",     "Ambient-temp operation enables portable device concept"),
    # New fact contradicts prior assumption
    ("F005", "F001", "CONTRADICTS", "Room-temp coherence directly contradicts 15mK requirement"),
    # New fact makes dormant idea more credible
    ("F005", "I001", "ENABLES",     "NV center room-temp result validates the NV center sensing idea"),
]


# ── Seed function ─────────────────────────────────────────────────────────────

def seed_research_graph() -> dict:
    """
    Seed the Relate graph with the pre-discovery scenario.
    Safe to call multiple times (all operations are idempotent).
    Returns a summary dict.
    """
    added_sources = 0
    added_katoms  = 0
    added_rels    = 0

    for s in SOURCES:
        if rg.add_source(s["id"], s["type"], s["title"], s["date"], s["content"]):
            added_sources += 1

    for k in KATOMS:
        if rg.add_katom(
            id=k["id"], type_=k["type"], name=k["name"], content=k["content"],
            status=k["status"], domain=k["domain"],
            confidence=k.get("confidence", 1.0), source_id=k.get("source_id", ""),
            created_at=k.get("created_at"),
        ):
            added_katoms += 1
        # Link source → atom
        if k.get("source_id"):
            rg.add_source_mention(k["source_id"], k["id"])

    for from_id, to_id, rel_type, desc in RELATIONSHIPS:
        if rg.add_relationship(from_id, to_id, rel_type, desc):
            added_rels += 1

    return {
        "sources": added_sources,
        "katoms":  added_katoms,
        "rels":    added_rels,
    }


def ingest_new_discovery() -> dict:
    """
    Ingest the Dec 2026 breakthrough paper and return new atom IDs.
    Call this AFTER seed_research_graph() to simulate the demo scenario.
    """
    s = NEW_DISCOVERY_SOURCE
    rg.add_source(s["id"], s["type"], s["title"], s["date"], s["content"])

    new_ids = []
    for k in NEW_DISCOVERY_KATOMS:
        rg.add_katom(
            id=k["id"], type_=k["type"], name=k["name"], content=k["content"],
            status=k["status"], domain=k["domain"],
            confidence=k.get("confidence", 1.0), source_id=k.get("source_id", ""),
        )
        rg.add_source_mention(s["id"], k["id"])
        new_ids.append(k["id"])

    for from_id, to_id, rel_type, desc in NEW_DISCOVERY_RELATIONSHIPS:
        rg.add_relationship(from_id, to_id, rel_type, desc)

    return {
        "new_katom_ids": new_ids,
        "source_id": s["id"],
        "source_title": s["title"],
    }


def reset_to_pre_discovery() -> None:
    """
    Reset the Relate graph to the pre-discovery state.
    Removes new discovery atoms (F005, F006, F007) and their source (S006).
    """
    for kid in ["F005", "F006", "F007"]:
        try:
            conn = rg.get_conn()
            if conn:
                conn.execute("MATCH (k:KAtom {id: $id}) DETACH DELETE k", {"id": kid})
        except Exception:
            pass
    try:
        conn = rg.get_conn()
        if conn:
            conn.execute("MATCH (s:Source {id: $id}) DETACH DELETE s", {"id": "S006"})
            # Restore statuses that may have been changed
            for kid, status in [("C001", "active"), ("C002", "active"),
                                 ("P001", "infeasible"), ("P002", "dormant"),
                                 ("F001", "active"), ("I001", "dormant")]:
                conn.execute(
                    "MATCH (k:KAtom {id: $id}) SET k.status = $s",
                    {"id": kid, "s": status}
                )
    except Exception:
        pass
