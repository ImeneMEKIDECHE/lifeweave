import anthropic
import json
from config import anthropic_key
import relate_memory

_client = None

def _get():
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=anthropic_key())
    return _client

def _call(prompt, max_tokens=1200):
    msg = _get().messages.create(
        model="claude-haiku-4-5",
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}]
    )
    return msg.content[0].text

def extract_entities(content: str, source_type: str, date: str) -> dict:
    prompt = f"""You are a personal knowledge graph builder. Analyze this fragment and extract structured knowledge.

Source: {source_type} | Date: {date}
Content: {content}

Return ONLY valid JSON (no markdown wrapper):
{{
  "entities": [
    {{
      "name": "short name 2-5 words",
      "type": "Goal|Project|Decision|Constraint|Resource|Idea",
      "description": "one sentence",
      "status": "active|dormant|blocked|completed",
      "priority": "high|medium|low"
    }}
  ],
  "relationships": [
    {{
      "from": "entity name exactly as above",
      "to": "entity name exactly as above",
      "type": "DEPENDS_ON|BLOCKS|ENABLES|RELATED_TO",
      "description": "one sentence"
    }}
  ]
}}

Type guide: Goal=desired outcome, Project=specific initiative, Decision=choice to make/made,
Constraint=limitation or blocker, Resource=skill/person/tool/money, Idea=not yet committed to.
Extract 3-6 entities and all meaningful relationships between them."""

    raw = _call(prompt, max_tokens=1500).strip()
    if raw.startswith("```"):
        raw = "\n".join(raw.split("\n")[1:-1])
    return json.loads(raw)


def generate_roadmap(context: dict) -> str:
    ctx = _format_context(context)

    prior_section = ""
    prior = relate_memory.get_recent_guidance("roadmap", n=2)
    if prior:
        entries = "\n\n".join(
            f"[{p['date']}]\n{p['content'][:600]}" for p in prior
        )
        prior_section = f"\n\nPREVIOUS ROADMAPS (most recent first — note what has changed or progressed):\n{entries}\n"

    prompt = f"""You are a personal strategic advisor analyzing a knowledge graph. Write a clear personal roadmap.

{ctx}{prior_section}
Write exactly this structure (use markdown headers and bullets):

## This Week
- [3-5 specific actions with reasoning]

## Next Month
- [3-4 key milestones]

## 3-Month Horizon
- [2-3 strategic moves]

## Critical Path
- [What must happen FIRST before other things unlock — trace actual dependencies from the graph]

## Watch Out For
- [2-3 risks or blockers that could derail progress]

Be direct. Reference actual entity names. Second person ("You"). No fluff."""

    result = _call(prompt, max_tokens=1000)
    relate_memory.save_guidance("roadmap", result)
    return result


def generate_daily_guidance(context: dict) -> str:
    ctx = _format_context(context)

    prior_section = ""
    prior = relate_memory.get_recent_guidance("daily", n=2)
    if prior:
        entries = "\n\n".join(
            f"[{p['date']}]\n{p['content'][:400]}" for p in prior
        )
        prior_section = f"\n\nPREVIOUS DAILY GUIDANCE (avoid repeating the same actions if they've been addressed):\n{entries}\n"

    prompt = f"""You are a personal coach giving end-of-day guidance based on a knowledge graph.

{ctx}{prior_section}
Provide today's focus (use markdown):

## Today's #1 Priority
[One specific thing with the reason it matters NOW — reference a real entity]

## Three Actions
- [30-60 min task 1]
- [30-60 min task 2]
- [30-60 min task 3]

## Protect This
[What NOT to spend time on today — reference a real distraction risk]

## Hidden Opportunity
[One dormant idea connected to active resources — explain the connection]

## Don't Forget
[One thing from recent fragments that deserves attention]

Be specific. Reference real entities. Max 250 words total."""

    result = _call(prompt, max_tokens=600)
    relate_memory.save_guidance("daily", result)
    return result


def generate_impact_analysis(new_fragment: str, context: dict) -> str:
    ctx = _format_context(context)
    prompt = f"""New information was just added to a personal knowledge system. Analyze the impact.

NEW FRAGMENT:
{new_fragment}

EXISTING KNOWLEDGE GRAPH:
{ctx}

Analyze (markdown format):

## What This Changes
[Which existing goals/projects are directly affected and how]

## New Connections
[What does this connect to that wasn't connected before]

## Priority Shift
[What moves up or down in importance — be specific]

## Immediate Action
[One concrete thing to do RIGHT NOW based on this new information]

Max 200 words. Reference real entity names."""

    result = _call(prompt, max_tokens=500)
    relate_memory.save_guidance("impact", result)
    return result


def _format_context(ctx: dict) -> str:
    lines = []

    groups = {}
    for e in ctx.get("entities", []):
        groups.setdefault(e["type"], []).append(e)

    STATUS = {"active": "●", "dormant": "○", "blocked": "⊗", "completed": "✓"}
    PRIORITY = {"high": "[HIGH]", "medium": "[MED]", "low": "[LOW]"}

    for t, items in groups.items():
        lines.append(f"\n{t.upper()}S:")
        for e in items:
            s = STATUS.get(e["status"], "?")
            p = PRIORITY.get(e["priority"], "")
            lines.append(f"  {s} {p} {e['name']}: {e['description']}")

    if ctx.get("relationships"):
        lines.append("\nRELATIONSHIPS:")
        for r in ctx["relationships"][:25]:
            lines.append(f"  {r['from']} --{r['rel']}--> {r['to']}")

    if ctx.get("blockers"):
        lines.append("\nACTIVE BLOCKERS:")
        for b in ctx["blockers"]:
            lines.append(f"  ⊗ {b['blocker']} → blocking → {b['blocked']} ({b['priority']})")

    if ctx.get("opportunities"):
        lines.append("\nDORMANT OPPORTUNITIES (connected to active resources):")
        for o in ctx["opportunities"][:6]:
            lines.append(f"  ○ {o['idea']} ← {', '.join(o['connected_resources'][:3])}")

    if ctx.get("urgent_decisions"):
        lines.append("\nPENDING DECISIONS:")
        for d in ctx["urgent_decisions"]:
            lines.append(f"  → {d['name']}: {d['description']}")

    if ctx.get("recent_fragments"):
        lines.append("\nRECENT FRAGMENTS (last 5):")
        for f in ctx["recent_fragments"]:
            lines.append(f"  [{f['date']} | {f['source']}] {f['content'][:120]}...")

    return "\n".join(lines)
