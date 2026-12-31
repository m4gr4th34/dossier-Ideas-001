# Idea 77, second look (30 Dec 2026): do quantum physics papers say inside what their abstracts do not?
# WRITTEN BEFORE ANY PAPER'S TEXT WAS FETCHED (30 Dec 2026, about 20:24 PT). One run, one reading, by the AI drafter.
# The first look counted abstracts: 23 of 2,276 quant-ph abstracts in December 2026 (1.01 percent) mention a language model or
# an AI agent. The idea's conjecture is that the abstract is the wrong place to look. This look tests it on the papers' own text.
#
# Step 1 (mode "fetch"): list the quant-ph papers first submitted 1 to 27 December 2026 and 1 to 31 December 2025 (the first
#   look's two Decembers), draw 120 from each list with a fixed seed (77), and fetch each paper's source from arXiv's export
#   site (TeX where there is TeX, the PDF's text otherwise), one request every 3.2 seconds (6.5 after the interruption below). TeX comments and the reference list
#   written inside the TeX are removed. Passages around a tool word (ChatGPT, GPT-4, Claude, Gemini, Copilot, language model,
#   LLM, generative AI, AI tool, AI assistant, AI agent, artificial intelligence and the like) go to a scratch file OUTSIDE the
#   repository (acknowledgements name people; they are not published).
# Step 2: the drafter reads the passages of each paper once and gives the paper one label:
#     D  the authors say an AI tool helped make THIS paper (wording, code, derivation, search, figures, checks, or the research itself)
#     M  a language model or AI agent is the paper's method or subject, with no statement that one helped make the paper
#     N  the authors state that no AI tool was used
#     O  anything else: related work, outlook, a person or a machine with the same name, a different meaning of the letters
#   and, for each D, the purposes named: W wording or language only; C code; R research content (ideas, derivations, analysis,
#   literature, checks). A paper that is both D and M counts as D.
# Step 3 (mode "score"): count.
#   Seen before writing these marks, in search results: a tracker's report that 25 percent of mathematics preprints acknowledged
#   AI use in August 2026, 17 percent of biology preprints, and a press report of 19 percent in a sample of arXiv papers from
#   September 2026. Not seen: any figure for quantum physics.
#   H1 (probability 60%): at least 12 of the 120 December 2026 papers are D (10 percent: ten times the abstract share).
#   H2 (probability 85%): more D papers among the 120 of December 2026 than among the 120 of December 2025.
#   H3 (probability 50%): of the December 2026 D papers, more than half name wording or language as the only purpose.
#   H4 (probability 85%): at most 1 in 5 of all D papers has one of the first look's phrases in its abstract.
#                         Not judged if there are fewer than 3 D papers.
#   SINK: fewer than 3 D papers among the 120 of December 2026 (under 2.5 percent). Then the papers say little more inside
#         than up front, and the "silent abstract" has nothing to stand on.
# Papers whose source cannot be read count as "not D" and are reported.
# Known limits: 120 papers a month; one reader, the AI that proposed the idea, and it sees which year a paper is from; a
#   statement can be missed if it uses none of the tool words; what authors declare is not what they did.
# The tool-word and cue patterns were tried on made-up sentences before any paper was fetched.
import re, sys, os, json, time, random, gzip, io, tarfile, subprocess, tempfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SAMPLE = os.path.join(HERE, 'idea-077-full-text-sample.json'); LAB = os.path.join(HERE, 'idea-077-full-text-labels.txt')
SCRATCH = '/tmp/idea077-fulltext-snippets.txt'; N = 120
ABS = re.compile(r'language models?|\bllms?\b|\bai[- ]agents?\b|\bai[- ]assisted\b|\bai[- ]scientists?\b', re.I)
TOOL = re.compile(r'chat\s?gpt|\bgpt[- ]?\d|\bopenai\b|\bclaude\b|\bgemini\b|\bcopilot\b|\bdeepseek\b|\bgrammarly\b|\bllama\b|\bgrok\b|\banthropic\b|'
                  r'language models?|\bllms?\b|generative (ai|artificial intelligence)|\bgen\s?ai\b|chatbots?|artificial intelligence|'
                  r'\bai[- ](tools?|assist\w*|agents?|models?|systems?|scientists?|generated|based|powered|driven|writing|coding)\b', re.I)
CUE = re.compile(r'acknowledg|declar|disclos|statement|assist|help|polish|proofread|edit|draft|we used|was used|were used|authors? used|use of|usage|\baid\b', re.I)
def text_of(data):
    if data[:4] == b'%PDF': return 'pdf', pdf_text(data)
    if data[:2] != b'\x1f\x8b': return 'other', ''
    raw = gzip.decompress(data)
    try:
        tf = tarfile.open(fileobj=io.BytesIO(raw)); parts = []; pdfs = []
        for m in tf.getmembers():
            if not m.isfile(): continue
            low = m.name.lower()
            if low.endswith(('.tex', '.ltx')): parts.append(tf.extractfile(m).read().decode('latin-1'))
            elif low.endswith('.pdf'): pdfs.append(m)
        if parts: return 'tex', clean('\n'.join(parts))
        return 'tar, no tex', ''
    except tarfile.ReadError:
        if raw[:4] == b'%PDF': return 'pdf', pdf_text(raw)
        return 'tex', clean(raw.decode('latin-1'))
def pdf_text(b):
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(b); f.flush()
        try: return re.sub(r'\s+', ' ', subprocess.run(['pdftotext', f.name, '-'], capture_output=True, timeout=120).stdout.decode('utf-8', 'replace'))
        except Exception: return ''
def clean(t):
    t = re.sub(r'(?<!\\)%.*', '', t); t = re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}', ' ', t, flags=re.S)
    return re.sub(r'\s+', ' ', t)
def snippets(t):
    out = []; last = -10 ** 9
    for m in TOOL.finditer(t):
        if m.start() - last < 300: continue
        last = m.start(); s = t[max(0, m.start() - 230): m.end() + 230]; out.append((0 if CUE.search(s) else 1, s))
    out.sort(key=lambda x: x[0]); return len(out), [s for c, s in out[:5]]
PACE = 6.5
def listing(year):
    from _arxiv_common import month
    def pick(e):
        i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v\d+</id>', e).group(1); s = re.search(r'<summary>(.*?)</summary>', e, re.S)
        return i, bool(ABS.search(s.group(1) if s else ''))
    rng = {'2026': '[202612010000 TO 202612272359]', '2025': '[202512010000 TO 202512312359]'}[year]
    tot, got = month('cat:quant-ph AND submittedDate:' + rng, pick); got = sorted(set(got))
    print('December %s: the interface reports %d papers; listed %d; with a first-look phrase in the abstract (by this script\'s pattern): %d' % (year, tot, len(got), sum(1 for i, a in got if a)), flush=True)
    return random.Random(77).sample(got, N)
def save(year, rows, totals=None):
    res = json.load(open(SAMPLE)) if os.path.exists(SAMPLE) else {}
    res[year] = rows
    if totals: res.setdefault('notes', {})[year] = totals
    json.dump(res, open(SAMPLE, 'w'), indent=0)
if sys.argv[1:2] == ['fetch']:
    year = sys.argv[2]; scratch = open(SCRATCH, 'a'); rows = []
    for k, (i, a) in enumerate(listing(year), 1):
        data = b''
        for attempt in range(3):
            try: data = urllib.request.urlopen('https://export.arxiv.org/src/' + i, timeout=180).read(80 * 1024 * 1024); break
            except Exception as e: time.sleep(20)
        try: kind, t = text_of(data) if data else ('no answer', '')
        except Exception as e: kind, t = 'unreadable', ''
        n, sn = snippets(t) if t else (0, [])
        rows.append([i, a, kind, len(t), n])
        if sn:
            scratch.write('\n=== %s #%d %s abstract-phrase=%s tool-passages=%d\n' % (year, k, i, a, n))
            for s_ in sn: scratch.write('  ~ ' + s_ + '\n')
            scratch.flush()
        time.sleep(PACE)
    kinds = {}
    for r in rows: kinds[r[2]] = kinds.get(r[2], 0) + 1
    print('  drawn %d; source kinds %s; text read for %d; papers with at least one tool word in the text: %d; of the drawn, with a phrase in the abstract: %d' % (
        len(rows), json.dumps(kinds, sort_keys=True), sum(1 for r in rows if r[3] > 2000), sum(1 for r in rows if r[4]), sum(1 for r in rows if r[1])), flush=True)
    save(year, rows); print('wrote the December %s half of the sample list; its passages are in the scratch file, to be read once' % year)
elif sys.argv[1:] == ['relist', '2026']:
    # The first run (30 Dec, 20:24 PT) fetched all 120 December 2026 papers and kept their passages, then stopped before saving
    # the list: see the note at the foot of this file. This mode draws the same 120 again (same list, same seed), checks them
    # against the passages kept, and saves the list. No paper is fetched.
    drawn = listing('2026'); kept = {}
    for l in open(SCRATCH):
        m = re.match(r'=== 2026 #(\d+) (\S+) abstract-phrase=(\w+) tool-passages=(\d+)', l)
        if m: kept[int(m.group(1))] = (m.group(2), m.group(3) == 'True', int(m.group(4)))
    bad = [k for k, v in kept.items() if drawn[k - 1][0] != v[0] or drawn[k - 1][1] != v[1]]
    print('  drawn again %d; %d papers have passages kept from the first run; places that do not match the first draw: %d' % (len(drawn), len(kept), len(bad)))
    assert not bad, bad
    rows = [[i, a, None, None, kept.get(k, (0, 0, 0))[2]] for k, (i, a) in enumerate(drawn, 1)]
    save('2026', rows, {'source kinds': {'pdf': 6, 'tex': 113, 'unreadable': 1}, 'text read for': 119}); print('wrote the December 2026 half of the sample list (source kind per paper not kept; totals as the first run printed them)')
else:
    res = json.load(open(SAMPLE)); lab = {}
    for l in open(LAB):
        if l.strip() and not l.startswith('#'): p = l.split(); lab[p[0]] = p[1:]
    out = {}
    for year in ('2026', '2025'):
        rows = res[year]; need = [r[0] for r in rows if r[4]]; miss = [i for i in need if i not in lab]; assert not miss, miss
        D = [r for r in rows if lab.get(r[0], ['-'])[0] == 'D']; M = [r for r in rows if lab.get(r[0], ['-'])[0] == 'M']
        Nn = [r for r in rows if lab.get(r[0], ['-'])[0] == 'N']; O = [r for r in rows if lab.get(r[0], ['-'])[0] == 'O']
        Wonly = [r for r in D if lab[r[0]][1:] == ['W']]; res_ = [r for r in D if 'R' in lab[r[0]][1:]]; code = [r for r in D if 'C' in lab[r[0]][1:]]
        out[year] = (D, Wonly)
        nread = res.get('notes', {}).get(year, {}).get('text read for') or sum(1 for r in rows if (r[3] or 0) > 2000)
        print('December %s, %d papers drawn, text read for %d: D declares help from an AI tool %d (%.1f percent) | M method or subject %d | N says none was used %d | O other mention %d | no tool word %d' % (
            year, len(rows), nread, len(D), 100.0 * len(D) / len(rows), len(M), len(Nn), len(O), len(rows) - len(D) - len(M) - len(Nn) - len(O)))
        print('   of the %d D papers: wording or language only %d; research content named %d; code named %d; with a first-look phrase in the abstract %d' % (len(D), len(Wonly), len(res_), len(code), sum(1 for r in D if r[1])))
        print('   of the %d drawn, with a first-look phrase in the abstract: %d' % (len(rows), sum(1 for r in rows if r[1])))
    D26, W26 = out['2026']; D25, W25 = out['2025']; allD = D26 + D25; withabs = sum(1 for r in allD if r[1])
    print('H1 at least 12 of 120 in December 2026 are D: %s (%d)' % ('MET' if len(D26) >= 12 else 'NOT MET', len(D26)))
    print('H2 more D in December 2026 than in December 2025: %s (%d against %d)' % ('MET' if len(D26) > len(D25) else 'NOT MET', len(D26), len(D25)))
    print('H3 more than half of the December 2026 D papers name wording only: %s (%d of %d)' % (('MET' if 2 * len(W26) > len(D26) else 'NOT MET') if D26 else 'NOT JUDGED', len(W26), len(D26)))
    print('H4 at most 1 in 5 of all D papers has a phrase in its abstract: %s (%d of %d)' % (('MET' if 5 * withabs <= len(allD) else 'NOT MET') if len(allD) >= 3 else 'NOT JUDGED', withabs, len(allD)))
    print('SINK (fewer than 3 D among the 120 of December 2026): %s' % ('SINKS' if len(D26) < 3 else 'does not sink'))
# NOTE ADDED 30 Dec 2026, 20:40 PT, before any passage was read. The first run fetched the 120 papers of December 2026 and
# kept their passages; then arXiv's interface answered "Rate exceeded" to the request for the December 2025 list and the
# run stopped before the sample list was saved. Nothing was worked around: the script waited, then ran the December 2025 half
# alone at half the pace ("fetch 2025"), and "relist 2026" drew the same December 2026 sample again without fetching a paper.
# The pass marks above were not changed. The first run's printed lines are kept at the top of the output file.
