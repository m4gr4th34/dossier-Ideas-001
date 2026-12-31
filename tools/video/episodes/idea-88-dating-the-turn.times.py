#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END; phrase|n takes the nth place it is said."""
import json, re
E = '/tmp/recap/eps/idea88.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r"[^a-z0-9-]", '', w.lower())
CUES = {
 's1': dict(kind='leafturn', layout='hero', few='few', dec='December', half='half', change='A change', date='date', looking='looking', found='I found', one='found one', passed='It passed', seti='set for', better='better', two='by two', off='off'),
 's2': dict(kind='dealtfans', layout='none', thirty='Thirty', papers='papers', every='every', all='>in all', each='each one', notes='the notes', back='the back', authors='authors', before='Before', wrote='I wrote', guesses='>five guesses', main='The main', turn='the turn', june='June'),
 's3': dict(kind='countframe', layout='right', almost='almost', seven='Seven', then='Then June', six='Six', five='>in five', by='By November', thirteen='thirteen', of30='>thirteen of thirty', andacross='And across', half='half', credited='credited', proofs='proofs', deriv='derivations', checks='checks', wording='wording'),
 's4': dict(kind='fivebells', layout='none', all='All five', true='true', turnfell='turn fell', august='August', november='November', wrote='I wrote', injune='June', finished='finished', itwasnot='It was not', onemore='one more', last='for last'),
 's5': dict(kind='paperfleet', layout='right', runs='runs', tracker='tracker', notes='>notes', thirty='thirty', allof='All of', person='a person', checked='checked', nineteen='nineteen', twenty='>twenty', kept='I kept', until='until', rule='the rule', number='number', outside='outside', oneof='one of us', opened='>opened', thenopen='Then I'),
 's6': dict(kind='climbingvine', layout='none', ninety='>ninety-five', about='About', not_='Not one', by='By its', oneinfive2='one in five|2', august='August', september='September', three='>in three', steep='steep', notonly='It is not', mathematics='mathematics', four='Four', quarter='A quarter', andpapers='And papers', fast='>just as fast'),
 's7': dict(kind='elevenchimes', layout='right', small='my small', tracker='big tracker', ten='>in ten', notis='do not', stood='stood', ifjunes="If June's", adraw='a draw', about='about', onetime='one time', fortythree='>forty-three', notcertainly='Not certainly', thetracker='The tracker files', under='under', main='main', only='only', mydraw='My draw', cross='cross-listed', butthirty='But thirty', cansee='It can see', cannot='cannot'),
 's8': dict(kind='underground', layout='none', show='These notes', say='say', notwhat='Not what', arxiv='ArXiv', allows='allows', declared='declared', inmay='And in May', ban='one-year', sopart='So part', telling='telling', usingai='not only', cannot='cannot', separate='separate'),
 's9': dict(kind='moondial', layout='hero', date='date', moves='moves', august='August', augustcut='write-up', guess='guess', held='held', headline='headline', passing='Passing', right='being right', next='Next', hundred='a hundred', papers='papers', luck='luck'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); phrase, _, nth = phrase.lstrip('>').partition('|'); nth = int(nth or 1); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b:
            nth -= 1
            if not nth: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
PX = dict(s7=50)          # px on a title, only where the words would not fit
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout'); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k.rstrip('_'): find(sc['id'], v) for k, v in c.items()})
    if sc['id'] in PX: next(e_ for e_ in sc['screen'] if e_['t'] == 'title')['px'] = PX[sc['id']]
    if lay == 'none': sc.pop('layout', None)
    else: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz']['T'])
