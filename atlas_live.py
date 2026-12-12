"""Optional local extension. Never packaged in the public image."""
from datetime import date
import os
import secrets
import unicodedata

import impact_engine
import relate_graph as graph


def configure():
    key = os.getenv('ANTHROPIC_API_KEY', '').strip()
    if not key:
        return False
    try:
        import anthropic
        import llm_research
        client = anthropic.Anthropic(api_key=key, base_url='https://api.anthropic.com',
                                     max_retries=0, timeout=30)
        client.models.list(limit=1, timeout=6)
        llm_research._client = client
        return True
    except Exception:
        return False


def norm(name):
    return ' '.join(unicodedata.normalize('NFKC', name).casefold().split())


def field(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or '\0' in value:
        raise ValueError('Invalid field')
    return value.strip()


def validate(raw, nodes, text):
    lookup = {norm(k['name']): k for k in nodes.values()}
    lookup.update({norm(k['id']): k for k in nodes.values()})
    atoms, edges, reused = [], [], []
    if not 1 <= len(raw['katoms']) <= 4 or len(raw['relationships']) > 6:
        raise ValueError('Invalid size')
    for item in raw['katoms']:
        name = field(item['name'], 80)
        kind = item['type']
        if kind not in graph.KATOM_TYPES:
            raise ValueError('Invalid type')
        if norm(name) in lookup:
            old = lookup[norm(name)]
            if old['type'] != kind:
                raise ValueError('Ambiguous name')
            if old['id'] in nodes:
                reused.append(old['id'])
            continue
        atom = dict(id='L'+secrets.token_hex(8), name=name, type=kind,
                    content=field(item['content'], 1200),
                    domain=field(item.get('domain','general'), 60),
                    status='dormant' if kind in ('Idea','Project') else 'active',
                    is_inferred=item.get('is_inferred') is not False,
                    confidence=max(0.0, min(1.0, float(item.get('confidence', .5)))))
        atoms.append(atom)
        lookup[norm(name)] = atom
        if item.get('id'):
            lookup.setdefault(norm(field(item['id'],80)),atom)
    if not atoms:
        raise ValueError('No new atoms')
    seen = set()
    for edge in raw['relationships']:
        a,b = (lookup[norm(field(edge[k], 100))] for k in ('from','to'))
        rel = edge['type']
        if rel not in graph.REL_TYPES or a['id']==b['id'] or a['id'] in nodes:
            raise ValueError('Invalid edge')
        if b['type']=='Constraint' and rel in ('SUPERSEDES','CONTRADICTS'):
            rel = 'RELATED_TO'
        if rel == 'BLOCKS' and (a['type'] != 'Constraint' or b['type'] not in ('Project','Idea')
                                or b['status']=='feasible'):
            raise ValueError('Invalid obstacle')
        if rel == 'ENABLES' and b['type']=='Constraint' and b['status']!='active':
            raise ValueError('Already resolved')
        if rel == 'CONTRADICTS' and b['type'] not in ('Fact','Decision'):
            raise ValueError('Invalid contradiction')
        pair = (a['id'],b['id'])
        if pair in seen:
            continue
        seen.add(pair)
        edges.append(dict(from_id=a['id'],to_id=b['id'],rel_type=rel,
                          description=field(edge['description'], 480)))
    return dict(atoms=atoms, edges=edges, reused=list(set(reused)), text=text,
                date=date.today().isoformat(), source='S'+secrets.token_hex(8))


def extract(text, nodes):
    from llm_research import extract_katoms
    context = [[k['id'],k['name'],k['type'],k['status'],k['content']] for k in nodes.values()]
    return validate(extract_katoms(text, 'Journal', date.today().isoformat(), context=context), nodes, text)


def integrate(plan):
    source = plan['source']
    if not graph.add_source(source,'Journal','New journal entry',plan['date'],plan['text']):
        raise RuntimeError('Source failed')
    ids = []
    for k in plan['atoms']:
        if not graph.add_katom(k['id'], k['type'], k['name'], k['content'], k['status'],
                               k['domain'],k['confidence'],source,k['is_inferred']):
            raise RuntimeError('Atom failed')
        ids.append(k['id'])
    for kid in ids + plan['reused']:
        if not graph.add_source_mention(source,kid):
            raise RuntimeError('Mention failed')
    for e in plan['edges']:
        if not graph.add_relationship(e['from_id'],e['to_id'],e['rel_type'],e['description'],is_inferred=True):
            raise RuntimeError('Edge failed')
    # Only direct or two-hop causal paths can carry an assessment here.
    results = impact_engine.analyze_impact(ids, max_hops=2)
    results = [r for r in results if [s['rel'] for s in r.path_steps] in
               (['ENABLES'],['ENABLES','BLOCKS'],['CONTRADICTS'])]
    for r in results:
        if r.impact_type=='CONSTRAINT_RESOLVED':
            graph.update_katom_status(r.affected_id,'resolved')
    for r in results:
        if r.impact_type=='FEASIBILITY_CHANGE':
            r.remaining_constraints = [b['name'] for b in graph.find_blockers_of(r.affected_id)
                                       if b['status']=='active']
            if not r.remaining_constraints:
                r.after_status = 'feasible'
                r.description = 'No active blockers remain in the recorded graph.'
    impact_engine.apply_status_updates(results)
    return ids, results
