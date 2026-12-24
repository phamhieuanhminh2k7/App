import math
places = {'Bir Tawil': [33.65, 21.88]}
def lift(pts, h, tilt): return [[a, round(b + h * math.tan(math.radians(tilt)) / 111, 4)] for a, b in pts]   # a line laid on the top of a block, as this camera sees it
lines = {'1899': [[24.98, B], [36.871, B]], '1899 near': [[31, B], [36.871, B]], '1902 a': [[31, B], nw], '1902 b': [nw] + south + [ne], '1902 c': [ne] + up,
  '1902 top': lift([[31, B], nw] + south + [ne] + up, 24, 40), 'coast': lift(coast[::-1], 20, 50), 'ship': [[37.75, 21.75], [37.15, 22.35], [36.7, 22.85], [36.35, 23.2]]}
camera = [
 dict(at=0, look='Bir Tawil', wide=190, tilt=38, take=0, why='the odd place at once: a pit between two blocks'),
 dict(at=.4, look=[31.5, 21.5], wide=2600, tilt=36, take=2.1, why='everybody claims something'),
 dict(at='Not-0.65', look=[33.65, 21.95], wide=290, tilt=42, turn=7, take=1.9),
 dict(at='In-0.15', look=[31.2, 22.6], wide=1400, tilt=48, take=1.35),
 dict(at='Then-0.1', look=[34.6, 22.35], wide=520, tilt=44, turn=-6, take=1.4),
 dict(at='fit', look=[33.65, 22.0], wide=230, tilt=46, turn=5, take=1.25),
 dict(at='bends-0.25', look=[35.3, 22.6], wide=400, tilt=46, turn=-6, take=1.15),
 dict(at='So', look=[34.75, 22.2], wide=520, tilt=40, take=1.2),
 dict(at='Why-0.05', look=[35.05, 22.4], wide=450, tilt=48, turn=-5, take=1.1),
 dict(at='has a coast-0.3', look=[36.3, 22.55], wide=330, tilt=50, turn=-8, take=1.2),
 dict(at='Both-0.15', look=[35.0, 22.3], wide=520, tilt=44, take=1.1),
 dict(at='has to give', look=[33.65, 21.85], wide=250, tilt=46, turn=6, take=1.4),
 dict(at='In#3-0.1', look=[33.65, 21.95], wide=150, tilt=54, turn=-6, take=1.3),
 dict(at='Two#2-0.15', look='Bir Tawil', wide=190, tilt=38, take=1.4, why='the first picture again')]
# --- lands: 1 far north, 2 Egypt, 3 triangle, 4 the piece, 5 Sudan, 6 far south
OTH = [(1, 'JO', .5), (1, 'SA', .7), (1, 'LY', .9), (6, 'TD', 1.1), (6, 'ER', 1.2), (6, 'YE', 1.35), (6, 'CF', 1.5), (6, 'ET', 1.6), (6, 'SS', 1.75), (6, 'NE', 1.45)]
for i, (l, c, t) in enumerate(OTH): block(l, c, (t, 85, ['#bfa873', '#a99a78', '#cdb98a'][i % 3], .5), (N('Not', -.65), 0, None, 1.1), ('It', None, None, 0))
block(2, 'Egypt 1899', (0, 8, Y, 0), (.4, 85, Y, 2.0), (N('Not', -.65), 13, Y, 1.8), (N('In', -.1), 0, PAPER, .45), (N('In', .5), None, PAPER, 0), (N('Simple', -.3), 0, PAPER, 0), (N('Simple', -.1), 45, Y, .4), (N('Then', -.1), 0, Y, .4),
  ('Egypt#2', 24, Y, .4), ('Sudan#2', None, Y, .3), ('Two#2', 0, Y, 0), ('nobody#2', 8, Y, .4))
block(5, 'Sudan without', (0, 8, U, 0), (.4, 85, U, 2.0), (N('Not', -.65), 13, U, 1.8), (N('In', -.1), 0, PAPER, .45), (N('In', .5), None, PAPER, 0), ('Why', 0, U, 0), ('nobody#2', 8, U, .4))
block(5, 'Sudan 1899', (N('Simple', -.3), 0, PAPER, 0), (N('Simple', -.1), 45, U, .4), (N('Then', -.1), 0, U, .4), ('Sudan#2', None, U, 0))
block(5, 'Sudan 1902', ('Sudan#2', 24, U, .4), ('Why', None, U, .3))
block(2, 'Egypt alone', ('Sudan#2', 0, Y, 0), ('Two#2', None, Y, 0))
block(4, 'piece', (0, 0, R, 0), (N('In', -.1), 0, PAPER, .45), (N('In', .5), None, PAPER, 0), ('Sudan#2', 24, Y, .4), ('Why', 0, R, .3), ('Because#2', 13, R, .4), (N('give up', .1), 0, R, .35), (N("Sudan's", -.45), 0, '#3a2a1c', 0), (N('In#3', -.05), 6, R, .4), (N('recognised', .3), 0, R, .4))
add(5.5, do='paint', area='piece', color=PALE[Y], at='dips', take=.7, until='Egypt#2', alpha=1, fade=.05, **{'from': [33.55, 21.73]})
add(5.5, do='paint', area='triangle', color=PALE[U], at='up', take=.8, until='Egypt#2', alpha=1, fade=.05, **{'from': ne})
block(3, 'triangle', ('Why', 0, O, 0), (N('triangle', -.3), 20, O, .4), ('ten', None, O, 0), (N('Both', -.1), 20, O, 0), ('want', 32, O, .35), ('claims', 32, Y, 0), ('triangle#2', 32, U, 0), (N('So#2', -.1), 0, O, .4), ('Two#2', None, O, 0))
T3 = T[3]
for n in range(10): block(3, f'tenth {n+1}', ('ten', 20, ['#fffaf0', '#e2cb98'][n % 2], 0), (N('ten', .05 + n * .085), 30, None, .2), (N('Both', -.35), 20, None, .2), (N('Both', -.1), None, None, 0))
# --- the lines
add(10, do='line', points='1899', curve='parallel', color='black', width=11, head='dot', at='border', by={'1': 'desert'}, until='Simple', fade=.1)
add(10, do='line', points='1899 near', curve='parallel', color='black', width=8, at=N('x')[0] and 'Then+0.4', take=.5, until='Egypt#2', dash=True)
add(10, do='line', points='1902 a', curve='parallel', color='black', width=11, head='dot', at='second', by={'1': 'after drawn'}, until='dips')
add(10, do='line', points='1902 a', curve='parallel', color='black', width=11, at='dips-0.1', take=.05, until='Egypt#2')
add(10, do='line', points='1902 b', curve='parallel', color='black', width=11, head='dot', at='dips-0.05', by={'4': 'and#2'}, until='bends+0.05', fade=.05)
add(10, do='line', points='1902 b', curve='parallel', color='black', width=11, at='bends', take=.05, until='Egypt#2')
add(10, do='line', points='1902 c', curve='parallel', color='black', width=11, head='dot', at='bends', by={str(len(up)): 'after here#3'}, until='Egypt#2')
add(10, do='line', points='1899 near', curve='parallel', color='black', width=11, head='dot', at='straight#2-0.1', take=.75, until='Sudan#2', fade=.1)
add(10, do='line', points='1902 top', curve='parallel', color='black', width=11, head='dot', at='bent-0.1', take=.95, until='Why', fade=.1)
add(10, do='line', points='coast', curve='parallel', color='#17697a', width=16, at='coast-0.1', take=.8, until='Both-0.1')
add(10, do='line', points='ship', color='red', width=2, head='ship', size=80, at='has a coast', take=1.8, until='Both-0.1')
# --- hot potato
def toss(**k):
    for f in (.34, .67, 1): add(11, do='carry', **{**k, 'raise': k['raise'] * f, 'color': k['color'] if f == 1 else '#4a160e'})
toss( who='piece', to=[33.8, 21.28], color=R, spin=360, at="Sudan's-0.45", take=.75, until="Egypt's-0.45", fade=0, **{'raise': 9})
toss( who='piece', **{'from': [33.8, 21.28], 'raise': 9}, to=[33.6, 22.45], color=R, spin=360, at="Egypt's-0.45", take=.8, until='In#3-0.05', fade=0)
# --- small drawings
ic = lambda name, place, at, until, **k: add(12, do='icon', name=name, place=place, at=at, until=until, **k)
ic('question', 'Bir Tawil', 'right-0.1', 'In', color=R, size=130, how='drop', dy=-60)
for i, p in enumerate([[33.45, 21.87], [33.85, 21.86]]): ic('tent', p, f'tribes+{i*.12}', 'bends', color=Y, size=80, how='drop')
for i, p in enumerate([[35.0, 22.3], [35.5, 22.55], [35.85, 22.3]]): ic('tent', p, f'tribes+{.3+i*.12:.2f}', 'fit', color=U, size=80, how='drop'); ic('tent', p, f'bends+{.1+i*.1:.2f}', 'now', color=U, size=80)
ic('flag', [34.95, 22.55], 'Both', 'claims', color=Y, size=150, how='drop')
ic('flag', [35.85, 22.55], 'countries', 'claims', color=U, size=150, how='drop')
ic('person', [32.98, 22.3], 'Egypt#3-0.2', 'In#3', color=Y, size=170)
ic('person', [34.4, 21.3], "Sudan's-0.6", 'In#3', color=U, size=170)
ic('person', [33.52, 21.87], 'American', 'recognised+0.3', color='green', size=210)
ic('flag', [33.68, 21.86], 'planted', 'Two#2', color='purple', size=250, how='drop')
ic('person', [33.31, 21.89], 'daughter', 'recognised+0.3', color='purple', size=165)
ic('crown', [33.31, 21.89], 'princess-0.1', 'recognised+0.3', color=Y, size=90, dy=-148)
ic('cross', [33.68, 21.86], 'recognised', 'Two#2', color=R, size=150, dy=-90, dx=40)
# --- words
lb = lambda text, place, at, until, **k: add(13, do='label', text=text, place=place, at=at, until=until, **k)
lb('Egypt', [33.55, 22.75], 'Egypt', 'In', size=92); lb('Sudan', [33.6, 21.2], 'Sudan', 'In', size=92)
lb('Egypt', [29.5, 25.6], 'desert-0.1', 'Then', size=92); lb('Sudan', [29.8, 19.6], 'desert-0.1', 'Then', size=92)
ti = lambda text, at, until, **k: add(14, do='title', text=text, at=at, until=until, **k)
ti('1899', '1899', 'Then', size=150); ti('1902', '1902', 'fit', size=150); ti("Egypt's map", 'Egypt#2', 'Sudan#2', sub='the line of 1899'); ti("Sudan's map", 'Sudan#2', 'Why', sub='the line of 1902'); ti('2014', '2014', 'daughter', size=150)
add(14, do='number', to=10, **{'from': 1}, after='×', at='ten', lands='bigger', until='coast', size=170)
lb('Red Sea', [37.25, 23.4], 'on#2', 'Both', kind='sea', size=64)
add(14, do='number', to=2000, after=' km²', at='Two#2', lands='kilometres', size=130)
add(9, do='outline', area='piece', color=R, width=10, at='Two#2', take=1.6)
ic('person', [33.3, 22.08], 'and#5', 'wants', color=Y, size=190); ic('person', [33.95, 21.6], 'still-0.1', 'wants', color=U, size=190)
add(12, do='dot', place='Bir Tawil', at=1.2, until='It', color=R, size=9, pulse=True)
