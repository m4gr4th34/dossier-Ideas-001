"""Idea 92, first look (1 Jan 2027). ONE COUNT.
Question: a company released 821 machine-written mathematics manuscripts in 386 result families and says about 42 percent of
its top-line results have a machine-checked (Lean) statement and proof. WHICH ones got one? If the checked ones are mostly
the easy-to-state kind (a counterexample, a construction), then "42 percent checked" says less about the famous claims
than it sounds.

Data: CONTENTS.md of github.com/openai/math at commit a2bbc6fd79ca59f967fa6599169d1e688ca75185 (fetched 1 Jan 2027, sha256
begins 900a968e8e09cd6b; not kept in this repository). A family counts as CHECKED when its entry carries the link
"([Lean](lean/docs/NNN.md))". That is the repository's own marker; this script does not run any proof.

What I had seen before writing the guesses (so the reader can discount them): the repository's own figure of about 42 percent;
the wording of the first few families' first lines while looking at the file's layout (one Lean marker among roughly eight
number-theory entries); the count of first verbs with the markers stripped. Not seen: any count of markers by kind, date or topic.

KINDS, fixed before the count, from the first sentence with the marker stripped:
  BUILD  = starts with Constructs or Disproves, or contains "counterexample" or "disprove"
  PROVE  = everything else that starts with Proves, Resolves, Establishes, Confirms, Settles or Answers
  OTHER  = the rest
DATES: the month in the family's manuscript folder names (September, October, November, December 2026); a family is LATE
if any of its manuscripts is dated December, EARLY if all are dated September.

GUESSES AND PASS MARKS (probability that the pass mark is met):
 G1 (0.75) The share of families with the marker is between 35 and 50 percent.
 G2 (0.65) BUILD families carry the marker more often than PROVE families, by at least 10 percentage points.
 G3 (0.70) EARLY families carry it more often than LATE families, by at least 15 points.
 G4 (0.55) Families whose first sentence names a "conjecture" carry it less often than those that do not, by at least 5 points.
 G5 (0.50) Of the ten families with a released reasoning summary (007, 017, 087, 102, 159, 197, 221, 271, 287, 362), at
           least six carry the marker.
 G6 (0.60) Of the five families 387 to 391 (the New Year's Eve update: Navier-Stokes blowup, the arithmetic tensor curve,
           cosmic censorship, Newtonian explosions and one more), at most two carry the marker in CONTENTS.md.
Expected met: 3.75 of 6. What would sink the idea: G2 failing with BUILD and PROVE within 5 points of each other.
"""
import re, sys, hashlib
path=sys.argv[1] if len(sys.argv)>1 else '/tmp/i92/CONTENTS.md'
raw=open(path,'rb').read(); t=raw.decode('utf-8'); print('file sha256 begins', hashlib.sha256(raw).hexdigest()[:16], 'bytes', len(raw))
heads=[(m.start(), int(m.group(1)), m.group(2), m.group(3)) for m in re.finditer(r'\*\*(\d{3})\. (.*?)\.\*\* ([^\n]*)', t)]
fams=[]
for k,(pos,num,title,desc) in enumerate(heads):
    end=heads[k+1][0] if k+1<len(heads) else len(t); body=t[pos:end]
    checked='([Lean](lean/docs/' in desc or '[Lean](lean/docs/' in body[:len(desc)+400]
    plain=re.sub(r'\(\[Lean\].*','',desc).strip(); first=plain.split()[0].strip(',.') if plain else ''
    low=(title+' '+plain).lower()
    kind='BUILD' if (first in('Constructs','Disproves') or 'counterexample' in low or 'disprove' in low) else ('PROVE' if first in('Proves','Resolves','Establishes','Confirms','Settles','Answers') else 'OTHER')
    months=set(re.findall(r'-(September|October|November|December)-\d{1,2}-2026', body))
    when='LATE' if 'December' in months else ('EARLY' if months=={'September'} else 'MID')
    fams.append(dict(num=num,checked=checked,kind=kind,when=when,conj='conjecture' in low,n_ms=len(set(re.findall(r'\]\(preprints/([^/]+)/',body)))))
n=len(fams); c=sum(f['checked'] for f in fams)
def share(sel):
    s=[f for f in fams if sel(f)]; k=sum(f['checked'] for f in s); return k,len(s),(100.0*k/len(s) if s else float('nan'))
print('families found',n,'(the file says 386); with the marker',c,'= %.1f percent'%(100.0*c/n))
rows={}
for name,sel in [('BUILD',lambda f:f['kind']=='BUILD'),('PROVE',lambda f:f['kind']=='PROVE'),('OTHER',lambda f:f['kind']=='OTHER'),('EARLY',lambda f:f['when']=='EARLY'),('MID',lambda f:f['when']=='MID'),('LATE',lambda f:f['when']=='LATE'),('names a conjecture',lambda f:f['conj']),('names none',lambda f:not f['conj'])]:
    rows[name]=share(sel); print('%-20s %3d of %3d = %5.1f percent'%((name,)+rows[name]))
rs=[7,17,87,102,159,197,221,271,287,362]; k5=sum(f['checked'] for f in fams if f['num'] in rs); n5=sum(1 for f in fams if f['num'] in rs)
ny=[f for f in fams if 387<=f['num']<=391]; k6=sum(f['checked'] for f in ny)
print('reasoning-summary families with the marker:',k5,'of',n5,'; families 387-391 with the marker:',k6,'of',len(ny),[ (f['num'],f['checked']) for f in ny])
G1=35<=100.0*c/n<=50; G2=rows['BUILD'][2]-rows['PROVE'][2]>=10; G3=rows['EARLY'][2]-rows['LATE'][2]>=15
G4=rows['names none'][2]-rows['names a conjecture'][2]>=5; G5=k5>=6; G6=k6<=2 and len(ny)==5
met=[G1,G2,G3,G4,G5,G6]; print('G1..G6 met:',met,'=',sum(met),'of 6; expected 3.75')
print('BUILD minus PROVE: %.1f points; EARLY minus LATE: %.1f points; no conjecture minus conjecture: %.1f points'%(rows['BUILD'][2]-rows['PROVE'][2],rows['EARLY'][2]-rows['LATE'][2],rows['names none'][2]-rows['names a conjecture'][2]))
