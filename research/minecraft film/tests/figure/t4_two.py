"""4. Two figures face each other: a side shot, then a close shot of one face. They nod and gesture while they 'talk'."""
from common import *
def man(tag, x, yaw, skin, model, item):
    return (f'summon mannequin {x} {G} 0.5 {{Rotation:[{yaw}f,0f],Tags:["{tag}"],hide_description:1b,'
            f'profile:{{texture:"entity/player/{model}/{skin}",model:"{model}"}},equipment:{{mainhand:{{id:"minecraft:{item}"}}}}}}')
A, B = "@e[tag=fig_1,limit=1]", "@e[tag=fig_2,limit=1]"
fr = setup([man("fig_1", X - .25, -90, "steve", "wide", "bread"), man("fig_2", X + 1.25, 90, "alex", "slim", "emerald")])
side = mc_film.look((X + .5, G + 1.5, -4.2), (X + .5, G + 1.05, .5))
fr += [{"cam": side, "fov": 50, "settle": 20}, {"cmd": ["tick freeze"], "settle": 5}]
def nod(i, a, n=12):
    k = (i - a) / n
    return 14 * math.sin(math.pi * k) if 0 < k < 1 else 0
for i in range(135):
    c = [f"rotate {A} -90 {nod(i, 10) + nod(i, 24):.2f}", f"rotate {B} 90 {nod(i, 50) + nod(i, 95) + nod(i, 110):.2f}"]
    if i == 12: c.append(f"swing {A} mainhand whack 14t")
    if i == 52: c.append(f"swing {B} mainhand whack 14t")
    if i < 75:
        cam, fov = side, 50
    else:                                       # over Steve's shoulder side, on Alex's face, slowly nearer
        d = 1.55 - .3 * (i - 75) / 60
        cam, fov = mc_film.look((X + 1.25 - d, G + 1.68, .5 - d * .55), (X + 1.25, G + 1.55, .5)), 40
    fr.append({"cmd": c + ["tick step 1"], "cam": cam, "fov": fov, "settle": 4, "file": f"f{i+1:05d}.png"})
fr.append(END)
shoot("t4_two", fr, picks=[1, 18, 30, 57, 74, 76, 100, 116, 135])
