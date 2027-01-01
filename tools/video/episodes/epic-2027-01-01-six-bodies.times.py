#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END; a * before the phrase takes its SECOND place in the scene.
Nothing is typed in as seconds: re-run on any take of the same words. Number words also match as digits."""
import json, re
E = '/tmp/recap/eps/epic0101.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
CUES = {
 's1': dict(kind='e1open', thumb=('infinity', 0), law='law of', now='Now take', six='six objects', allows='law allows', apart='apart', infinity='infinity', less='less than', second='second', nothing='Nothing', motion='The motion', moment='moment', that='That such', known='known since', y1992='1992', paper='A paper', stronger='stronger', freak='freak case'),
 's2': dict(kind='e1old', wrote='wrote down', fifteen='fifteen', problems='problems', first='The first', this='exactly this', start='Start some', always='always follow', forever='forever', his='His guess', every='every start', pencil='pencil', possible='possible', never='and never', seen='seen', in92='In 1992', built='built', five='five bodies', guess2='The guess', example='one example', rare='infinitely rare'),
 's3': dict(kind='e1claim', right='right up', five='five bodies', almost='Almost every', start='start lives', lives='lives', forever='forever', six='six bodies', wrong='wrong', share='real share', all='all possible', small='small', hit='hit by', throwing='throwing', darts='darts', ends='ends in', time='time', any='For any', masses='masses', plane='In a plane', space='in space'),
 's4': dict(kind='e1how', two='Two of', lock='lock into', each='each other', pair='That pair', between='between', four='other four', messenger='messenger', visit='Each visit', tightens='tightens', energy='the energy', flings='flings', faster='faster', so='So the', longer='longer', less='less time', add='Add up', many='many trips', total='the total', finite='finite', when='When that', up='>time is up', bodies='bodies are', far='infinitely far', apart='apart'),
 's5': dict(kind='e1six', six='six', every='every trip', smaller='smaller target', room='room for', left='left', five='With five', trips='the only', longer='longer each', away='run away', faster='faster and', never='clock never', sixth='With a', body='sixth body', shrink='trips shrink', then='Then the', runs='>run out'),
 's6': dict(kind='e1catch', catch='the catch', unnamed='unnamed', paper='The paper', pages='pages', release='in a release', hundred='hundred', raw='raw research', data='data', what='What it', halves='both halves', written='written out', checking='proof-checking', proof='a proof', verify='verify', read='I read', say='they say', nrun='I have not', runthat='run that', found='and I found', verdict='verdict', names='paper names', weak='weak point', four='four computer', inside='inside the', step='step'),
 's7': dict(kind='e1not', forecast='forecast', bodies='The bodies', points='points', speeds='their speeds', limit='limit', real='Real bodies', size='size', rel='and relativity', speed='the speed', second='And one', shrink='Shrink', same='the same', ends='motion ends', sooner='sooner', news='The news', simplest='The simplest', promise='promise a', future='future', fromsix='From six', even='not even', always='always'),
 's8': dict(kind='e1score', size='Size', question='A question', both='both ways', proof='Proof', exists='exists', nobody='nobody', reach='Reach', own='own depends', nine='Nine out', but='But it', course='physics course', newton="Newton's", end='end', six='six bodies', freak='freak accident'),
}
DIG = {'six': '6', 'fifteen': '15', 'three': '3', 'five': '5', 'two': '2', 'four': '4', 'one': '1'}
same = lambda a, b: a == b or DIG.get(b) == a or DIG.get(a) == b
def find(sid, phrase):
    end = '>' in phrase[:2]; nth = 1 if '*' in phrase[:2] else 0; ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>*').split()]; hits = [i for i in range(len(a) - len(b) + 1) if all(same(p, q) for p, q in zip(a[i:i + len(b)], b))]
    if len(hits) <= nth: raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
    i = hits[nth]; return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
import os
KN = open('/tmp/recap/src/viz3.py').read()
for sc in ep:
    if sc['id'] in CUES and 'def k_%s(' % CUES[sc['id']]['kind'] not in KN: CUES.pop(sc['id'])
    if sc['id'] not in CUES: sc['viz'] = dict(kind='e1blank', c=[960, 540], R=540, T={}); continue
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); th = c.pop('thumb', None); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if th: sc['viz']['thumb'] = round(sc['viz']['T'][th[0]] + th[1], 2)
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz'].get('T'))
