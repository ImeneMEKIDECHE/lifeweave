"""Offline checks. HTTP integration tests use a fresh loopback port and temp dir."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

import atlas


class GraphChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        copy = Path(temp.name) / 'copy.rl'
        shutil.copyfile(atlas.SEED, copy)
        db = atlas.database(copy)
        db.__enter__()
        self.addCleanup(db.__exit__, None, None, None)

    def test_seed_contains_only_fictional_data(self):
        d = atlas.snapshot(False)
        self.assertEqual(len(d['edges']), 14)
        self.assertEqual(len(d['nodes']), 13)
        self.assertEqual(atlas.graph.get_source_count(), 5)
        for k in atlas.nora.KATOMS:
            row = d['nodes'][k['id']]
            self.assertEqual(row['content'], k['content'])
            self.assertEqual(row['status'], k['status'])
            self.assertEqual(row['source'], next(s for s in atlas.nora.SOURCES if s['id']==k['source_id']))
        with atlas.graph._db() as db:
            self.assertEqual(list(db.execute('MATCH (n) RETURN count(n) AS total'))[0]['total'], 18)

    def test_all_paths_and_sources(self):
        atlas.weave()
        d = atlas.snapshot(True)
        self.assertEqual(len(d['changes']), 6)
        for r in d['changes']:
            here = r['trigger_id']
            self.assertEqual(d['nodes'][here]['source']['id'], 'S006')
            for step in r['path_steps']:
                self.assertEqual(here, step['from_id'])
                self.assertIn((here,step['rel'],step['to_id']),
                              [(e['from_id'],e['rel_type'],e['to_id']) for e in d['edges']])
                here = step['to_id']
            self.assertEqual(here, r['affected_id'])
            self.assertEqual(d['nodes'][here]['source']['title'], r['evidence_source'])
        self.assertEqual(d['previews'], {'C003': {'P001':['C002'], 'P002':[]}})
        self.assertEqual(d, atlas.snapshot(True))

    def test_remove_evidence_and_rename_source(self):
        ids = atlas.nora.ingest_new_discovery()['new_katom_ids']
        self.assertTrue(atlas.graph.delete_katom('C004'))
        with atlas.graph._db() as db:
            db.execute("MATCH (s:Source {id:'S001'}) SET s.title='Changed in test'")
        results = {r.affected_id:r for r in atlas.engine.analyze_impact(ids)}
        self.assertNotIn('I001',results)
        self.assertNotIn('C004',results)
        self.assertEqual(results['A001'].evidence_source, 'Changed in test')
        self.assertIn('P001',results)

    def test_change_shared_blocker(self):
        atlas.weave()
        self.assertTrue(atlas.graph.add_relationship('C002','P002','BLOCKS','Test'))
        self.assertEqual(atlas.snapshot(True)['previews']['C002'], {'P001':['C003'],'P002':['C003']})
        self.assertTrue(atlas.graph.update_katom_status('C003','resolved'))
        self.assertEqual(atlas.snapshot(True)['previews'], {'C002':{'P001':[],'P002':[]}})


def browser():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}),
                                      urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


class HTTPChecks(unittest.TestCase):
    def start(self):
        self.server = subprocess.Popen([sys.executable, str(atlas.ROOT / 'atlas.py')],
            env=dict(os.environ, ATLAS_DATA=self.temp.name, PORT=str(self.port),
                     ATLAS_HOST='127.0.0.1', ATLAS_SECURE='0'))
        self.addCleanup(self.stop)
        for _ in range(100):
            try:
                if self.call(browser(),'health')['ready']:
                    return
            except urllib.error.URLError:
                time.sleep(.05)
        self.fail('server failed to start')

    def stop(self):
        if self.server.poll() is None:
            self.server.terminate()
            self.server.wait(timeout=5)

    def call(self, client, route='graph'):
        write = route in ('weave','reset')
        req = urllib.request.Request(f'http://127.0.0.1:{self.port}/{route}',
              method='POST' if write else 'GET',headers={'X-Atlas':'1'} if write else {})
        with client.open(req,timeout=5) as response:
            return json.load(response)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            self.port = sock.getsockname()[1]
        self.start()

    def test_concurrent_sessions_and_expiry(self):
        clients = [browser() for _ in range(6)]
        with ThreadPoolExecutor(max_workers=6) as pool:
            writes = list(pool.map(lambda c: self.call(c,'weave'), clients))
            self.assertTrue(all(len(d['changes'])==6 for d in writes))
            self.assertEqual(len(list(Path(self.temp.name).glob('atlas-*.rl'))),6)
            list(pool.map(lambda c: self.call(c,'reset'),clients[::2]))
            self.assertEqual([len(d['changes']) for d in pool.map(self.call,clients)], [0,6,0,6,0,6])
        for path in Path(self.temp.name).glob('atlas-*.rl'):
            os.utime(path, (1,1))
        self.assertEqual(self.call(clients[1])['changes'],[])
        self.assertFalse(list(Path(self.temp.name).glob('atlas-*.rl')))

    def test_restart_replay_isolation(self):
        digest = hashlib.sha256(atlas.SEED.read_bytes()).digest()
        a,b = browser(),browser()
        before = self.call(a)
        after = self.call(a,'weave')
        self.assertEqual(len(after['changes']),6)
        self.assertEqual(self.call(a,'weave'),after)
        self.assertEqual(self.call(b),before)
        self.stop()
        self.start()
        self.assertEqual(self.call(a),after)
        self.assertEqual(self.call(b),before)
        second = self.call(b,'weave')
        self.assertEqual(self.call(a,'reset'),before)
        self.assertEqual(self.call(b),second)
        self.assertEqual(self.call(a,'weave')['changes'],after['changes'])
        self.assertEqual(hashlib.sha256(atlas.SEED.read_bytes()).digest(),digest)
        for name in ('atlas.py','fixtures/nora-atlas.rl','.env','graph/../config.py'):
            with self.assertRaises(urllib.error.HTTPError) as err:
                self.call(a,name)
            self.assertEqual(err.exception.code,404)
            err.exception.close()
