# Idea 84, second look (30 Dec 2026): a blind sort of the changed titles, because the word lists could not read 117 of 133.
# WRITTEN BEFORE ANY PAIR WAS READ (30 Dec 2026, about 10:30 PT). Data: the same sample as the first look (first 1,000 quant-ph
# papers from 1 October 2024; arXiv's public query interface), fetched again.
# Step 1 (this script, mode "pairs"): write every changed pair to a file as title A and title B, with the side that holds
#   version 1 chosen by a seeded coin, and write the key to a second file. The reader does not open the key.
# Step 2: the AI drafter reads each pair once, without the key, and gives one label:
#   A  = title A claims more, or is broader in scope, than title B (B is narrower, more hedged or more specific)
#   B  = title B claims more, or is broader, than title A
#   D  = different framing or subject: neither is clearly the broader claim
#   S  = the same claim in other words (spelling, order, a synonym, a restated subtitle)
#   Labels go in idea-084-blind-labels.txt, one per line, in the order of the pairs file.
# Step 3 (this script, mode "score"): join labels and key. NARROWER = the latest version is the narrower one. BROADER = the
#   latest is the broader one.
#   S1 (probability 55%): NARROWER outnumbers BROADER.
#   S2 (probability 60%): "same claim in other words" is the largest of the four classes.
#   S3 (probability 50%): NARROWER is at least 25 in 100 changed titles.
# Known limits, stated first: one reader, and it is the AI that drafted the idea; labels are judgments on titles alone, with no
# abstract read; the reader can sometimes guess which title is the later one from its style, so the blinding is partial.
import re, sys, time, random, json, urllib.request, urllib.parse, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from _arxiv_common import fetch
PAIRS, KEY, LABELS = [os.path.join(HERE, f) for f in ('idea-084-blind-pairs.txt', 'idea-084-blind-key.json', 'idea-084-blind-labels.txt')]
def clean(t): return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', re.sub(r'\\[a-zA-Z]+|[${}]', ' ', t.lower()))).strip()
if sys.argv[1:] == ['pairs']:
    def pick(e):
        i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v(\d+)</id>', e); t = re.sub(r'\s+', ' ', re.search(r'<title>(.*?)</title>', e, re.S).group(1)).strip()
        return i.group(1), int(i.group(2)), t
    tot, rows = fetch('cat:quant-ph AND submittedDate:[202410010000 TO 202412312359]', 0, 1000, pick); rev = [r for r in rows if r[1] >= 2]; v1 = {}
    for k in range(0, len(rev), 100):
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'id_list': ','.join(r[0] + 'v1' for r in rev[k:k + 100]), 'max_results': 100})
        for attempt in range(6):
            try:
                x = urllib.request.urlopen(url, timeout=120).read().decode(); ents = x.split('<entry>')[1:]
                if ents: break
            except Exception: pass
            time.sleep(10)
        else: raise SystemExit('no answer')
        for e in ents:
            i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v1</id>', e)
            if i: v1[i.group(1)] = re.sub(r'\s+', ' ', re.search(r'<title>(.*?)</title>', e, re.S).group(1)).strip()
        time.sleep(3.2)
    ch = [(r[0], v1[r[0]], r[2]) for r in rev if r[0] in v1 and clean(v1[r[0]]) != clean(r[2])]
    rng = random.Random(84); rng.shuffle(ch); key = []
    with open(PAIRS, 'w') as f:
        for n, (i, first, last) in enumerate(ch, 1):
            side = rng.choice('AB'); a, b = (first, last) if side == 'A' else (last, first); key.append([n, i, side])
            f.write('%d\n  A: %s\n  B: %s\n' % (n, a.replace('&amp;', '&'), b.replace('&amp;', '&')))
    json.dump(key, open(KEY, 'w')); print('revised %d, changed pairs written: %d' % (len(rev), len(ch)))
elif sys.argv[1:] == ['score']:
    key = json.load(open(KEY)); lab = [l.strip().upper() for l in open(LABELS) if l.strip()]
    assert len(lab) == len(key), (len(lab), len(key)); assert set(lab) <= set('ABDS')
    nar = sum(1 for (n, i, side), l in zip(key, lab) if l in 'AB' and l == side)        # the broader title is version 1, so the latest is narrower
    bro = sum(1 for (n, i, side), l in zip(key, lab) if l in 'AB' and l != side); dif = lab.count('D'); same = lab.count('S'); N = len(lab)
    print('changed pairs read blind: %d' % N)
    print('NARROWER (latest claims less) %d (%.0f%%) | BROADER (latest claims more) %d (%.0f%%) | different framing %d (%.0f%%) | same claim in other words %d (%.0f%%)' % (nar, 100 * nar / N, bro, 100 * bro / N, dif, 100 * dif / N, same, 100 * same / N))
    print('S1 NARROWER outnumbers BROADER:', 'MET' if nar > bro else 'NOT MET')
    print('S2 same-claim is the largest class:', 'MET' if same > max(nar, bro, dif) else 'NOT MET')
    print('S3 NARROWER at least 25 in 100:', 'MET' if nar / N >= 0.25 else 'NOT MET')
    print('of every 100 revised papers (133 changed of 565): about %.1f end with a narrower title and %.1f with a broader one' % (100 * nar / 565, 100 * bro / 565))
