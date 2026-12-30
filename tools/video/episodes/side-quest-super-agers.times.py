#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take."""
import json, re
E = '/tmp/recap/eps/sqagers.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='latebloom', people='some people really', after='after fifty', yale='A Yale', half='nearly half', check='I checked', luck='could be luck', late='peak late', rare='rare few', three='Three answers'),
  's2': dict(kind='lifepeaks', layout='hero', mapped='mapped when', speed='Speed of', digits='Memory for', string='string of', faces='Reading emotions', forty='from forty', sixty='to sixty', words='vocabulary', caution='One caution', people='different people', same='not the same', through='through life'),
  's3': dict(kind='onebyone', layout='none', people='people one', one='one by', study='The Yale', more='more than eleven', up='for up', twelve='twelve years', n32='Thirty-two', n28='Twenty-eight', n45='Forty-five', higher='scored higher', faster='walked faster', did='did one', ageing='ageing to', little='a little'),
  's4': dict(kind='tideluck', layout='right', improved='improved', gain='any gain', two='two sittings', noisy='are noisy', once='one twice', twice='twice', moves='moves', suppose='suppose', nobody='nobody truly', slipped='slipped', howmany='How many', alone='luck alone', noise='test noise', about='about twenty-eight', found='study found', walking='Walking holds', stricter='stricter bar', tseven='twenty-seven', faster='walked faster', against='against about', some='some people', nearly='Nearly half'),
  's5': dict(kind='stillwater', layout='none', eighty='over eighty', memory='the memory', twenty='twenty or', improve='do not improve', hold='They hold', team='One team', followed='followed', two='two hundred', examined='examined', seventy='seventy-nine', brains='their brains', outer='outer layer', never='Some never', others='Others built', untouched='untouched', share='What else', close='Close relationships', quicker='quicker', less='less anxiety', edge='small edge'),
  's6': dict(kind='ninewindows', layout='right', shown='Now what', way='one way', often='Not how', madrid='in Madrid', same='the same', blood='the blood', computer='a computer', given='given', facts='facts', about='about each', tell='could tell', only='only two'),
  's7': dict(kind='whicharrow', layout='hero', nobody='nobody knows', healthy='healthy brain', sociable='sociable', cheerful='cheerful', quick='quick on', notother='not the', trial='No trial', so='So do', words='Your words', faster='walk faster', rare='rare few', everything='nearly everything', what='What they', itis='It is'),
}
LAY = json.load(open('/tmp/recap/eps/sqagers.layout.json')) if False else {}
def find(sid, phrase, end=False):
    ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    c = dict(CUES.get(sc['id'], dict(kind='latebloom', after='a', yale='a', half='a', luck='a', late='a', rare='a', three='a') if 0 else {}))
    if not c: c = dict(CUES['s1']); sc['viz'] = dict(kind='latebloom', c=[960, 540], R=540, T={k: 1.0 for k in c}); continue
    kind = c.pop('kind'); lay = c.pop('layout', sc.get('layout')); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, **(dict(clear=1) if sc['id'] in ('s3', 's4', 's5', 's6') else {}), T={k: find(sc['id'], v.lstrip('>'), v.startswith('>')) for k, v in c.items()})
    if lay == 'none': sc.pop('layout', None)
    elif lay: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False); print({sc['id']: sc['viz']['T'] for sc in ep if sc['id'] in CUES})
