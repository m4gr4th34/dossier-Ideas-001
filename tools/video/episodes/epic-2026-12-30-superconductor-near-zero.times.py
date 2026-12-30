#!/usr/bin/env python3
"""Writes every picture's cues (seconds into its scene) from the words of the take. A phrase starting with > is timed at its END."""
import json, re
E = '/tmp/recap/eps/epic1230.json'; ep = json.load(open(E)); T = json.load(open('/tmp/recap/out/timings.json')); nz = lambda w: re.sub(r'[^a-z0-9-]', '', w.lower())
CUES = {
 's1': dict(kind='iceloop', carries='carries', noloss='no loss', needs='needs extreme', cold='>extreme cold', three='three labs', starts='starts working', water='>of water', kitchen='kitchen', freezer='>kitchen freezer', catch='a catch', enormous='enormous', headline='the headline', true='true'),
 's2': dict(kind='sevenyears', layout='hero', below='Below a', loses='loses all', resist='>electrical resistance', most='most that', hundreds='hundreds', zero='>below zero', n2019='nineteen', compound='compound of', crushed='crushed', diamonds='diamonds', record='the record', minus='minus', c23='>twenty-three', then='Then', seven='seven years', years='>seven years', higher='higher', two='Two claims', room='room', roomt='>room temperature', published='published', withdrawn='withdrawn'),
 's3': dict(kind='recipe', layout='right', n2024='twenty-four', search='search predicted', recipe='recipe', add='add', scandium='scandium', three='Three teams', china='China', germany='Germany', each='Each squeezed', metal='metal', hydrogen='hydrogen between', between='between two', diamonds='diamonds', million='two million', times='times the', air='the air', laser='laser', every='every lab', fall='fall near', zero='zero', m3='>minus three', minus6='Minus six', six='>six', third='>the third'),
 's4': dict(kind='threefalls', layout='none', starting='starting', fall='fall is', notzero='zero So', lined='lined', strict='strict', reach='reach zero', m11='>Minus eleven', m30='>Minus thirty', m37='>Minus thirty-seven', cooling='cooling', warming='while warming', plus='plus fourteen', p14='>plus fourteen', thermo='thermometer', truth='truth', between='in between', freezing='freezing point', possible='possible', shown='not shown', two='>other two'),
 's5': dict(kind='cutgem', layout='right', record='old record', m23='>twenty-three', starting='starting point', yard='yardstick', all='all three', beat='beat it', predicted='predicted', computer='computer', made='made by', once='>at once', one='One sample', nine='nine months', later='>months later', claim='the claim', smaller='smaller', draft='first draft', t25='>twenty-five Celsius', published='published', above='above', m3='>minus three', shrank='shrank', survived='survived'),
 's6': dict(kind='letgo', layout='none', pressure='pressure', half='more than', earth='>the Earth', letgo='Let go', falls='falls apart', samples='samples', hair='>a hair', nobody='Nobody', signature='signature', pushing='pushing', out='>field out', labs='the labs', agree='agree', crystal='crystal', work='>the work'),
 's7': dict(kind='thaw', layout='hero', four='four out', seen='>has seen', three='Three labs', missing='signature is', reach='Reach', one='one Eight', nothing='Nothing', leaves='leaves', diamonds='diamonds', yet='yet', cold='cold', hard='>hard part', pressure='The pressure', end='>pressure is'),
}
def find(sid, phrase):
    end = phrase.startswith('>'); ws = [w for p in T[sid]['words'] for w in p]; a = [nz(w[0]) for w in ws]; b = [nz(x) for x in phrase.lstrip('>').split()]
    for i in range(len(a) - len(b) + 1):
        if a[i:i + len(b)] == b: return round(0.40 + (ws[i + len(b) - 1][2] if end else ws[i][1]), 2)
    raise SystemExit('missing phrase in %s: %s' % (sid, phrase))
for sc in ep:
    c = dict(CUES[sc['id']]); kind = c.pop('kind'); lay = c.pop('layout', sc.get('layout')); sc['viz'] = dict(kind=kind, c=[960, 540], R=540, **(dict(clear=1) if sc['id'] != 's7' else {}), T={k: find(sc['id'], v) for k, v in c.items()})
    if lay == 'none': sc.pop('layout', None)
    elif lay: sc['layout'] = lay
    for e in sc['screen']:
        if e['t'] == 'step': e['pt'] = 13 - [q for q in sc['screen'] if q['t'] == 'step'].index(e)      # the house ladder 13, 12, 11: the renderer cannot draw a 'step' line without a type size
json.dump(ep, open(E, 'w'), indent=1, ensure_ascii=False); print({sc['id']: sc['viz']['T'] for sc in ep})
