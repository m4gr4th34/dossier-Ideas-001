#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END; phrase|n takes the nth place it is said."""
import json, re
E = '/tmp/recap/eps/idea76r.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r"[^a-z0-9-]", '', w.lower())
CUES = {
 's1': dict(kind='thestamp', layout='hero', pub='published', n223='>twenty-three', most='Most', stamp='stamp', proof='a proof', machine='>by a machine', but='But a', logic='the logic', holds='>holds', cannot='It cannot', question='question', right='>right one', part='That part', words='>in words', days='A few', counted='counted', answer='My answer', fewer='fewer', ten='ten', then='Then', first='>done first', read='read them'),
 's2': dict(kind='tabdrawer', layout='none', guess='guessed', eight='eight', ten='>in ten', script='a script', heading='heading', found='found', n39='thirty-nine', out='Out of', n223='twenty-three', pubd='published', but='But a', sent='>a sentence', note='A note', plainly='plainly', never='and never', title='a title', over='>over it', had='I had', written='>written down', same='same day', die='>die'),
 's3': dict(kind='thereading', layout='right', forty='Forty', drawn='drawn', random='>random', page='For each', heads='headings', pas='passages', every='every', lim='limiting', q='One question', does='Does', concrete='concrete', result='the result', est='>establish', assum='An assumption', unpr='>unproved', size='A size', run='>ever run', case='A case', arg='>argument', five='Five', went='went', before='before', line='>a line'),
 's4': dict(kind='rosewindow', layout='none', n33='Thirty-three', say='>say it', spec='specific', words='>plain words', one='One note', hides='hides', works='>program works', its='Its page', early='early', far='far too', run='>ever to run', five='Five', terms='>terms', two='Two', read='>i read', head='And the', of='Of the notes', nosec='no limits', most='most', limit='>state a limit', myfirst='My first', honesty='honesty', itwas='It was', fmt='formatting'),
 's5': dict(kind='longpage', layout='right', where='where', only='Only', eight='eight', top='top', page='>the page', n25='Twenty-five', lower='>lower down', title='the title', claim='the claim', stamp='the stamp', one='One proves', cipher='cipher', sound='>sound', near='near', bottom='>the bottom', cannot='cannot', rounds='rounds', real='>real cipher', reader='A reader', stops='stops', early='early', never='never', line='>that line'),
 's6': dict(kind='prooftape', layout='none', last='last', stamp='stamp', n32='Thirty-two', forty='>the forty', how='How many', which='Which step', trusted='trusted', which2='Which was', tested='tested', five='Five', guessed='I had', six='six', ten='>in ten', wrong='wrong', fair='To be', tenp='ten pages', nothing='>at all', those='For those', didnot='I did', open='open', see='>to see'),
 's7': dict(kind='overhang', layout='right', cons='A cryptography', whole='whole', ai='with ai', agents='agents', reading='>the reading', listed='listed', ten='ten worst', cases='>cases', title='a title', more='more', gives='>gives', press='One press', many='Many', own='own pages', pages='>own pages', small='small print', there='>there', itwas='It was', small2='small print|2', what='What I cannot', whether='whether', over='>overreach', judge='judge', weigh='And weigh', iam='I am', family='family', author='>author', inclined='inclined', recog='recognise', hedging='>hedging'),
 's8': dict(kind='twolines', layout='none', back='take back', headline='>headline', these='These', mostly='mostly', show='>not show', they='They say it', late='late', fix='the fix', section='>section', two='two lines', top='at the top', every='every', checked='What the', checkedend='>checked', what='And what', didnot='>did not', next='Next', second='second', sorts='sorts', forty='forty', without='without', labels='>my labels'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); phrase, _, nth = phrase.lstrip('>').partition('|'); nth = int(nth or 1); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b:
            nth -= 1
            if not nth: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout'); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if lay == 'none': sc.pop('layout', None)
    else: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz']['T'])
