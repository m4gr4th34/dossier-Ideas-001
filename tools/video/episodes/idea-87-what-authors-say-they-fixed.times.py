#!/usr/bin/env python3
"""Writes the cues (seconds into each scene) for idea87 from the words of the take. A phrase starting with > is timed at its END."""
import json, re
E = '/tmp/recap/eps/idea87.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='realerr', layout='hero', checks='checks papers', made='made-up', plant='plant', easyf='easy to find', finde='>to find', real='real ones', who='who says', wrong='>was wrong', some='sometimes', fix='fix the', paper='>the paper', leave='leave', notee='>a note', how='how often', counted='counted', countede='>counted'),
 's2': dict(kind='commentbox', layout='none', post='post their', keeps='keeps', version='>every version', small='a small', boxe='>comment box', fills='fills', most='most', p12='twelve', f3='three', acc='accepted', but='but now', two='version two', twoe='>a lemma', old='old version', err='error the', neww='new one', fix='>the fix', author='author wrote', label='label'),
 's3': dict(kind='threefields', layout='right', took='took', each='each of', q='quantum', m='machine', c='combinatorics', rev='two thousand', reve='>been revised', rule='a fixed', marked='marked', markede='>fifty-two', error='error mistake', mistake='mistake', bug='bug', read='i read', reade='>all fifty-two', real='forty-five', reale='>admissions', rest='the rest', est='an estimate', pub='a publishers', sty='a styling'),
 's4': dict(kind='goldthreads', layout='hero', per='per hundred', perse='>revised papers', comb='combinatorics', three='three admissions', quant='quantum', two='two and', half='>a half', ml='machine learning', less='less than', one='>half of one', t3='three papers', out='out of', e827='>twenty-seven', arch='same archive', box='same comment', day='same starting', either='either', fewer='far fewer', fewere='>fewer errors', orr='or their', fix='fix them', without='without', so='>saying so'),
 's5': dict(kind='bluntnotes', layout='none', s1='a sign', broke='broke', thm='theorem', o2='one says a section', sec='a section', rem='removed', bug='>a bug', o3='one says only', this='this draft', wrong='>is wrong', n24='twenty-four', say='say where', lem='a lemma', pro='a proof', se='a section a', fig='a figure', that='that is', mach='machine', scored='scored', ag='>against'),
 's6': dict(kind='hundredthousand', layout='right', so='so the', exists='exists', free='free', rate='at this', hun='a hundred', pape='>revised papers', nine='nineteen', nine_='>nineteen hundred', each='each labelled', auth='>own author', notnew='the idea is', others='others', maths='mathematics', withd='withdrawn', adds='what this', rat='the rate', gap='the gap', catch='the catch', one='one reader', me='me the', latest='the latest', latee='>each paper', sil='silence', most='most revisions', nothing='nothing', end='>at all'),
 's7': dict(kind='heldthreads', layout='none', six='six', held='>guesses held', next='next', year='a full', every='every versions', turn='to turn', f45='forty-five', sev='several', hun='>hundred', then='then the', hand='hand an', old='the old', without='without', notes='>the notes', count='count how', finds='>it finds'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout'); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if lay == 'none': sc.pop('layout', None)
    else: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz']['T'])
