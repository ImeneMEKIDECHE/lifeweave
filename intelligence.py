from graph import get_driver, _db

def find_blockers():
    with get_driver().session(database=_db()) as s:
        r = s.run("""
            MATCH (blocker:Entity)-[:BLOCKS]->(blocked:Entity)
            WHERE blocker.status = 'active'
            RETURN blocker.name AS blocker, blocker.description AS blocker_desc,
                   blocked.name AS blocked_name, blocked.type AS blocked_type,
                   blocked.priority AS priority
            ORDER BY CASE blocked.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END
        """)
        return [{"blocker": r["blocker"], "blocker_desc": r["blocker_desc"],
                 "blocked": r["blocked_name"], "blocked_type": r["blocked_type"],
                 "priority": r["priority"]} for r in r]

def find_opportunities():
    with get_driver().session(database=_db()) as s:
        r = s.run("""
            MATCH (resource:Entity {status:'active'})--(idea:Entity {status:'dormant'})
            WHERE idea.type IN ['Idea','Goal','Project']
            WITH idea, collect(DISTINCT resource.name) AS resources
            RETURN idea.name AS idea_name, idea.description AS idea_desc,
                   idea.type AS idea_type, idea.priority AS priority,
                   resources AS connected_resources
            ORDER BY CASE idea.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END
        """)
        return [{"idea": r["idea_name"], "idea_desc": r["idea_desc"],
                 "type": r["idea_type"], "priority": r["priority"],
                 "connected_resources": r["connected_resources"]} for r in r]

def find_urgent_decisions():
    with get_driver().session(database=_db()) as s:
        r = s.run("""
            MATCH (d:Entity {type:'Decision', status:'active'})
            RETURN d.name AS name, d.description AS description, d.priority AS priority
            ORDER BY CASE d.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END
        """)
        return [dict(row) for row in r]

def find_project_dependencies():
    with get_driver().session(database=_db()) as s:
        r = s.run("""
            MATCH (p:Entity {type:'Project'})-[:DEPENDS_ON]->(dep:Entity)
            WHERE p.status IN ['active','blocked']
            RETURN p.name AS project, p.status AS project_status,
                   dep.name AS depends_on, dep.type AS dep_type, dep.status AS dep_status
        """)
        return [dict(row) for row in r]

def find_high_impact_actions():
    with get_driver().session(database=_db()) as s:
        r = s.run("""
            MATCH (enabler:Entity)-[:ENABLES]->(target:Entity)
            WHERE target.priority = 'high' AND enabler.status IN ['active','dormant']
            WITH enabler, count(target) AS impact, collect(target.name) AS targets
            RETURN enabler.name AS action, enabler.type AS type,
                   enabler.status AS status, impact AS impact_count, targets
            ORDER BY impact DESC
            LIMIT 8
        """)
        return [dict(row) for row in r]

def get_full_context_for_llm():
    with get_driver().session(database=_db()) as s:
        entities = [dict(r) for r in s.run("""
            MATCH (e:Entity)
            RETURN e.type AS type, e.name AS name, e.description AS description,
                   e.status AS status, e.priority AS priority
            ORDER BY e.type, e.priority
        """)]
        relationships = [dict(r) for r in s.run("""
            MATCH (a:Entity)-[r]->(b:Entity)
            WHERE type(r) IN ['DEPENDS_ON','BLOCKS','ENABLES','RELATED_TO']
            RETURN a.name AS from, type(r) AS rel, b.name AS to
        """)]
        recent = [dict(r) for r in s.run("""
            MATCH (f:Fragment)
            RETURN f.source_type AS source, f.date AS date, f.content AS content
            ORDER BY f.date DESC LIMIT 5
        """)]

    return {
        "entities": entities,
        "relationships": relationships,
        "recent_fragments": recent,
        "blockers": find_blockers(),
        "opportunities": find_opportunities(),
        "urgent_decisions": find_urgent_decisions(),
    }
