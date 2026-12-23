import json
P = json.load(open('places.json'))
AFR = 'DZ AO BJ BW BF BI CM CV CF TD KM CG CD DJ EG GQ ER SZ ET GA GM GH GN GW CI KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW SN SL SO ZA SS SD TZ TG TN UG ZM ZW EH'.split() + ['Somaliland', 'W. Sahara']
W = json.load(open('../../tool/world.json', encoding='utf-8'))
def ring(code, i=None):
    R = [p[0] for p in W['countries'][code]['polys']]
    return R[i] if i is not None else max(R, key=len)
shapes = {'us48': ring('US', P['us_ring']), 'alaska': ring('US', P['ak_ring']), 'china': ring('CN'), 'india': ring('IN'), 'russia': ring('RU')}
def square(lon, lat, km):
    import math
    dy = km/2/111; dx = km/2/(111*math.cos(math.radians(lat)))
    return [[lon-dx, lat-dy], [lon+dx, lat-dy], [lon+dx, lat+dy], [lon-dx, lat+dy]]
shapes.update({'sqE': square(-26, 0, 1500), 'sqN': square(48, 68, 1500), 'sqNbig': square(48, 68, 3600)})
GH = [-41, 73]; BESIDE = [-36, 14]
T = []
def add(**k): T.append(k)
# Africa, all film long
add(do='paint', who=AFR, color='orange', at=0, take=0.01)
# 1 the school map
add(do='carry', who='GL', to=GH, color='blue', scale=3.2, at=0, take=0.01, until='On a school', fade=0.05)
add(do='carry', who='GL', **{'from': GH}, to=BESIDE, color='blue', scale=3.2, at='On a school', take=1.3, until='It is not', fade=0.05)
add(do='carry', who='GL', **{'from': BESIDE}, to=BESIDE, color='blue', scale=[3.2, 1, 'not even', 0.8], at='It is not', take=0.01, until='So why', fade=0.3)
add(do='label', text='Greenland', place=GH, kind='country', at=0, until='On a school', size=54, color='white')
add(do='title', text='SCHOOL MAP', at='On a school', until='It is not', size=92)
add(do='label', text='Greenland', place=BESIDE, kind='tag', at='as big', until='So why')
add(do='label', text='Africa', place=[18, 8], kind='country', at='Africa', until='So why', size=64)
add(do='title', text='REALLY?', at='It is not', until='Africa covers', size=110)
add(do='number', to=30, after=' million km²', at='thirty-0.3', lands='kilometres', until='So why', y=285)
add(do='number', to=2, after=' million km²', at='Greenland#2-0.2', lands='has', until='why', place=[-24, -10])
# 2 the trick
add(do='title', text='THE TRICK', at='So why', until='The nearer')
add(do='paint', area='sqE', color='yellow', land=False, alpha=0.95, at='A flat', until='Now lift')
add(do='paint', area='sqN', color='yellow', land=False, alpha=0.95, at='A flat+0.3', until='Now lift', becomes={'area': 'sqNbig', 'at': 'nearer', 'take': 2.4})
add(do='label', text='same size', place=[18, 45], kind='tag', at='stretch', until='The nearer')
add(do='label', text='NORTH: stretched', place=[48, 68], kind='tag', at='harder', until='Now lift', side='down')
add(do='number', to=10, before='× ', at='pole', lands='pulls', until='Africa sits', y=300)
add(do='carry', who='GL', to=GH, color='blue', scale=[1, 3.2, 'small places', 1.0], at='Up north', take=0.01, until='Now lift', fade=0.05)
add(do='line', points=[[-55, 0], [-10, 0], [30, 0], [75, 0]], curve='parallel', color='black', width=8, dash=True, at='Africa sits', take=1.0, until='Now lift')
add(do='label', text='barely grows', place=[20, 0], kind='tag', at='barely-0.4', until='Now lift')
# 3 carried south, then fourteen
spots = sorted(P['gl'], key=lambda p: (p[0]-17)**2 + (p[1]-9)**2)
first = spots[0]
add(do='carry', who='GL', to=GH, color='blue', scale=3.2, at='Now lift', take=0.01, until='carry', fade=0.02)
add(do='carry', who='GL', to=first[:2], spin=first[2], color='blue', scale=[3.2, 1, 'Watch-0.2', 1.2], at='carry', take=2.0, arc=300, until='Even Algeria-0.35', raise_=30)
add(do='label', text='REAL SIZE', place=first[:2], kind='tag', at='This', until='Put+0.2')
times = [25.0, 26.3, 27.1, 27.65, 27.9, 28.15, 28.35, 'Eight', 28.75, 'Ten', 29.2, 'Twelve', 29.7, 'Fourteen']
words = json.load(open('words.json'))['words']
def sec(x): return x if not isinstance(x, str) else next(w['start'] for w in words if w['word'].strip('.,?') == x)
times = [sec(t) for t in times]
end = sec('Even') - 0.35
for i, (s, t) in enumerate(zip(spots, times)):
    if i: add(do='carry', who='GL', **{'from': first[:2]}, to=s[:2], spin=s[2], color=['blue', '#7fb2e8'][i % 2], raise_=25, at=round(t-0.15, 2), take=0.3, arc=250, until=end, fade=0.2)
    if i < 3: add(do='title', text=str(i+1), at=round(t, 2), until=round(times[i+1] - 0.02, 2), take=0.08, fade=0.02, size=170)
add(do='number', **{'from': 3}, to=14, at=times[3], lands='Fourteen', until=end, y=285)
add(do='label', text='Greenlands', place=[-2, -26], kind='tag', at='Greenlands', until=end)
# 4 one country each
add(do='paint', who='DZ', color='yellow', at='Even Algeria', until='bigger-0.2')
add(do='carry', who='GL', **{'from': [-15, 34]}, to=[2.5, 28], color='blue', at='beats-0.3', take=0.8, until='bigger-0.2')
add(do='label', text='Algeria', place=[2, 37], kind='tag', at='Algeria', until='bigger-0.2')
add(do='paint', who='CD', color='yellow', at='So does', until='bigger-0.2')
add(do='carry', who='GL', **{'from': [-8, -8]}, to=[23, -3], color='blue', at='Congo-0.4', take=0.8, until='bigger-0.2')
add(do='label', text='Congo', place=[31, -6], kind='tag', at='Congo', until='bigger-0.2')
# 5 three giants inside Africa
for (name, col, word, lab), s in zip([('us48', 'purple', 'America', 'USA'), ('china', 'red', 'China', 'China'), ('india', 'green', 'India', 'India'), ('alaska', 'purple', 'America', None)], P['three']):
    add(do='carry', who=name, to=s[:2], spin=s[2], **{'from': [s[0]-45, s[1]+8]}, color=col, at=word+'-0.2', take=0.7, arc=600, until='Even mighty-0.15', fade=0.2)
    if lab: add(do='label', text=lab, place=s[:2], kind='tag', at=word+'-0.1', until='Even mighty-0.15')
# 6 Russia
RU = [95, 63]; r = P['ru']
add(do='carry', who='russia', to=RU, color='green', scale=[1, 1.6, 'swells-0.2', 0.8], at='Even mighty', take=0.01, until='Bring', fade=0.02)
add(do='label', text='Russia', place=[75, 68], kind='tag', at='Russia', until='Bring')
add(do='carry', who='russia', **{'from': RU}, to=r[:2], spin=r[2], color='green', scale=[1.6, 1, 'Bring', 1.1], at='Bring', take=1.3, arc=500, until='So next')
add(do='label', text='Russia', place=r[:2], kind='tag', at='down+0.4', until='So next')
add(do='title', text='almost 2× Russia', at='almost', until='So next+0.3', size=80)
# 7 back to the start
add(do='carry', who='GL', to=GH, color='blue', scale=[1, 3.2, 'top-0.3', 0.9], at='So next', take=0.01, until='lied#2', fade=0.02)
add(do='carry', who='GL', to=GH, color='blue', scale=[3.2, 1, 'lied#2', 0.6], at='lied#2', take=0.01, until='Greenland#5-0.3', fade=0.02)
add(do='carry', who='GL', to=GH, color='blue', scale=[1, 3.2, 'Greenland#5-0.3', 0.8], at='Greenland#5-0.3', take=0.01)
add(do='title', text='14× smaller than Africa', at='lied#2', size=80)
add(do='title', text='SCHOOL MAP', at='school#2', until='Your#2', size=92)
add(do='label', text='Greenland', place=GH, kind='country', at='Greenland#5', size=54, color='white')
for t in T:
    if 'raise_' in t: t['raise'] = t.pop('raise_')
START = {'look': [-14, 38], 'wide': 11500}
cam = [dict(at=0, drift=2, **START),
 dict(at='It is not-0.3', look=[-6, 6], wide=11500, take=1.2),
 dict(at='So why-0.2', look=[0, 36], wide=12500, take=1.3),
 dict(at='Now lift-0.4', look=[-18, 42], wide=12000, take=0.8),
 dict(at='carry+0.2', look=[6, 4], wide=10000, take=2.0),
 dict(at=28.2, look=[18, -1], wide=10000, take=1.0, drift=0.3),
 dict(at='Even Algeria-0.4', look=[8, 13], wide=7600, take=1.1),
 dict(at='And Africa-0.3', look=[18, 0], wide=10000, take=1.0, drift=0.3),
 dict(at='Even mighty-0.3', look=[65, 45], wide=13000, take=1.1),
 dict(at='Bring+0.1', look=[25, 8], wide=11500, take=1.4),
 dict(at='So next', take=2.0, **START)]
for k in cam: k['wide'] = round(k['wide']*0.84); k['up'] = -0.035
json.dump({'style': 'atlas', 'words': 'words.json', 'shapes': shapes, 'camera': cam, 'things': T}, open('film.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
