#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END; a * before the phrase takes its SECOND place in the scene.
Nothing is typed in as seconds: re-run on any take of the same words. Number words also match as digits."""
import json, re
E = '/tmp/recap/eps/rl1226r.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
CUES = {
 's1': dict(kind='r6ask', thumb=('onehas', 0.1), does='Does', wide='wide', gap='gap', rich='rich and', poor='poor', slow='slow', down='>country down', taxes='taxes', turn='turn', answer='>the answer', ineq='Inequality has', measure='measure', gini='Gini', zero='Zero', everyone='everyone', same='>the same', hundred='A hundred', onehas='one person', all='>it all', in2000='In 2000', barro='Barro', famous='famous', depends='depends', howrich='how rich', poorc='In poor', more='more inequality', went='went', slower='slower', slowend='>slower growth', richc='In rich', faster='faster', end='>faster growth'),
 's2': dict(kind='r6bet', his='His', ended='ended', so='So I', three='three', decades='decades', y2015='2015', n141='141', wrote='wrote', bet='bet', pattern='pattern', survive='survive', lost='lost', among='Among the poorest', third='>poorest third', ten='ten more', points='points', ineq='of inequality', seven='seven', less='less', year='>every year', rich='Among the richest', richest='richest', nothing='nothing', zero='zero', soharm='So the', harm='harm', there='>was there', boost='The boost', not_='was not', end='>was not'),
 's3': dict(kind='r6again', missing='missing', half='half', then='Then I', read='read', second='second', look='>second look', y2008='2008', data='>of data', harm='The harm', poorer='poorer', clearer='clearer', boost='The boost', rich='rich', he='He', little='little', evidence='evidence', for_='>for it', his='In his', numbers='numbers', simply='simply', fades='fades', twelve='twelve', dollars='>thousand dollars', person='>per person', my='In my', rough='rough', fades2='*fades', ten='ten thousand', end='>ten thousand'),
 's4': dict(kind='r6sink', result='A result', expect='expect', attack='attack', new='On New', wrote='wrote', six='six', ways='ways', fall='fall', apart='>fall apart', odds='odds', each='for each', ran='ran', once='once', is1='Is it only', eastern='Eastern', bloc='bloc', nineties='nineties', equal='equal', collapsing='collapsing', take='Take', n28='twenty-eight', out='>countries out', pattern='The pattern', holds='holds', is2='Is it one', decade='odd decade', leave='Leave', each2='each decade', turn='turn', holds2='It holds', three='three', end='>three times'),
 's5': dict(kind='r6own', then='Then', test='test', mattered='mattered', stop='Stop', comparing='comparing', other='>each other', follow='Follow', country='country against', own='own past', past='>own past', when='When', moved='moved', did='did its', growth='growth', move='>growth move', no='Not that', tellno='>could tell', across='Across', hund='hundred', countries='>ten countries', nothing='nothing different', zero='zero', here='So here', two='two sentences', sound='sound', alike='alike', unequal='Unequal', poorc='poor countries', slowly='slowly', found='found', make='Make', equal='equal', grow='grow', faster='faster', cannot='cannot', say='>cannot say'),
 's6': dict(kind='r6field', research='research', splits='splits', line='line', study='study', follows='follows', through='through', reports='reports', reverse='reverse', pattern='pattern', helping='helping', poor='poor', hurting='hurting', rich='rich ones', bank='A World', check='recheck', four='three studies', clear='clear', harm='>clear harm', found='found their', tools='tools', weak='weak', either='either', direction='>either direction', and_='And in', pooled='pooled', n531='531', estimates='>531 estimates', small='small', average='average', with_='with studies', follow='follow', leaning='leaning', other='>other way'),
 's7': dict(kind='r6which', quarter='quarter', century='century', compare='Compare', ineq='inequality', slower='slower', where='where', poor='>are poor', follow='Follow', country='>one country', answer='answer', blurs='blurs', flips='flips', when='When', good='good', bad='bad', ask='ask', which='which', made='>they made', my='My', rough='rough', one='one run', income='income', control='control', no='no cause', cause='cause', shown='>cause shown'),
}
DIG = {'six': '6', 'fifteen': '15', 'three': '3', 'five': '5', 'two': '2', 'four': '4', 'one': '1', 'eleven': '11', 'twelve': '12', 'thirty': '30', 'seventyeight': '78', 'sixtytwo': '62'}
same = lambda a, b: a == b or DIG.get(b) == a or DIG.get(a) == b
def find(sid, phrase):
    end = '>' in phrase[:2]; nth = 1 if '*' in phrase[:2] else 0; ws = [w for p in T[sid]['words'] for w in p]; flat = []                # a word with a hyphen may be heard as two
    for w in ws: flat.append((nz(w[0]), w[1], w[2]))
    a = [w[0] for w in flat]; b = [nz(x) for x in phrase.lstrip('>*').split()]
    if b[-3:] == ['easy', 'to', 'state']: b = ['easytostate'] if 'easytostate' in a else b
    hits = [i for i in range(len(a) - len(b) + 1) if all(same(p, q) for p, q in zip(a[i:i + len(b)], b))]
    if len(hits) <= nth and '-' in phrase: b = [nz(x) for x in re.split(r'[\s-]+', phrase.lstrip('>*'))]; hits = [i for i in range(len(a) - len(b) + 1) if all(same(p, q) for p, q in zip(a[i:i + len(b)], b))]
    if len(hits) <= nth: raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
    i = hits[nth]; return round(0.40 + (flat[i + len(b) - 1][2] if end else flat[i][1]), 2)
KN = open('/tmp/recap/src/viz3.py').read()
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); th = c.pop('thumb', None); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, T={k: find(sc['id'], v) for k, v in c.items()})
    if th: sc['viz']['thumb'] = round(sc['viz']['T'][th[0]] + th[1], 2); sc['viz']['fit'] = [1520, 430, 0.93]      # only the thumbnail reads these two
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False)
if __name__ == '__main__':
    for sc in ep: print(sc['id'], sc['viz'].get('T'))
