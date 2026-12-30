#!/usr/bin/env python3
"""Writes the cues (seconds into each scene) for idea84 from the words of the take. A phrase starting with > is timed at its END."""
import json, re
E = '/tmp/recap/eps/idea84.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='retitle', layout='hero', ftitle='first title', claim='first claim', changed='changed', draft='A draft', room='room-temperature', sup='superconductivity', printed='The printed', evid='evidence', above='above', c3='>celsius', shrank='shrank', surv='survived', normal='Is that', shrink='claims shrink', revised='revised', counted='I counted'),
 's2': dict(kind='shelved', layout='none', keeps='keeps every', version='>every version', ftitle='first title', beside='beside', last='>the last', took='I took', thou='>quantum-physics papers', oct='october', five='Five hundred', s65='>sixty-five', of='Of those', t133='>thirty-three', changed='changed', about='About one', four='>in four'),
 's3': dict(kind='wordmask', layout='right', fixed='I fixed', strong='strong', first='first', optimal='optimal', universal='universal', hedges='hedges', towards='towards', evidence='evidence', possible='possible', eight='Eight titles', weaker='weaker', eight2='Eight got', stronger='stronger', hund='one hundred', s17='>seventeen', move='move', lists='My word', changes='the changes', read='So I', myself='>myself'),
 's4': dict(kind='sealedorder', layout='none', knows='knows', first='first', expect='expect', shown='was shown', a='title a', b='title b', coin='a coin', order='the order', key='the key', sight='>of sight', rule='The rule', more='claims more', one='One the', other='the other', subj='a different', same='or the', ex1='In one', factor='factor', poly='>polynomial time', became='became', method='>the method', ex2='In another', rev='reverse', power='the power', strat='>a strategy', became2='became the', simu='>simulate it'),
 's5': dict(kind='openkey', layout='hero', opened='opened', key='>the key', p39='In thirty-nine', less='claims less', p30='In thirty it', more='>claims more', m30='In thirty more', moved='>moved', l34='And in', same='same claim', words='>other words', vs='Thirty-nine against', v30='>against thirty', lean='a lean', law='>a law', toss='Toss', six9='>times', one6='about one', in6='>in six', heads='>or more'),
 's6': dict(kind='dryingline', layout='none', famous='the famous', rule='the rule', hundred='every hundred', seven='seven', smaller='>smaller claim', five='five', bigger='>bigger one', four='one in four', change='changes', first='A first', draft='a draft', counts='counts', person='a person', machine='a machine', drafts='>reading drafts', catch='The catch', reader='one reader', ai='the AI', guess='guess', later='the later', field='One field', weeks='three weeks'),
 's7': dict(kind='secondlight', layout='right', four='Four of', held='held', next='Next', second='a second', pairs='>pairs', because='because', nothing='nothing', every='Every pair', key='the key', labels='my labels', public='public', sort='Sort', you='>yourself'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout'); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if lay == 'none': sc.pop('layout', None)
    else: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
for sc in ep: print(sc['id'], sc['viz']['T'])
