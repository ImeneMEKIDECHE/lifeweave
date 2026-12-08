from graph import add_fragment, add_entity, link_fragment_to_entity, add_entity_relationship

# Fictional demo dataset — all persons, figures, organisations and situations are invented.

FRAGMENTS = [
    {"id": "f001", "source_type": "Journal", "date": "2026-09-01",
     "content": "Made a decision today: I want to transition to independent software consulting by the end of next year. Goal is 3 recurring clients before I leave my current role. The main obstacle is that my day job consumes most of my energy — nothing is left for evenings."},
    {"id": "f002", "source_type": "Voice Note", "date": "2026-09-10",
     "content": "Voice note while walking: compelling idea for a YouTube channel targeted at software developers who want to go independent. I have 7 years of engineering and client work in my head — that's the content. Problem: zero online audience today. Realistic runway is 12-18 months to build it."},
    {"id": "f003", "source_type": "Meeting Notes", "date": "2026-09-18",
     "content": "Coffee with Jordan from my network. Proposing a joint workshop series on software architecture best practices. Needs an answer by October 20th. Could be a first paid consulting engagement — roughly $2500 for a half-day session. Good visibility opportunity too."},
    {"id": "f004", "source_type": "Weekly Review", "date": "2026-10-01",
     "content": "Still haven't followed up with the 3 contacts from the September tech meetup. It has been 2 weeks. The fear of being seen as self-promoting is holding me back. I also need to finalise a reusable consulting proposal template before I can pitch anything professionally."},
    {"id": "f005", "source_type": "Book Note", "date": "2026-10-05",
     "content": "From The Mom Test: stop pitching, start listening. I keep describing my services before understanding what the client actually needs. This is backwards. Next 5 outreach conversations should be pure discovery — no mention of my rates or availability."},
    {"id": "f006", "source_type": "Email Draft", "date": "2026-10-12",
     "content": "Draft I have not sent yet: proposing a 3-month software audit and roadmap to a mid-size product company at $6000. I have been sitting on this for 3 weeks because I don't have a proper consulting website. Using the website as an excuse to avoid the discomfort of pitching."},
    {"id": "f007", "source_type": "Journal", "date": "2026-10-20",
     "content": "Budget check: I can invest at most $450 per month in my independent practice right now. Tools must earn their cost. The good news: cloud free tiers, open-source tooling, and a laptop I already own cover almost everything. Time is the real constraint."},
    {"id": "f008", "source_type": "Voice Note", "date": "2026-10-28",
     "content": "If I land the product company engagement, I could ask my current employer to move to a 4-day week. That would free up Fridays for client work and content. One contract could structurally change my week without me quitting."},
    {"id": "f009", "source_type": "Meeting Notes", "date": "2026-11-03",
     "content": "Call with Riley, who built a 12k developer newsletter in 14 months by writing one practical post per week. The niche matters more than frequency. My angle: decision-making frameworks for senior engineers moving into technical leadership. Riley offered to review my first 3 issues."},
    {"id": "f010", "source_type": "Project Note", "date": "2026-11-10",
     "content": "LifeWeave build: connecting Neo4j, Claude and Streamlit into a working personal intelligence prototype. This is a learning project and a potential showcase piece. If I can demo this at the local AI meetup, it may attract clients who want similar knowledge systems built for their teams."},
    {"id": "f011", "source_type": "Weekly Review", "date": "2026-11-17",
     "content": "The software audit proposal has been in my drafts for 5 weeks. The website is not ready, but that is not the real reason. Decision: I will send it this week, unpolished website or not. A well-argued proposal does not need a portfolio site behind it."},
    {"id": "f012", "source_type": "Voice Note", "date": "2026-11-25",
     "content": "Realisation on this morning's run: everything I want to build — consulting practice, newsletter, YouTube channel — requires visibility first. I have been building in private for months. Visibility avoidance is the central constraint, not skills, not time, not tools."},
    {"id": "f013", "source_type": "Email", "date": "2026-12-01",
     "content": "Email from Alex, a former colleague now at a scale-up: they need a freelance software architect for a 2-month engagement starting mid-January. $9000 total, clearly scoped work. I need to reply by December 12th. First real consulting revenue if I say yes."},
    {"id": "f014", "source_type": "Journal", "date": "2026-12-03",
     "content": "If I accept Alex's project, I'll be running it alongside my day job for 2 months. It's intensive but feasible. Upside: $9000 in cash, a named client reference, and proof of concept for the whole independent direction. I'm leaning towards accepting."},
    {"id": "f015", "source_type": "Reflection", "date": "2026-12-07",
     "content": "Keep returning to the idea of a 6-week remote working trip abroad in spring — work from a new environment, reset mentally, test the lifestyle. Prerequisites: $4000 saved and at least one confirmed retainer client. Both feel attainable but neither is secured yet."},
]

ENTITIES = [
    # Goals
    {"name": "Transition to independent work", "type": "Goal",
     "description": "Leave current role and operate as a full-time independent software consultant", "status": "active", "priority": "high"},
    {"name": "Secure 3 retainer clients", "type": "Goal",
     "description": "Sign 3 recurring consulting clients before exiting current employment", "status": "active", "priority": "high"},
    {"name": "Move to 4-day work week", "type": "Goal",
     "description": "Negotiate reduced hours to free one day per week for consulting and content", "status": "active", "priority": "medium"},
    {"name": "Build developer audience", "type": "Goal",
     "description": "Grow a meaningful online audience through newsletter or YouTube as a consulting funnel", "status": "active", "priority": "high"},
    {"name": "Remote work trip abroad", "type": "Goal",
     "description": "6-week working trip in spring as a lifestyle and business validation test", "status": "dormant", "priority": "medium"},

    # Projects
    {"name": "Workshop series with Jordan", "type": "Project",
     "description": "Co-deliver a half-day software architecture workshop with Jordan for $2500", "status": "active", "priority": "high"},
    {"name": "Consulting proposal template", "type": "Project",
     "description": "Create a reusable, professional consulting proposal template", "status": "active", "priority": "medium"},
    {"name": "Personal consulting website", "type": "Project",
     "description": "Build a professional site to support outreach and credibility", "status": "blocked", "priority": "high"},
    {"name": "Software audit proposal $6000", "type": "Project",
     "description": "3-month software audit and roadmap offered to a product company at $6000", "status": "blocked", "priority": "high"},
    {"name": "Alex freelance project Jan", "type": "Project",
     "description": "2-month freelance software architecture engagement with Alex's scale-up, $9000", "status": "active", "priority": "high"},
    {"name": "LifeWeave prototype", "type": "Project",
     "description": "Personal intelligence system built with Neo4j, Claude and Streamlit", "status": "active", "priority": "high"},
    {"name": "Personal brand strategy", "type": "Project",
     "description": "Deliberate plan to build a visible personal brand as a technical expert", "status": "active", "priority": "high"},

    # Decisions
    {"name": "Reply to Alex by Dec 12", "type": "Decision",
     "description": "Accept or decline the $9000 January freelance project — deadline December 12", "status": "active", "priority": "high"},
    {"name": "Confirm Jordan collaboration", "type": "Decision",
     "description": "Confirm participation in the workshop series with Jordan — answer due October 20", "status": "active", "priority": "high"},
    {"name": "Send software audit proposal", "type": "Decision",
     "description": "Stop waiting for a website — send the $6000 audit proposal this week", "status": "active", "priority": "high"},

    # Constraints
    {"name": "Day job energy drain", "type": "Constraint",
     "description": "Current role leaves little energy for independent work in the evenings", "status": "active", "priority": "high"},
    {"name": "No existing audience", "type": "Constraint",
     "description": "Zero online following today, adding 12-18 months to any content strategy", "status": "active", "priority": "high"},
    {"name": "Fear of self-promotion", "type": "Constraint",
     "description": "Discomfort with outreach and pitching is delaying follow-ups and proposals", "status": "active", "priority": "high"},
    {"name": "Website blocking proposals", "type": "Constraint",
     "description": "Using the unfinished website as a reason to delay sending consulting proposals", "status": "active", "priority": "high"},
    {"name": "Visibility avoidance", "type": "Constraint",
     "description": "Pattern of building in private rather than sharing work publicly", "status": "active", "priority": "high"},
    {"name": "Budget cap $450 per month", "type": "Constraint",
     "description": "Maximum $450/month available for tools, infrastructure and business costs", "status": "active", "priority": "medium"},
    {"name": "Jan-Feb workload overlap", "type": "Constraint",
     "description": "Running a freelance engagement alongside a full-time role for 2 months", "status": "active", "priority": "medium"},

    # Resources
    {"name": "7 years engineering experience", "type": "Resource",
     "description": "Deep professional background in software engineering and technical leadership", "status": "active", "priority": "high"},
    {"name": "Jordan workshop collaborator", "type": "Resource",
     "description": "Network contact proposing a co-facilitation opportunity", "status": "active", "priority": "high"},
    {"name": "Riley newsletter mentor", "type": "Resource",
     "description": "Contact who built a 12k developer newsletter and offered editorial feedback", "status": "active", "priority": "medium"},
    {"name": "Alex consulting client", "type": "Resource",
     "description": "Former colleague offering a $9000 freelance engagement — first paying client", "status": "active", "priority": "high"},
    {"name": "Open-source tooling stack", "type": "Resource",
     "description": "Neo4j Aura, Claude API, Streamlit — an essentially free development stack", "status": "active", "priority": "medium"},
    {"name": "Product company prospect", "type": "Resource",
     "description": "Mid-size company interested in a software audit — potential $6000 project", "status": "active", "priority": "high"},

    # Ideas
    {"name": "YouTube channel for developers", "type": "Idea",
     "description": "Video series on independent consulting and technical leadership for engineers", "status": "dormant", "priority": "medium"},
    {"name": "Newsletter for senior engineers", "type": "Idea",
     "description": "Weekly newsletter on decision-making for engineers moving into leadership", "status": "dormant", "priority": "medium"},
    {"name": "Automate client reporting", "type": "Idea",
     "description": "Build automation for recurring client status reports to free consulting time", "status": "dormant", "priority": "low"},
    {"name": "AI meetup LifeWeave demo", "type": "Idea",
     "description": "Demo LifeWeave at a local AI meetup to attract clients for similar systems", "status": "dormant", "priority": "medium"},
    {"name": "Follow up September leads", "type": "Idea",
     "description": "3 warm contacts from September tech meetup — still worth reaching out", "status": "dormant", "priority": "high"},
]

RELATIONSHIPS = [
    # Constraints blocking goals and projects
    ("Day job energy drain",        "Transition to independent work",   "BLOCKS"),
    ("Day job energy drain",        "Build developer audience",         "BLOCKS"),
    ("No existing audience",        "YouTube channel for developers",   "BLOCKS"),
    ("Fear of self-promotion",      "Follow up September leads",        "BLOCKS"),
    ("Fear of self-promotion",      "Secure 3 retainer clients",        "BLOCKS"),
    ("Website blocking proposals",  "Software audit proposal $6000",    "BLOCKS"),
    ("Visibility avoidance",        "Build developer audience",         "BLOCKS"),
    ("Visibility avoidance",        "Personal brand strategy",          "BLOCKS"),
    ("Jan-Feb workload overlap",    "Build developer audience",         "BLOCKS"),

    # Projects enabling goals
    ("Alex freelance project Jan",    "Secure 3 retainer clients",          "ENABLES"),
    ("Alex freelance project Jan",    "Transition to independent work",      "ENABLES"),
    ("Alex freelance project Jan",    "Move to 4-day work week",            "ENABLES"),
    ("Workshop series with Jordan",   "Secure 3 retainer clients",          "ENABLES"),
    ("Software audit proposal $6000", "Secure 3 retainer clients",          "ENABLES"),
    ("Personal brand strategy",       "Build developer audience",            "ENABLES"),
    ("Personal brand strategy",       "YouTube channel for developers",      "ENABLES"),
    ("Personal brand strategy",       "Newsletter for senior engineers",     "ENABLES"),
    ("LifeWeave prototype",           "AI meetup LifeWeave demo",            "ENABLES"),
    ("AI meetup LifeWeave demo",      "Secure 3 retainer clients",           "ENABLES"),

    # Dependencies
    ("Alex freelance project Jan",    "Reply to Alex by Dec 12",        "DEPENDS_ON"),
    ("Software audit proposal $6000", "Personal consulting website",    "DEPENDS_ON"),
    ("Remote work trip abroad",       "Secure 3 retainer clients",      "DEPENDS_ON"),
    ("Move to 4-day work week",       "Alex freelance project Jan",     "DEPENDS_ON"),

    # Resources enabling projects
    ("7 years engineering experience", "Transition to independent work",     "ENABLES"),
    ("7 years engineering experience", "YouTube channel for developers",     "ENABLES"),
    ("7 years engineering experience", "Newsletter for senior engineers",    "ENABLES"),
    ("Jordan workshop collaborator",   "Workshop series with Jordan",        "ENABLES"),
    ("Riley newsletter mentor",        "Newsletter for senior engineers",    "ENABLES"),
    ("Alex consulting client",         "Alex freelance project Jan",         "ENABLES"),
    ("Product company prospect",       "Software audit proposal $6000",      "ENABLES"),
    ("Open-source tooling stack",      "LifeWeave prototype",                "ENABLES"),

    # Related
    ("Newsletter for senior engineers", "YouTube channel for developers", "RELATED_TO"),
    ("Personal brand strategy",         "Secure 3 retainer clients",      "RELATED_TO"),
]

MENTIONS = {
    "f001": ["Transition to independent work", "Secure 3 retainer clients", "Day job energy drain"],
    "f002": ["YouTube channel for developers", "7 years engineering experience", "No existing audience"],
    "f003": ["Workshop series with Jordan", "Jordan workshop collaborator", "Confirm Jordan collaboration", "Secure 3 retainer clients"],
    "f004": ["Follow up September leads", "Fear of self-promotion", "Consulting proposal template"],
    "f005": ["Fear of self-promotion", "Day job energy drain"],
    "f006": ["Software audit proposal $6000", "Personal consulting website", "Website blocking proposals", "Product company prospect"],
    "f007": ["Budget cap $450 per month", "Open-source tooling stack"],
    "f008": ["Move to 4-day work week", "Alex freelance project Jan"],
    "f009": ["Newsletter for senior engineers", "Riley newsletter mentor", "Build developer audience"],
    "f010": ["LifeWeave prototype", "Open-source tooling stack", "AI meetup LifeWeave demo"],
    "f011": ["Software audit proposal $6000", "Website blocking proposals", "Send software audit proposal"],
    "f012": ["Visibility avoidance", "Personal brand strategy", "Build developer audience"],
    "f013": ["Alex freelance project Jan", "Alex consulting client", "Reply to Alex by Dec 12"],
    "f014": ["Alex freelance project Jan", "Jan-Feb workload overlap", "Secure 3 retainer clients"],
    "f015": ["Remote work trip abroad", "Secure 3 retainer clients"],
}


def seed_database():
    for f in FRAGMENTS:
        add_fragment(f["id"], f["source_type"], f["date"], f["content"])
    for e in ENTITIES:
        add_entity(e["name"], e["type"], e["description"], e["status"], e["priority"])
    for from_n, to_n, rel in RELATIONSHIPS:
        add_entity_relationship(from_n, to_n, rel)
    for fid, names in MENTIONS.items():
        for name in names:
            link_fragment_to_entity(fid, name)
