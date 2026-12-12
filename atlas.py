"""One Uvicorn process. All graph work runs synchronously under STORE_LOCK."""
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
import asyncio
import json
import os
import re
import secrets
import shutil
import time

from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

import demo_nora as nora
import impact_engine as engine
import relate_graph as graph

ROOT = Path(__file__).resolve().parent
SEED = ROOT / 'fixtures/nora-atlas.rl'
DATA = Path(os.environ.get('ATLAS_DATA', ROOT / '.atlas-data')).resolve()
TTL = 86400
COOKIE = 'lifeweave_atlas_v1'
STORE_LOCK = Lock()
LIVE = False
PENDING = {}
BUSY = set()


@contextmanager
def database(path):
    previous = graph._DB_FILE
    graph._DB_FILE = str(path)
    try:
        yield
    finally:
        graph._schema_done.discard(str(path))
        graph._DB_FILE = previous


def build_seed():
    """Only for release preparation. Never copy a user's live database."""
    with TemporaryDirectory(dir=SEED.parent) as temp:
        path = Path(temp) / 'seed.rl'
        with database(path):
            nora.seed_research_graph()
            # Both links are explicit in the March 2022 journal (S001).
            graph.add_relationship('I001', 'P001', 'RELATED_TO',
                                   'The original navigator sketch specifies multilingual voice access.')
            graph.add_relationship('A001', 'C004', 'RELATED_TO',
                                   'Nora believed a voice interface would require a development team.')
            snapshot(False)
        path.replace(SEED)


def event():
    with graph._db() as db:
        rows = list(db.execute('MATCH (e:AtlasEvent) RETURN e.payload AS payload'))
    if len(rows) > 1:
        raise RuntimeError('Duplicate discovery')
    return json.loads(rows[0]['payload']) if rows else []


def weave():
    if event():
        return
    ids = nora.ingest_new_discovery()['new_katom_ids']
    results = engine.analyze_impact(ids)
    if not results:
        raise RuntimeError('No paths found')
    engine.apply_status_updates(results)
    with graph._db() as db:
        db.execute('CREATE (:AtlasEvent {payload: $p})',
                   {'p': json.dumps([asdict(r) for r in results])})


def previews(changes, nodes, edges):
    """For each shared active obstacle, remove just that edge source in memory."""
    active = {}
    for result in changes:
        if result['impact_type'] != 'FEASIBILITY_CHANGE':
            continue
        target = result['affected_id']
        active[target] = sorted(
            e['from_id'] for e in edges if e['rel_type'] == 'BLOCKS'
            and e['to_id'] == target and nodes[e['from_id']]['status'] == 'active')
    options = {}
    for blocker in sorted({b for ids in active.values() for b in ids}):
        affected = {target: [b for b in ids if b != blocker]
                    for target, ids in active.items() if blocker in ids}
        if len(affected) > 1:
            options[blocker] = affected
    return options


def snapshot(discovered):
    nodes = {k['id']: dict(k, source=graph.get_source_for_katom(k['id']))
             for k in graph.get_all_katoms()}
    edges = graph.get_all_relationships()
    original = event()
    with graph._db() as db:
        records = list(db.execute('MATCH (e:LiveEvent) RETURN e.payload AS payload'))
    live = json.loads(records[0]['payload']) if records else None
    latest = live['changes'] if live else []
    changes = latest + [r for r in original if r['affected_id'] not in {x['affected_id'] for x in latest}]
    expected = nora.KATOMS + (nora.NEW_DISCOVERY_KATOMS if discovered else [])
    if live:
        expected = expected + [{'id':kid} for kid in live['ids']]
    minimum = len(nora.RELATIONSHIPS) + 2 + (len(nora.NEW_DISCOVERY_RELATIONSHIPS) if discovered else 0)
    if (set(nodes) != {k['id'] for k in expected} or len(edges) < minimum
            or bool(changes) != discovered or any(not k['source'] for k in nodes.values())):
        raise RuntimeError('Incomplete Nora store')
    keys = {(e['from_id'], e['rel_type'], e['to_id']) for e in edges}
    for r in changes:
        if any((p['from_id'], p['rel'], p['to_id']) not in keys for p in r['path_steps']):
            raise RuntimeError('Missing evidence')
        if r['after_status'] in ('resolved', 'feasible') and nodes[r['affected_id']]['status'] != r['after_status']:
            raise RuntimeError('Missing status update')
    return dict(nodes=nodes, edges=edges, changes=changes, live=live, original=original, enabled=LIVE,
                previews=previews(changes, nodes, edges), note=nora.NEW_DISCOVERY_SOURCE)


def session(action, token):
    # Only existing unexpired server-issued tokens can select files.
    with STORE_LOCK:
        DATA.mkdir(parents=True, exist_ok=True)
        now = time.time()
        files = [p for p in DATA.glob('atlas-*.rl') if re.fullmatch('atlas-[a-f0-9]{64}', p.stem)]
        for p in files:
            if now - p.stat().st_mtime > TTL:
                p.unlink()
        path = DATA / ('atlas-' + token + '.rl') if re.fullmatch('[a-f0-9]{64}', token) else None
        if path and path.is_file() and action != 'reset':
            with database(path):
                return snapshot(True), token
        # A fresh temporary copy keeps Relate from ever opening the tracked seed.
        with TemporaryDirectory(dir=DATA) as temp:
            working = Path(temp) / 'working.rl'
            shutil.copyfile(SEED, working)
            with database(working):
                if action == 'weave':
                    if sum(p.exists() for p in files) >= 1000:
                        raise RuntimeError('Session capacity reached')
                    weave()
                result = snapshot(action == 'weave')
            if action == 'weave':
                token = secrets.token_hex(32)
                working.replace(DATA / ('atlas-' + token + '.rl'))
                return result, token
            if path and action == 'reset':
                path.unlink(missing_ok=True)
            return result, None


def commit_live(token, plan):
    import atlas_live
    with STORE_LOCK:
        path = DATA / ('atlas-' + token + '.rl')
        with TemporaryDirectory(dir=DATA) as temp:
            copy = Path(temp) / 'candidate.rl'
            shutil.copyfile(path, copy)
            with database(copy):
                if snapshot(True)['live']:
                    raise ValueError('Replay before adding another entry')
                ids, results = atlas_live.integrate(plan)
                payload = dict(ids=ids, changes=[asdict(r) for r in results],
                               source=plan['source'], reused=plan['reused'])
                with graph._db() as db:
                    db.execute('CREATE (:LiveEvent {payload: $p})', {'p':json.dumps(payload)})
                result = snapshot(True)
                keys = {(e['from_id'],e['rel_type'],e['to_id']) for e in result['edges']}
                if any((e['from_id'],e['rel_type'],e['to_id']) not in keys for e in plan['edges']):
                    raise RuntimeError('Missing edge')
            copy.replace(path)
            return result


async def local_note(request):
    import atlas_live
    def error(message, status=400):
        return JSONResponse({'error':message}, status, headers={'Cache-Control':'no-store'})
    host = request.headers.get('host','')
    port = os.getenv('PORT','8504')
    token = request.cookies.get(COOKIE,'')
    if (not LIVE or request.client.host != '127.0.0.1'
            or host not in ('localhost:'+port, '127.0.0.1:'+port)
            or request.headers.get('origin') != 'http://'+host
            or request.headers.get('X-Atlas') != '1' or not re.fullmatch('[a-f0-9]{64}',token)):
        return error('Live entries require the local demo and a woven journal.',403)
    try:
        if not 0 < int(request.headers.get('content-length','0')) <= 12500:
            return error('Please use a shorter entry.')
        body = await request.json()
        current, active = session('graph',token)
        if not active or current['live']:
            return error('Reload the atlas and replay the journal first.',409)
        for key in list(PENDING):
            if PENDING[key][0] < time.monotonic():
                PENDING.pop(key)
        if token in BUSY:
            return error('A preview is underway.',409)
        if request.url.path == '/confirm':
            draft = PENDING.pop(token,None)
            if not draft or draft[1] != body.get('receipt'):
                return error('Preview expired. Preview the note again.',409)
            plan = draft[2]
            resolved = body.get('resolved')
            if not isinstance(resolved,list):
                raise ValueError('Missing review')
            for i,edge in enumerate(plan['edges']):
                target = current['nodes'].get(edge['to_id'],{})
                if (target.get('type')=='Constraint' and target['status']=='active'
                        and edge['rel_type'] in ('ENABLES','RELATED_TO')):
                    edge['rel_type'] = 'ENABLES' if i in resolved else 'RELATED_TO'
            result = commit_live(token,plan)
        else:
            text = atlas_live.field(body.get('text'), 2500)
            if BUSY:
                return error('Another preview is underway. Please retry.',429)
            BUSY.add(token)
            try:
                plan = await asyncio.to_thread(atlas_live.extract,text,current['nodes'])
            finally:
                BUSY.discard(token)
            receipt = secrets.token_hex(16)
            PENDING[token] = (time.monotonic()+300,receipt,plan)
            result = dict(receipt=receipt,plan=plan)
        return JSONResponse(result,headers={'Cache-Control':'no-store'})
    except (ValueError, KeyError, TypeError, AttributeError):
        return error('Could not validate new knowledge. Try a more specific note.')
    except Exception as exc:
        if getattr(exc,'status_code',0) in (401,403):
            return error('Claude authentication failed. Check the server key and restart.',503)
        return error('Could not complete the request. Your atlas is unchanged.',503)


async def endpoint(request):
    action = request.url.path.strip('/')
    headers = {'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'}
    if not action:
        return HTMLResponse((ROOT / 'atlas.html').read_text(), headers=headers)
    if request.method == 'POST' and request.headers.get('X-Atlas') != '1':
        return JSONResponse({'error': 'Missing atlas header'}, 403)
    try:
        if action == 'reset':
            PENDING.pop(request.cookies.get(COOKIE,''),None)
        payload, token = session(action, '' if action == 'health' else request.cookies.get(COOKIE, ''))
    except Exception:
        import logging
        logging.getLogger('uvicorn.error').exception('Atlas operation failed')
        return JSONResponse({'error': 'Store unavailable'}, 503, headers=headers)
    if action == 'health':
        return JSONResponse({'ready': True}, headers=headers)
    response = JSONResponse(payload, headers=headers)
    if token and token != request.cookies.get(COOKIE):
        response.set_cookie(COOKIE, token, max_age=TTL, httponly=True, samesite='strict',
                            secure=os.getenv('ATLAS_SECURE') == '1')
    elif not token and COOKIE in request.cookies:
        response.delete_cookie(COOKIE)
    return response


app = Starlette(routes=[Route(path, endpoint, methods=[method]) for path, method in
                        [('/', 'GET'), ('/graph', 'GET'), ('/weave', 'POST'),
                         ('/reset', 'POST'), ('/health', 'GET')]])

if __name__ == '__main__':
    import uvicorn
    if os.getenv('ATLAS_LIVE')=='1' and os.getenv('ATLAS_HOST','127.0.0.1')=='127.0.0.1':
        try:
            import atlas_live
            LIVE = atlas_live.configure()
        except ImportError:
            LIVE = False
        if LIVE:
            app.routes.extend(Route(path, local_note, methods=['POST']) for path in ('/preview','/confirm'))
        else:
            print('Live extraction unavailable. Check optional dependencies and credentials. Nora remains available.')
    uvicorn.run(app, host=os.getenv('ATLAS_HOST', '127.0.0.1'),
                port=int(os.getenv('PORT', '8504')), access_log=False)
