"""Local, single-threaded server for the fictional Nora atlas."""
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json

import demo_nora as nora
import impact_engine as engine
import relate_graph as graph

ROOT = Path(__file__).resolve().parent
graph._DB_FILE = str(ROOT / 'atlas.rl')


def reset():
    db = graph.get_conn()
    db.execute('MATCH (e:AtlasEvent) DETACH DELETE e')
    if not graph.clear_research_graph():
        raise RuntimeError('Reset failed')
    nora.seed_research_graph()
    # Both links are explicit in the March 2022 journal (S001).
    graph.add_relationship('I001', 'P001', 'RELATED_TO',
                           'The original navigator sketch specifies multilingual voice access.')
    graph.add_relationship('A001', 'C004', 'RELATED_TO',
                           'Nora believed a voice interface would require a development team.')


def history():
    return [json.loads(row['payload']) for row in graph.get_conn().execute(
        'MATCH (e:AtlasEvent) RETURN e.payload AS payload')]


def weave():
    if history():
        return
    try:
        ids = nora.ingest_new_discovery()['new_katom_ids']
        results = engine.analyze_impact(ids)
        if not results:
            raise RuntimeError('No paths found')
        engine.apply_status_updates(results)
        graph.get_conn().execute('CREATE (:AtlasEvent {payload: $p})',
                                 {'p': json.dumps([asdict(r) for r in results])})
        if not history():
            raise RuntimeError('Missing event')
    except Exception:
        reset()
        raise


def snapshot():
    atoms = graph.get_all_katoms()
    return dict(nodes={k['id']: dict(k, source=graph.get_source_for_katom(k['id']))
                       for k in atoms}, edges=graph.get_all_relationships(),
                changes=next(iter(history()), []), note=nora.NEW_DISCOVERY_SOURCE)


class Handler(BaseHTTPRequestHandler):
    timeout = 3
    def respond(self, data, mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.split("?")[0] == "/":
            self.respond((ROOT / 'atlas.html').read_bytes(), 'text/html')
        elif self.path == '/graph':
            self.respond(json.dumps(snapshot()).encode())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.headers.get('X-Atlas') != '1':
            return self.send_error(403)
        if self.path == '/weave':
            weave()
        elif self.path == '/reset':
            reset()
        else:
            return self.send_error(404)
        self.path = '/graph'
        self.do_GET()


if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8504), Handler)
    if not graph.is_seeded() or bool(history()) != nora.is_discovery_ingested():
        reset()
    server.serve_forever()
