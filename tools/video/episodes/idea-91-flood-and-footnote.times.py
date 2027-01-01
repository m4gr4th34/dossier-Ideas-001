#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END. Nothing here is typed in as seconds: re-run on any take of the same words."""
import json, re
E = '/tmp/recap/eps/idea91.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='p91fall', thumb=('most', 2.2, [960, 600, 1.0]), posted='mathematicians posted', papers='>new papers', thousand='half thousand', autumn='of autumn', twenty='twenty-five', in3='In three', thou2='>twenty-five thousand', hard='It is hard', so='So where', clue='one clue', footnote='a footnote', most='most of'),
 's2': dict(kind='p91foot', line='a line', helped='tool helped', writing='the writing', code='the code', research='the research itself', group='A research group', searches='searches', field='Field by', month='month by', question='So I can', ask='Did the fields', most='most footnotes', grow='grow the'),
 's3': dict(kind='p91drawers', fields='Forty-eight', each='For each', num='two numbers', two='>two numbers', winter='winter', autumn='autumn', share='what share', foot='>footnote', before='Before looking', five='five guesses', main='The main', link='some link'),
 's4': dict(kind='p91threads', rank1='Rank the', rank2='rank them', orders='two orders', match='nearly match', zero='zero point', where='where one', perfect='>perfect match', top='The third of', bot='The third with'),
 's5': dict(kind='p91block', take='Take mathematics', fourteen='fourteen thousand', winter='>than winter', extra='Of those', eighty='eighty-three', carry='carry'),
 's6': dict(kind='p91string', two='Two of', wrong='wrong', expected='I expected', flat='>stay flat', didnot='They did not', rose='they rose', fifth='>a fifth', more='Maybe more', autumn='Maybe autumn', or_='Or some', say='>say so'),
 's7': dict(kind='p91uses', one='One more', what='What do', theory='In theory', t23='twenty-three', inst='In fields that', five='>five', writing='Writing help', both='>both groups', did='say the', reason='reasoning on', but='research can'),
 's8': dict(kind='p91evening', what='What this', worth='worth reading', whether='whether', field='A field', double='double its', knows='>it knows', link='And a link', cause='>a cause', rule='A rule', declare='declare', raise_='raise the', anything='>anything else', next='Next', forty='forty papers', season='each season', read='read for', claim='>claim'),
}
LAY = dict(s1='hero', s8='hero')
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    if sc['id'] not in CUES: continue
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); th = c.pop('thumb', None); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k.rstrip('_'): find(sc['id'], v) for k, v in c.items()})
    if th: sc['viz'].update(thumb=sc['viz']['T'][th[0]] + th[1], fit=th[2])
    if LAY.get(sc['id']): sc['layout'] = LAY[sc['id']]
    else: sc.pop('layout', None)
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc.get('viz', {}).get('T'))
