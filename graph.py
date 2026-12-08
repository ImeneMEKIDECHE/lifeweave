from neo4j import GraphDatabase
from config import neo4j_config
from datetime import datetime

_driver = None

VALID_REL_TYPES = {"DEPENDS_ON", "BLOCKS", "ENABLES", "RELATED_TO"}

def get_driver():
    global _driver
    if _driver is None:
        c = neo4j_config()
        _driver = GraphDatabase.driver(c["uri"], auth=(c["username"], c["password"]))
    return _driver

def _db():
    return neo4j_config()["database"]

def setup_schema():
    with get_driver().session(database=_db()) as s:
        s.run("CREATE CONSTRAINT fragment_id IF NOT EXISTS FOR (f:Fragment) REQUIRE f.id IS UNIQUE")
        s.run("CREATE CONSTRAINT entity_name IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE")
        s.run("CREATE INDEX entity_type IF NOT EXISTS FOR (e:Entity) ON (e.type)")
        s.run("CREATE INDEX entity_status IF NOT EXISTS FOR (e:Entity) ON (e.status)")

def is_seeded():
    with get_driver().session(database=_db()) as s:
        return s.run("MATCH (f:Fragment) RETURN count(f) AS cnt").single()["cnt"] > 0

def clear_data():
    with get_driver().session(database=_db()) as s:
        s.run("MATCH (n) DETACH DELETE n")

def add_fragment(id, source_type, date, content):
    with get_driver().session(database=_db()) as s:
        s.run(
            "MERGE (f:Fragment {id: $id}) SET f.source_type=$st, f.date=$d, f.content=$c, f.ingested_at=$ia",
            id=id, st=source_type, d=date, c=content, ia=datetime.now().isoformat()
        )

def add_entity(name, type_, description, status, priority):
    with get_driver().session(database=_db()) as s:
        s.run(
            "MERGE (e:Entity {name: $name}) SET e.type=$t, e.description=$d, e.status=$s, e.priority=$p, e.updated_at=$ua",
            name=name, t=type_, d=description, s=status, p=priority, ua=datetime.now().isoformat()
        )

def link_fragment_to_entity(fragment_id, entity_name, context=""):
    with get_driver().session(database=_db()) as s:
        s.run(
            "MATCH (f:Fragment {id:$fid}) MATCH (e:Entity {name:$en}) MERGE (f)-[r:MENTIONS]->(e) SET r.context=$ctx",
            fid=fragment_id, en=entity_name, ctx=context
        )

def add_entity_relationship(from_name, to_name, rel_type, description=""):
    if rel_type not in VALID_REL_TYPES:
        return
    with get_driver().session(database=_db()) as s:
        s.run(
            f"MATCH (a:Entity {{name:$fn}}) MATCH (b:Entity {{name:$tn}}) MERGE (a)-[r:{rel_type}]->(b) SET r.description=$d",
            fn=from_name, tn=to_name, d=description
        )

def get_all_entities():
    with get_driver().session(database=_db()) as s:
        r = s.run("MATCH (e:Entity) RETURN e.name AS name, e.type AS type, e.description AS description, e.status AS status, e.priority AS priority ORDER BY e.type, e.priority")
        return [dict(row) for row in r]

def get_all_fragments():
    with get_driver().session(database=_db()) as s:
        r = s.run("MATCH (f:Fragment) RETURN f.id AS id, f.source_type AS source_type, f.date AS date, f.content AS content ORDER BY f.date DESC")
        return [dict(row) for row in r]

def get_entity_count():
    with get_driver().session(database=_db()) as s:
        return s.run("MATCH (e:Entity) RETURN count(e) AS cnt").single()["cnt"]

def get_fragment_count():
    with get_driver().session(database=_db()) as s:
        return s.run("MATCH (f:Fragment) RETURN count(f) AS cnt").single()["cnt"]

def get_graph_data():
    with get_driver().session(database=_db()) as s:
        nodes = [dict(r) for r in s.run(
            "MATCH (e:Entity) RETURN e.name AS name, e.type AS type, e.status AS status, e.priority AS priority"
        )]
        edges = [dict(r) for r in s.run(
            "MATCH (a:Entity)-[r]->(b:Entity) WHERE type(r) IN ['DEPENDS_ON','BLOCKS','ENABLES','RELATED_TO'] RETURN a.name AS source, b.name AS target, type(r) AS rel_type"
        )]
    return nodes, edges
