#!/usr/bin/env python3
"""Writes the cues (seconds into each scene) for idea77r from the words of the take. A phrase starting with > is timed at its END."""
import json, re, sys
E = '/tmp/recap/eps/idea77r.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='turnaround', layout='hero', ifyou='if you', count='i counted', front='front page', one='one in', small='small print', half='almost half'),
 's2': dict(kind='silentwall', layout='none', short='short summary', only='only part', wrote='i wrote', two='two abstracts', count='the count', oneh='one in a hundred', n23='twenty-three', lm='language', ag='>agent', year='a year', oneq='one in four', share='the share', four='four times', tiny='tiny'),
 's3': dict(kind='edgepile', layout='right', e16='>quantum papers', e22='>twenty-two thousand', across='across', emon='>forty thousand', sept='september', inoct='in october', capped='capped', every='every submitter', two='two a', some='something', andthe='and the', abst='abstracts', barely='barely'),
 's4': dict(kind='longstrips', layout='none', drew='i drew', ahundred='a hundred', pulled='pulled the', every='every passage', guessed='i guessed', twelve='twelve', f58='fifty-eight', nearly='nearly', usually='usually', short='short note', aid='ai disclosure', tucked='tucked'),
 's5': dict(kind='whatfor', layout='right', notj='not just', spell='spell-checking', eight0='only eight', eight='they used', wording='wording', code='code', rese='the research', some='>itself', vig='derivations', deriv='derivations', proofs='proofs', ana='analysis', chk='checking', few='a few', dev='developed', orr='or ran', ran='ran the', draf='drafted', authors='the authors', checked='checked', how='and how', mention='mention', three='three'),
 's6': dict(kind='booktown', layout='hero', dec='december', eightp='eight papers', outof='out of', five='five of', wording='wording', then='eight then', f58='fifty-eight', now='now', seven='seven times', intw='in twelve'),
 's7': dict(kind='fourdoubts', layout='right', ah='a hundred', draw='draw', true='the true', any='anywhere', f40='forty', f57='fifty-seven', oner='one reader', that='that proposed', anote='a note', decl='declare', notw='not what', asks='asks authors', discl='disclose', partof='part of', andthis='and this', group='research group', reads='reads every', form='for mathematics', quar='quarter', apr='april', four='four in'),
 's8': dict(kind='twelvedoors', layout='none', stands='it stands', inthis='in this', nearly='nearly', ayear='a year', onein='one in', own='own words', justn='just not', front='front page', half8='half of my', held='held', mybig='my biggest', g12='twelve', ifound='i found', f58e='>fifty-eight', nextt='next', every='every month', tofind='to find', turned='turned'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    if sc['id'] not in CUES: sc['viz'] = dict(kind='orbit', c=[1400, 540], R=340); continue
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout'); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if lay == 'none': sc.pop('layout', None)
    else: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz'].get('T'))
