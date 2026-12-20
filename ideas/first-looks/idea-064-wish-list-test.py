#!/usr/bin/env python3
"""Idea 64 first look: how often do authors decline what referees asked for, and is what
they decline a concrete, cheap piece of work?

Data: github.com/elifesciences/elife-article-xml, commit bd45458 (18 Dec 2026). The latest
version of 1,500 articles drawn at random (seed 64) from 19,795. The first 100 of the
sample, in file-name order, are the development set (used to get the parsing to run and
to look at marker sentences); the other 1,400 are the test set, read once.

Unit. An article with a published author response (a sub-article of type 'reply' or
'author-comment'). A DECLINE MARKER is a sentence in that response matching the fixed
pattern below ('beyond the scope', 'future work/studies/experiments', 'not feasible',
'unable to perform', and close variants).

PREDICTIONS, written before the test set was read:
 P1. At least 25% of test articles with an author response contain a decline marker.
 P2. Of 30 marker passages drawn at random and read by the AI drafter, at least 15 state a
     concrete experiment or analysis that reviewers asked for and the authors did not do.
 P3. Of the same 30, at least 5 are work that needs no new laboratory, animal or human
     work: an analysis of data the paper already had, or of public data.
P2 and P3 rest on one reader's judgment and are reported as such.
"""
import sys, os, re, random, html, collections
root, mode = sys.argv[1], sys.argv[2]
files=sorted(os.listdir(root))
files = files[:100] if mode=='dev' else files[100:]
SUB=re.compile(r'<sub-article[^>]*article-type="(reply|author-comment)"[^>]*>(.*?)</sub-article>', re.S)
TAG=re.compile(r'<[^>]+>')
MARK=re.compile(r"beyond the scope|outside (of )?the scope|(left|leave|leaving|remains?|reserved?) (this |it |that |these |those )?(for|to) (a |our )?future|future (work|stud(y|ies)|investigations?|experiments?|research)|not (currently )?feasible|we (are|were) (unable|not able) to (perform|carry out|do|conduct|test|address|obtain)|we (do|did) not have the (resources|means|data|samples)", re.I)
YEAR=re.compile(r'<pub-date[^>]*>.*?<year>(\d{4})</year>', re.S)
n_art=n_resp=n_mark=0; passages=[]; by_year=collections.defaultdict(lambda:[0,0]); marks_per=[]
for f in files:
    x=open(os.path.join(root,f),encoding='utf-8',errors='replace').read()
    n_art+=1
    subs=SUB.findall(x)
    if not subs: continue
    n_resp+=1
    y=YEAR.search(x); y=int(y.group(1)) if y else 0
    text=' '.join(html.unescape(TAG.sub(' ',s[1])) for s in subs)
    text=re.sub(r'\s+',' ',text)
    sents=re.split(r'(?<=[.!?])\s+(?=[A-Z“"(\[])', text)
    hits=[i for i,s in enumerate(sents) if MARK.search(s)]
    by_year[y][0]+=1
    marks_per.append(len(hits))
    if hits:
        n_mark+=1; by_year[y][1]+=1
        for i in hits: passages.append((f,' '.join(sents[max(0,i-3):i+2])))
print(f"mode {mode}: {n_art} articles; {n_resp} with an author response; {n_mark} of those with a decline marker ({100*n_mark/max(1,n_resp):.1f}%)")
print(f"marker sentences: {len(passages)}; mean per article with a response: {sum(marks_per)/max(1,len(marks_per)):.2f}; articles with 3 or more: {sum(m>=3 for m in marks_per)}")
print("by year (articles with a response, with a marker):", {k:tuple(v) for k,v in sorted(by_year.items())})
random.seed(64); random.shuffle(passages)
k=int(sys.argv[3]) if len(sys.argv)>3 else 0
for f,p in passages[:k]: print('---',f,'\n',p[:1100])
