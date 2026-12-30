# times82.py <episode id>: sets each picture's timing keys from the take's word times (free; run again after every new take).
import json, re, sys
E_ = '/tmp/recap/eps/'; ep = sys.argv[1]; S = json.load(open(E_ + ep + '.json')); W = json.load(open(E_ + ep + '.words.json'))['words']
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); tok = [norm(w['text']) for w in W]; T0 = [w['start_ms'] / 1000 for w in W]; T1 = [w['end_ms'] / 1000 for w in W]
def find(phrase, after=0, end=False):
    q = [norm(x) for x in phrase.split() if norm(x)]
    for i in range(after, len(tok) - len(q) + 1):
        if tok[i:i + len(q)] == q: return (T1[i + len(q) - 1] if end else T0[i]), i
    for i in range(after, len(tok) - 1):                     # the transcriber may hear a word differently: fall back to the first two words
        if tok[i:i + 2] == q[:2]: return (T1[min(i + len(q) - 1, len(tok) - 1)] if end else T0[i]), i
    raise SystemExit('phrase not found: ' + phrase)
starts = []; pos = 0
for sc in S:
    ws = sc['parts'][0][0].split()
    try: tt, pos = find(' '.join(ws[:3]), pos)
    except SystemExit:
        tt, pos = find(' '.join(ws[1:4]), pos); pos -= 1; tt = T0[pos]
    starts.append((tt, pos))
starts.append((T1[-1] + 0.6, len(tok)))
SPEC = {'s1': {'veil_at': ('Under a hazy', 'so the count'), 'fix_at': ('so the count is scaled', 'For meteors that')},
        's2': {'rise_at': ('It brightens', 'So here is the test'), 'ask_at': ('by what factor', 'does that same')},
        's3': {'bars_at': ('First a sanity check', '!Moon model says'), 'curve_at': ('Then the answer', 'the count falls')},
        's4': {'noise_at': ('Read the same factor', 'A written limit')},
        's5': {'pl_at': ('A placebo first', 'Nothing should happen'), 'grow_at': ('separate slices', 'Every slice lands'), 'dose_at': ('And small losses', '!as large ones')},
        's6': {'grow_at': ('It turns out', 'and the paper I read'), 'roll_at': ('The Moon lands', '!low end'), 'chk_at': ('could have contradicted', '!did not')},
        's7': {'fix2_at': ('comes out about', '!too high')}}
for k, sc in enumerate(S):
    t0, i0 = starts[k]; t1, i1 = starts[k + 1]; D = t1 - t0
    for key, (a, b) in SPEC.get(sc['id'], {}).items():
        ta, ia = find(a, i0); tb, _ = find(b.lstrip('!'), ia, end=b.startswith('!')); u0 = (ta - t0) / D; u1 = max((tb - t0) / D, u0 + 0.02)
        sc['viz'][key] = [round(min(u0, 0.97), 3), round(min(u1, 0.99), 3)]
    print(sc['id'], round(t0, 1), round(D, 1), {k_: v for k_, v in sc['viz'].items() if k_.endswith('_at')})
json.dump(S, open(E_ + ep + '.json', 'w'), ensure_ascii=False, indent=1)
