"""Contract tests with synthetic extractor output. No SDK or key needed."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import atlas
import atlas_live


class Live(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        data = patch.object(atlas, 'DATA', Path(temp.name))
        data.start()
        self.addCleanup(data.stop)
        self.before,self.token = atlas.session('weave','')
        self.text = 'My employer granted two free days a week for my projects.'
        self.raw = {'katoms':[dict(name='Shorter working week',type='Decision',content=self.text),
                              dict(name='four hours per week', type='Constraint')],
                    'relationships':[{'from':'Shorter working week','to':'Four Hours Per Week',
                                      'type':'ENABLES','description':'The time limit was lifted.'}]}

    def plan(self):
        return atlas_live.validate(self.raw,self.before['nodes'],self.text)

    def test_preview_reuse_and_confirm(self):
        plan = self.plan()
        self.assertEqual(len(plan['atoms']),1)
        self.assertEqual(plan['reused'], ['C003'])
        self.assertEqual(self.before,atlas.session('graph',self.token)[0])
        after = atlas.commit_live(self.token,plan)
        self.assertEqual(after['nodes']['P002']['status'],'feasible')
        self.assertEqual(after['nodes']['C003']['status'],'resolved')
        self.assertEqual(after['nodes'][plan['atoms'][0]['id']]['source']['content'],self.text)
        self.assertFalse(after['previews'])
        self.assertEqual(after,atlas.session('graph',self.token)[0])
        self.assertFalse(atlas.session('graph','')[0]['live'])
        with self.assertRaises(ValueError):
            atlas.commit_live(self.token,plan)
        self.assertFalse(atlas.session('reset',self.token)[0]['live'])

    def test_invalid_edges(self):
        for key,value in [('type','INVALID'),('to','Missing'),('to','Shorter working week'),('from','C003')]:
            with self.subTest(key=key):
                with patch.dict(self.raw['relationships'][0], {key:value}):
                    with self.assertRaises((ValueError,KeyError)):
                        self.plan()

    def test_related_does_not_remove_limit(self):
        self.raw['relationships'][0]['type']='RELATED_TO'
        after = atlas.commit_live(self.token,self.plan())
        self.assertEqual(after['live']['changes'],[])
        self.assertEqual(after['nodes']['C003']['status'],'active')

    def test_failed_write_preserves_session(self):
        with patch.object(atlas.graph,'add_relationship',return_value=False):
            with self.assertRaises(RuntimeError):
                atlas.commit_live(self.token,self.plan())
        self.assertEqual(self.before,atlas.session('graph',self.token)[0])

    def test_no_paid_default_route(self):
        with patch.dict(os.environ, {'ANTHROPIC_API_KEY':''}):
            self.assertFalse(atlas_live.configure())
        self.assertFalse({'/preview','/confirm'} & {r.path for r in atlas.app.routes})
