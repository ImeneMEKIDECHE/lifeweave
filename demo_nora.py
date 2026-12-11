"""
demo_nora.py — Fictional personal scenario for LifeWeave.

Subject: Nora — a process architect building towards meaningful independent work.

SCENARIO SUMMARY
----------------
Over four years, Nora has accumulated ambitions, skills, connections and blockers
that exist in isolation across journal notes, conversations and emails.

A single discovery note in December 2026 — about accessible voice AI and
rapid application development tools — changes what was previously impossible.

The graph finds three dormant ideas that become (partially) actionable,
two constraints resolved, one assumption contradicted — via typed evidence paths.

DISCLAIMER
----------
All people, organisations, projects and situations in this scenario are entirely
fictional and generated for demonstration purposes. Any resemblance to real persons,
organisations or situations is coincidental.
"""

import relate_graph as rg

# ── Deterministic timestamps ──────────────────────────────────────────────────
T2022 = 1646092800   # 2022-03-01
T2023 = 1688169600   # 2023-07-01
T2024 = 1730419200   # 2024-11-01
T2025 = 1743465600   # 2025-04-01
T2026 = 1738368000   # 2026-02-01

# ── Sources ───────────────────────────────────────────────────────────────────

SOURCES = [
    {
        "id": "S001",
        "type": "Journal",
        "title": "2022 — Abandoned project note",
        "date": "2022-03-01",
        "content": (
            "I have been thinking about this for years. Elderly people in my neighbourhood "
            "struggle to find and access local services — meals, transport, medical "
            "appointments, administrative help. Everything exists but nothing is connected "
            "and nothing is easy. I started sketching an application: multilingual, "
            "voice-first, simple. But I ran into the same wall as always. I do not know "
            "how to build applications. Building anything voice-based seems impossibly "
            "remote — it would require a development team. And I do not know anyone "
            "working in elderly care who could use this. Shelving it. Keeping the idea."
        ),
    },
    {
        "id": "S002",
        "type": "Conversation",
        "title": "2023 — Volunteer coordinator interview",
        "date": "2023-07-04",
        "content": (
            "Conversation with Hamid, volunteer coordinator at Entraide Locale. "
            "He is drowning in spreadsheets. 60 volunteers, 200 service requests per month, "
            "completely manual. 'We lose things all the time. Someone calls, needs help "
            "Thursday, I write it on a sticky note. By Thursday it is buried.' He has "
            "tried existing platforms; none fit their context. I kept thinking: this is a "
            "workflow problem. I could design this. But I still cannot build it."
        ),
    },
    {
        "id": "S003",
        "type": "Journal",
        "title": "2024 — Professional skills log",
        "date": "2024-11-01",
        "content": (
            "After 18 months of Anaplan missions I have something I did not have before: "
            "I know how to design processes that work at scale. I can model complex "
            "workflows, identify where things break and simplify them into systems people "
            "actually use. I also know how to work with data — building models, finding "
            "patterns, designing outputs for people who do not think in spreadsheets. "
            "What I still do not have: the ability to build something a user can touch. "
            "The last mile is the missing piece."
        ),
    },
    {
        "id": "S004",
        "type": "Email",
        "title": "2025 — Email from Marie Blanchard",
        "date": "2025-04-02",
        "content": (
            "Email from Marie Blanchard. We worked together briefly in 2019 on a city "
            "administration project. She has moved — she is now volunteer coordinator "
            "at CASAM, an elderly care association in the 13th arrondissement. She is "
            "looking for people interested in digital inclusion for isolated elderly. "
            "'Nothing heavy — we are not looking for a tech company. We are looking for "
            "someone who understands both worlds.' I replied but did not follow through. "
            "The skills gap felt too real."
        ),
    },
    {
        "id": "S005",
        "type": "Journal",
        "title": "2026 — Direction and constraints",
        "date": "2026-02-01",
        "content": (
            "I have been offered two permanent positions this month. I turned both down. "
            "I know what I want: work that I build, that I can shape, that has visible "
            "impact. I am not willing to trade that for stability right now. The constraint "
            "is time: between mission work and the rest of life I have roughly four hours "
            "per week that I can allocate to something independent. That is not nothing. "
            "But it is not a startup either. Whatever I build has to be achievable within "
            "that constraint."
        ),
    },
]

# ── Knowledge atoms (pre-discovery) ──────────────────────────────────────────

KATOMS = [
    # Projects
    {
        "id": "P001",
        "type": "Project",
        "name": "Elderly Services Navigator",
        "content": (
            "Voice-first multilingual application to help isolated elderly people find "
            "and access local services: meals, transport, medical appointments, "
            "administrative help. Concept: 2022. Shelved due to technical barriers "
            "and absence of an organisational partner."
        ),
        "status": "dormant",
        "domain": "social impact",
        "source_id": "S001",
        "created_at": T2022,
    },
    {
        "id": "P002",
        "type": "Project",
        "name": "Volunteer Coordination Hub",
        "content": (
            "Workflow tool for small associations managing volunteer scheduling and "
            "service requests manually. Designed to replace spreadsheets for 10–100 "
            "volunteer organisations with no paid digital staff. Concept emerged 2023."
        ),
        "status": "dormant",
        "domain": "civic",
        "source_id": "S002",
        "created_at": T2023,
    },
    # Constraints
    {
        "id": "C001",
        "type": "Constraint",
        "name": "App Building Skills Gap",
        "content": (
            "Cannot build user-facing applications without deep software engineering "
            "expertise or a development team. Process design and data modelling skills "
            "do not close this gap. Identified 2022, confirmed 2023 and 2024."
        ),
        "status": "active",
        "domain": "capability",
        "source_id": "S001",
        "created_at": T2022,
    },
    {
        "id": "C002",
        "type": "Constraint",
        "name": "No Formal Organisational Partner",
        "content": (
            "No established relationship with an elderly care or civic association "
            "providing access to target users and legitimacy. The P001 project "
            "requires this to reach isolated elderly effectively."
        ),
        "status": "active",
        "domain": "partnerships",
        "source_id": "S001",
        "created_at": T2022,
    },
    {
        "id": "C003",
        "type": "Constraint",
        "name": "Four Hours Per Week",
        "content": (
            "Independent project time limited to approximately four hours per week "
            "due to mission work and personal commitments. Any project must be "
            "achievable within this constraint without a life reorganisation."
        ),
        "status": "active",
        "domain": "capacity",
        "source_id": "S005",
        "created_at": T2026,
    },
    {
        "id": "C004",
        "type": "Constraint",
        "name": "Voice Interface Barrier",
        "content": (
            "Building accessible multilingual voice interfaces requires specialised "
            "development expertise not currently available. Central technical blocker "
            "for the voice-first navigation idea since 2022."
        ),
        "status": "active",
        "domain": "capability",
        "source_id": "S001",
        "created_at": T2022,
    },
    # Resources
    {
        "id": "R001",
        "type": "Resource",
        "name": "Process Optimisation Expertise",
        "content": (
            "Demonstrated ability to design and simplify complex workflows at scale. "
            "Acquired through Anaplan missions 2023–2024. Directly applicable to "
            "volunteer coordination design and service navigation architecture."
        ),
        "status": "active",
        "domain": "capability",
        "source_id": "S003",
        "created_at": T2024,
    },
    {
        "id": "R002",
        "type": "Resource",
        "name": "Data Modelling and Analysis",
        "content": (
            "Proficiency in data modelling, pattern recognition and designing "
            "analytical outputs for non-technical users. Applicable to service mapping, "
            "needs analysis and coordination logic."
        ),
        "status": "active",
        "domain": "capability",
        "source_id": "S003",
        "created_at": T2024,
    },
    {
        "id": "R003",
        "type": "Resource",
        "name": "Marie Blanchard — CASAM",
        "content": (
            "Former colleague, now volunteer coordinator at CASAM (elderly care "
            "association, 13th arrondissement). Has access to target users and "
            "organisational context. Expressed interest in digital collaboration "
            "in April 2025. Contact not yet activated."
        ),
        "status": "active",
        "domain": "network",
        "source_id": "S004",
        "created_at": T2025,
    },
    # Decisions
    {
        "id": "D001",
        "type": "Decision",
        "name": "Pursue Meaningful Independent Work",
        "content": (
            "Committed to building independent activity with visible social impact, "
            "even at the cost of stability. Permanent employment offers declined. "
            "This decision shapes which projects are worth pursuing."
        ),
        "status": "active",
        "domain": "direction",
        "source_id": "S005",
        "created_at": T2026,
    },
    {
        "id": "D002",
        "type": "Decision",
        "name": "Decline Permanent Positions",
        "content": (
            "Two permanent employment offers declined in early 2026. Preserves "
            "independence and project time, but requires income from mission work. "
            "Reaffirms the direction established since 2022."
        ),
        "status": "active",
        "domain": "direction",
        "source_id": "S005",
        "created_at": T2026,
    },
    # Fact (assumption)
    {
        "id": "A001",
        "type": "Fact",
        "name": "Voice Interfaces Require Expert Development",
        "content": (
            "2022 assumption: creating usable voice interfaces for non-technical users "
            "requires significant engineering expertise, a dedicated development team "
            "and months of work. This made voice-first applications inaccessible "
            "as a solo or small-team project."
        ),
        "status": "active",
        "domain": "technology",
        "source_id": "S001",
        "created_at": T2022,
    },
    # Dormant idea
    {
        "id": "I001",
        "type": "Idea",
        "name": "Multilingual Voice Navigation",
        "content": (
            "Voice-based interface enabling isolated elderly people to navigate local "
            "services in their own language, without requiring smartphone literacy. "
            "Designed as a core component of the Elderly Services Navigator. "
            "Dormant since 2022 due to the voice interface barrier."
        ),
        "status": "dormant",
        "domain": "social impact",
        "source_id": "S001",
        "created_at": T2022,
    },
]

# ── Relationships (pre-discovery) ─────────────────────────────────────────────
# (from_id, to_id, rel_type, description)

RELATIONSHIPS = [
    # Constraints blocking projects and ideas
    ("C001", "P001", "BLOCKS",    "Technical skills gap prevents building the navigator"),
    ("C001", "P002", "BLOCKS",    "Technical skills gap prevents building the coordination tool"),
    ("C002", "P001", "BLOCKS",    "No association partner prevents reaching target users"),
    ("C003", "P001", "BLOCKS",    "Four-hour weekly limit constrains project scope"),
    ("C003", "P002", "BLOCKS",    "Four-hour weekly limit constrains project scope"),
    ("C004", "I001", "BLOCKS",    "Voice interface expertise barrier blocks the idea"),
    # Resources enabling projects
    ("R001", "P002", "ENABLES",   "Process expertise directly applicable to coordination design"),
    ("R002", "P001", "ENABLES",   "Data skills useful for service mapping and navigation logic"),
    ("R003", "P001", "ENABLES",   "Organisational access and user proximity at CASAM"),
    # Decisions connected to projects
    ("D001", "P001", "RELATED_TO", "Meaningful work ambition aligns with this project"),
    ("D001", "P002", "RELATED_TO", "Same ambition, different project vehicle"),
    ("D002", "D001", "RELATED_TO", "Decline of permanent offers reaffirms direction"),
]

# ── Discovery source and atoms ────────────────────────────────────────────────

NEW_DISCOVERY_SOURCE = {
    "id": "S006",
    "type": "Journal",
    "title": "December 2026 — Discovery note",
    "date": "2026-12-11",
    "content": (
        "Today I came across two developments that completely reframe what I thought "
        "was possible. Voice AI platforms now offer multilingual conversational interfaces "
        "without requiring specialist development expertise. A working prototype is an "
        "afternoon's work, not a three-month engineering project. At the same time, "
        "rapid application development platforms now let people with process and data "
        "skills build functional applications independently. What previously required a "
        "developer team can be done alone. Both of these were the walls I ran into in 2022. "
        "The question is no longer can I build it. The question is: do I want to, and "
        "with whom."
    ),
}

NEW_DISCOVERY_KATOMS = [
    {
        "id": "T002",
        "type": "Resource",
        "name": "Rapid Application Development Tools",
        "content": (
            "No-code and low-code platforms enabling functional application development "
            "by people with process and analytical skills, without deep software "
            "engineering expertise. Time to working prototype: hours to days."
        ),
        "status": "active",
        "domain": "technology",
        "confidence": 0.90,
        "source_id": "S006",
    },
    {
        "id": "T001",
        "type": "Resource",
        "name": "Accessible Voice AI Platforms",
        "content": (
            "Multilingual conversational voice AI tools now accessible without specialist "
            "development expertise. Usable prototype integration: a few hours. "
            "Contradicts the 2022 assumption that voice interfaces require significant "
            "technical investment."
        ),
        "status": "active",
        "domain": "technology",
        "confidence": 0.92,
        "source_id": "S006",
    },
]

# Discovery relationships — these trigger the impact engine
NEW_DISCOVERY_RELATIONSHIPS = [
    ("T002", "C001", "ENABLES",    "Rapid development tools remove the app-building skills barrier"),
    ("T001", "C004", "ENABLES",    "Accessible voice AI removes the voice interface barrier"),
    ("T001", "A001", "CONTRADICTS","Modern voice AI contradicts the 2022 expert-development assumption"),
]


# ── Seed / reset / query helpers ──────────────────────────────────────────────

def seed_research_graph() -> dict:
    """
    Seed the Relate graph with Nora's pre-discovery context.
    Safe to call multiple times — all operations are idempotent via MERGE.
    """
    added_sources = added_katoms = added_rels = 0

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
        if k.get("source_id"):
            rg.add_source_mention(k["source_id"], k["id"])

    for from_id, to_id, rel_type, desc in RELATIONSHIPS:
        if rg.add_relationship(from_id, to_id, rel_type, desc):
            added_rels += 1

    return {"sources": added_sources, "katoms": added_katoms, "rels": added_rels}


def ingest_new_discovery() -> dict:
    """
    Ingest today's discovery note (voice AI + RAD tools).
    Call after seed_research_graph().
    Returns dict with new_katom_ids for impact analysis.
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
    Remove discovery atoms (T001, T002) and their source (S006).
    Restore pre-discovery statuses for affected atoms.
    """
    conn = rg.get_conn()
    if not conn:
        return
    for kid in ["T001", "T002"]:
        try:
            conn.execute("MATCH (k:KAtom {id: $id}) DETACH DELETE k", {"id": kid})
        except Exception:
            pass
    try:
        conn.execute("MATCH (s:Source {id: $id}) DETACH DELETE s", {"id": "S006"})
    except Exception:
        pass
    for atom_id, status in [
        ("C001", "active"), ("C004", "active"), ("A001", "active"),
        ("I001", "dormant"), ("P001", "dormant"), ("P002", "dormant"),
    ]:
        rg.update_katom_status(atom_id, status)


def is_discovery_ingested() -> bool:
    """Return True if the discovery atoms have already been ingested."""
    return rg.get_katom("T001") is not None
