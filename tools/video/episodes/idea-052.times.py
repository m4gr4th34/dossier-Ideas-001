# times52.py <episode id>: sets each picture's timing keys from the take's word times (free; run again after every new take).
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
SPEC = {'s1': {'glow_at': ('One study', '!a year'), 'unglow_at': ('But how dark', 'At most places'), 'tri_at': ('they counted', 'inside a triangle'), 'count_at': ('inside a triangle', 'and wrote down'), 'note_at': ('wrote down', 'they could see'), 'log_at': ('of those notes', '!to 2011')},
        's2': {'cut_at': ('One', 'and nobody ever')},
        's3': {'peek_at': ('The Moon is a lamp', 'Its light'), 'moon_at': ('wipes out a lot', 'So the size'), 'verdict_at': ('So the size', 'tells you')},
        's4': {'grow_at': ('watchers lost', '!near full'), 'n1_at': ('And dark sites', 'magnitudes darker'), 'n2_at': ('guesses written', 'held')},
        's5': {'deal_at': ('So every other note', 'and then thrown'), 'drop_at': ('and then thrown', 'The gap held'), 'res_at': ('The gap held', '!had been 125')},
        's6': {'link_at': ('So take one person', '!sites'), 'res_at': ('Same eyes', 'And their darker')},
        's7': {'line_at': ('It borrowed a straight', '!gets darker'), 'curve_at': ('Under moonlight', '!it flattens'), 'nshow_at': ('So the straight line', 'overstates')},
        's8': {'law_at': ('With the curve', 'of a magnitude')},
        's9': {'law_at': ('the curve halves', 'But where'), 'hl_at': ('But where the map', 'the watchers')},
        's10': {'s1_at': ('Haze does not', 'explain it'), 's2_at': ('Neither do the years', 'those skies'), 'walk_at': ('So I asked', 'A meteor watcher'), 'walk2_at': ('A meteor watcher', '!they did')},
        's11': {'show_at': ('a sky meter', 'next to a watcher')}}
for k, sc in enumerate(S):
    t0, i0 = starts[k]; t1, i1 = starts[k + 1]; D = t1 - t0
    for key, (a, b) in SPEC.get(sc['id'], {}).items():
        ta, ia = find(a, i0); tb, _ = find(b.lstrip('!'), ia, end=b.startswith('!')); u0 = (ta - t0) / D; u1 = max((tb - t0) / D, u0 + 0.02)
        sc['viz'][key] = [round(min(u0, 0.97), 3), round(min(u1, 0.99), 3)]
    print(sc['id'], round(t0, 1), round(D, 1), {k_: v for k_, v in sc['viz'].items() if k_.endswith('_at')})
json.dump(S, open(E_ + ep + '.json', 'w'), ensure_ascii=False, indent=1)
