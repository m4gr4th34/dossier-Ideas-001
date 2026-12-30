# times1228.py: sets each picture's cue times (seconds into the scene) from the take's word times. Run after split_words.py; run again after any change.
import json, re
E_ = '/tmp/recap/eps/epic1228h.json'; S = json.load(open(E_)); T = json.load(open('/tmp/recap/out/timings.json')); LEAD = 0.40
V = {'s1': dict(kind='tinflaws', c=[960, 610], R=400), 's2': dict(kind='tunedbox', c=[1420, 505], R=335), 's3': dict(kind='twobars', c=[500, 520], R=335), 's4': dict(kind='elevensteps', c=[960, 606], R=400),
     's5': dict(kind='wafer', c=[960, 600], R=400), 's6': dict(kind='patience', c=[1370, 585], R=430), 's7': dict(kind='tworoads', c=[960, 640], R=400)}
LAY = {'s1': 'hero', 's3': 'right', 's4': 'hero', 's5': 'hero', 's6': 'hero', 's7': 'hero'}
Q = {'s1': dict(zero=0.0, two='Two flaws', single='tin atom', link='linked by', best='At best', five='five minutes', rival='A rival', once='once a second', second='second', ask='So why'),
     's2': dict(light='particles of light', until='Until now', box='box of mirrors', tuned='tuned to', strong='makes the light', every='But every', few='few come'),
     's3': dict(drop='dropped the', sits='Each tin', bar='plain bar', guide='guides light', two='Two bars', chip='one chip', fridge='one fridge', under='just under', zero='absolute zero', each='Each atom sends', send='sends out', meet='meet at', mirror='half-silvered', when='When the', early='early', late='late', ent='entangled', never='They never', fid='The authors', pct='seventy-three', fifty='Fifty is'),
     's4': dict(zero=0.0, rests='It rests', work='Working from', error='error bar', nearly='nearly twice', matter='does not matter', sits='still sits', eleven='eleven of', above='above the', line='line. On', holds='link holds'),
     's5': dict(carries='It carries', nine='ninety-nine', intact='intact', plain='A plain', colours='many colours', match='have to match', copy='That is'),
     's6': dict(three='three attempts', thousand='a thousand', every5='every five', box='The mirror-box', two='two laboratories', three100='three hundred', bars='And the bars', ninety='Of ninety', four='found four', usable='usable pairs', fix='The authors', one='one success', none='None of'),
     's7': dict(three='three out', four='four', reach2='two', road='One road', other='The other', patience='patience', which='Which reaches', qub='a thousand qubits')}
norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
for sc in S:
    ws = [w for p in T[sc['id']]['words'] for w in p]; tk = [norm(w[0]) for w in ws]; out = {}
    for k, ph in Q[sc['id']].items():
        if not isinstance(ph, str): out[k] = ph; continue
        q = [norm(x) for x in ph.split()]; hit = [i for i in range(len(tk)) if tk[i:i + len(q)] == q]
        if not hit: raise SystemExit('not found in %s: %s\n%s' % (sc['id'], ph, tk))
        out[k] = round(LEAD + ws[hit[0]][1], 2)
    sc['viz'] = dict(V[sc['id']], T=out)
    if sc['id'] in LAY: sc['layout'] = LAY[sc['id']]
    print(sc['id'], out)
json.dump(S, open(E_, 'w'), ensure_ascii=False, indent=1)
