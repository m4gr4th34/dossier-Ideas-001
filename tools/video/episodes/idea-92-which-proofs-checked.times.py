#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END; a * before the phrase takes its SECOND place in the scene.
Nothing is typed in as seconds: re-run on any take of the same words. Number words also match as digits."""
import json, re
E = '/tmp/recap/eps/idea92.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
CUES = {
 's1': dict(kind='i9open', thumb=('read', 0.2), released='released', n821='821', papers='papers', ai='AI', some='Some of', each='each be', work='>life\'s work', nobody='Nobody', read='read them', all='>them all', so='So a', which='which of', machine='a machine', checked='>machine checked', a='A proof checker', program='program', accepts='accepts', only='only if', every='every', step='step follows', follows='>step follows', cannot='cannot', talked='talked', into='into', anything='anything'),
 's2': dict(kind='i9mark', puts='puts', mark='a mark', result='a result', when='when a', file='proof file', checker='checker', exists='exists', by='By the', own='own figure', about='about', n42='42', percent='>42 percent', headline='headline', results='>headline results', which='Which ones', guess='guess', easy='easy to state', counter='A counterexample', one='is one', object='object', show='show it', done='>are done', proof='A proof of', famous='famous', conj='conjecture', another='another', matter='>another matter'),
 's3': dict(kind='i9count', sorts='sorts', into='into', n386='386', families='>386 families', counted='counted', marks='the marks', once='once', six='six guesses', guesses='guesses', written='written', first='>written first', two='Two families', three='three', carry='carry', themark='>carry the mark', had='I had guessed', third='a third', half='>and a half', of='Of those that build', build='build', disprove='disprove', seventy='seventy-eight', hund='>in a hundred', of2='Of those that prove', prove='prove', statement='statement', sixty='sixty-two'),
 's4': dict(kind='i9wrong', gapc='That gap', guessed='guessed', then='Then the', part='the part', wrong='wrong', expected='expected', newest='newest', biggest='biggest', least='least', marked='>least marked', they='They are', most='the most', eleven='Eleven', twelve='twelve', december='December', carry='carry', themark='>carry the mark', allfive='All five', five='five from', from_='from the', eve='Eve', do='>update do', among='Among', claims='are claims', riemann='Riemann', hyp='hypothesis', andab='and about', navier='Navier-Stokes', eq='equations'),
 's5': dict(kind='i9catch', read='read the', mark='mark', what='what it', says='says a', file='proof file', exists='exists', it='It does', passes='passes', ran='I ran', none='none', them='>of them', and_='And it', that='say that', statement='statement in the file', file2='the file is', paper='the statement in the paper', paper2='>in the paper', gap='That gap', where='where', wrong='wrong', hide='hide'),
 's6': dict(kind='i9next', number='number', ask='ask for', not_='not how', many='many', marked='marked', whether='It is whether', claims='the claims', matter='matter', checked='checked statement', says='says what', headline='headline', says2='>headline says', next='Next', thirty='thirty', results='marked results', machine="machine's", read='read beside', paper="paper's", three='Three of', mysix='my six', guesses='six guesses', held='held'),
}
DIG = {'six': '6', 'fifteen': '15', 'three': '3', 'five': '5', 'two': '2', 'four': '4', 'one': '1', 'eleven': '11', 'twelve': '12', 'thirty': '30', 'seventyeight': '78', 'sixtytwo': '62'}
same = lambda a, b: a == b or DIG.get(b) == a or DIG.get(a) == b
def find(sid, phrase):
    end = '>' in phrase[:2]; nth = 1 if '*' in phrase[:2] else 0; ws = [w for p in T[sid]['words'] for w in p]; flat = []                # a word with a hyphen may be heard as two
    for w in ws: flat.append((nz(w[0]), w[1], w[2]))
    a = [w[0] for w in flat]; b = [nz(x) for x in phrase.lstrip('>*').split()]
    if b[-3:] == ['easy', 'to', 'state']: b = ['easytostate'] if 'easytostate' in a else b
    hits = [i for i in range(len(a) - len(b) + 1) if all(same(p, q) for p, q in zip(a[i:i + len(b)], b))]
    if len(hits) <= nth and '-' in phrase: b = [nz(x) for x in re.split(r'[\s-]+', phrase.lstrip('>*'))]; hits = [i for i in range(len(a) - len(b) + 1) if all(same(p, q) for p, q in zip(a[i:i + len(b)], b))]
    if len(hits) <= nth: raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
    i = hits[nth]; return round(0.40 + (flat[i + len(b) - 1][2] if end else flat[i][1]), 2)
KN = open('/tmp/recap/src/viz3.py').read()
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); th = c.pop('thumb', None); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if th: sc['viz']['thumb'] = round(sc['viz']['T'][th[0]] + th[1], 2)
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz'].get('T'))
