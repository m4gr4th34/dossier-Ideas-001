#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END. Nothing is typed in as seconds: re-run on any take of the same words. Number words also match as digits."""
import json, re
E = '/tmp/recap/eps/sq8nm.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
CUES = {
 's1': dict(kind='s8open', thumb=('six', 1.9), machine='kind of machine', lines='lines eight', eight='eight nanometres', dozen='few dozen', atoms='>dozen atoms', so='So here', question='a question', public='is public', could='could you', write='write down', be='>to be', an='An open', dossier='research dossier', tried='tried', got='It got', six='six places', each='Each one', print='>in print'),
 's2': dict(kind='s8list', attempt='attempt is', fifteen='Fifteen jobs', must='must do', publicly='publicly in', beside='beside each', inhand='>in hand', line='Print the line', focus='Hold focus', lay='Lay one', within='within about', cool='mirrors cool', ai='An AI', reviewers='Three reviewers', says='says of', hostile='be hostile', failed='failed three', fthree='three versions', versions='versions', fourth='the fourth', none='No reviewer'),
 's3': dict(kind='s8wall', best='the best', sharp='how sharp', coatingis='coating is', figure='published figure', put='put it', noroom='no room', all='>at all', but='But they', printed='>been printed', imec='called imec', y2024='2024', so='So either', either='either the', sharper='is sharper', ormodel='or the model', toohars='too harsh', nothing='Nothing public', which='>decides which', how='How sharp is', wallone='>wall one'),
 's4': dict(kind='s8five', five='other five', design='design of', miss='miss it', steadily='How steadily', holds='holds its', thou='few thousandths', how3='How the mirrors', bend='mirrors bend', heat='>they heat', good='How good', long='how long', takes='>it takes', own="the maker's own", list='own list', what='what pushes', push='pushes one', cause='>by cause'),
 's5': dict(kind='s8watts', take='Take the', depends='depends on', share='the share', survives='survives the', mirrors='>the mirrors', onone='On one reading', give1='must give', n630='six hundred', watts='>thirty watts', onother='On another', n1300='about thirteen', hundred='>thirteen hundred', same='Same machine'),
 's6': dict(kind='s8nine', nine='Nine of', simply='simply not', done='>been done', public='Public papers', every='every one'),
 's7': dict(kind='s8moves', wires='wires at', pass_='pass an', one='one exposure', samsung='Samsung and', thatis='That is', nine2='nine nanometre', step='One step', maker2='And the trade', speeds='two speeds', modes='two modes', notsay='do not'),
 's8': dict(kind='s8map', map='a map', stops='>knowledge stops', six='Six numbers', coat='coating makers', mirror='mirror maker', machine='machine maker', chip='chip makers', nobody='Nobody has', thisis='This is', tells='tells you', which='which claims', check='can check', outside='>from outside', which2='which you', take='take on', trust='on trust'),
}
LAY = dict(s1='hero', s8='hero')
DIG = {'eight': '8', 'six': '6', 'fifteen': '15', 'nine': '9', 'three': '3', 'five': '5', 'two': '2', 'eighteen': '18', 'four': '4', 'one': '1', 'thirteen': '13'}
same = lambda a, b: a == b or DIG.get(b) == a or DIG.get(a) == b
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if all(same(p, q) for p, q in zip(a[i:i + len(b)], b)): return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    if sc['id'] not in CUES: continue
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); th = c.pop('thumb', None); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k.rstrip('_'): find(sc['id'], v) for k, v in c.items()})
    if th: sc['viz']['thumb'] = sc['viz']['T'][th[0]] + th[1]
    if LAY.get(sc['id']): sc['layout'] = LAY[sc['id']]
    else: sc.pop('layout', None)
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc.get('viz', {}).get('T'))
