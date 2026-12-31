#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END."""
import json, re
E = '/tmp/recap/eps/epic1231.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='enddate', layout='hero', put='put an', end='end date', ende='>end date', locks='locks that', much='much of', net='>the internet', bank='bank', login='>login', pass_='passkeys', phone='>your phone', pad='The padlock', brow='>browser', reason='The reason', new='new mathematics', maths='>new mathematics', labs='>AI labs', andit='And it', shown='shown', pub='>public'),
 's2': dict(kind='fivehands', layout='none', here='Here', five='Five US', signed='signed', one='one statement', intel='intelligence', white='White', nsa='NSA', cyb='cyber defence', nist='>NIST', it='It says', math='mathematical', disc='discoveries', labs='>AI labs', some='some of', codes='codes', risk='>at risk', same='The same', rewrote='rewrote', time='>its timetable', rule='rulebook', gov='government', must='must', follow='>follow', much='much of', copies='copies'),
 's3': dict(kind='lightpath', layout='right', these='These', ell='elliptic', curves='>elliptic curves', named='named', p256='>P-256', oct='In October', ret='retirement', set_='set for', y35='thirty-five', y35e='>thirty-five', now='Now', use='use at', risk='>risk', now2='>starting now', nonew='And no', after='after', y27='twenty-seven', y27e='>twenty-seven', eight='Eight', years='>Eight years', gone='gone', noon='>afternoon', older='The older', rsa='RSA', bigger='bigger', follow='follow', few='a few', behind='>behind'),
 's4': dict(kind='nightridge', layout='none', here='Here', years='For years', reason='the reason', locks='these locks', quant='a quantum', comp='>computer', exist='>exist yet', this='This statement', not_='not point', one='>to one', points='It points', math='>mathematics', done='done', labs='>labs', four='Four weeks', gov='the governments', these='these models', solved='solved', hard='hardest', prob='>problems', cons='consequences', codes='>for codes'),
 's5': dict(kind='emptycases', layout='right', catch='>catch', method='No method', pub='>published', broken='No broken', shown='>shown', state='The statement', name='name the', labs='>labs', agen='The agencies', view='view', chg='changed', dec='>of December', immed='immediate', threat='>threat', nobody='nobody', outside='outside', check='check', math='>the mathematics', world='The world', move='move', trust='>trust', analyst='One analyst', brit='Britain', can='Canada', eu='European', kept='kept', old='>old dates'),
 's6': dict(kind='mastercabinet', layout='none', ran='I ran', every='Every', conn='connection', leans='leans', short='short', keys='>master keys', trusts='>trusts', opened='opened', machine='machine', counted='counted', hund='A hundred', n115='>hundred and fifteen', keys2='>fifteen master keys', three='Three', curve='>small curve', early='early', date='>end date', h112='A hundred and twelve', n112='>and twelve', rsa='RSA', bigger='bigger', next='next', line='>in line', new='And the', safe='quantum-safe', kind_='>quantum-safe kind', zero='Zero', under='Under', every2='every master', repl='>be replaced', guessed='I guessed', first='>first', held='held', hard='>hard ones'),
 's7': dict(kind='twoglobes', layout='right', so='So why', either='either', first='>a first', if1='If the', strong='strong', fear='>fear', mach='machines', crack='a crack', found='foundation', trusted='trusted', y80='>eighties', if2='If it', gov='a government', moved='moved', table='>timetable', results='results', public='the public', see='>see', brow='Browser', dates='dates', spring='spring', press='press', so2='So the', watch='watch', simple='>simple', will='Will', ever='ever', pub='>published'),
 's8': dict(kind='standson', layout='hero', size='Size', five='five out', if_='If it', changes='changes', stands='stands', proof='Proof', two='two', docs='documents', read='I read', source='>source', disc='The discovery', unpub='>unpublished', reach='Reach', rfive='>Reach five', brow='Every browser', phone='>every phone', twelve='Twelve', fif='>fifteen', few='A few', lines='lines', table='>table', perhaps='And perhaps', first='first', mach='machines', math='mathematics', moved='moved', nation='nations', dead='>deadlines'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
PX = dict(s2=64, s3=52, s4=62, s5=62, s6=70)          # px on a title, only where the words would not fit
for sc in ep:
    for e_ in sc['screen']:
        if e_.get('col') == 'blue': e_['col'] = 'teal'      # render2.py has no colour called blue and stops on it; 'teal' is its name for the theme's own colour, which is blue in this film
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout'); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if sc['id'] in PX: next(e_ for e_ in sc['screen'] if e_['t'] == 'title')['px'] = PX[sc['id']]
    if lay == 'none': sc.pop('layout', None)
    else: sc['layout'] = lay
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz']['T'])
