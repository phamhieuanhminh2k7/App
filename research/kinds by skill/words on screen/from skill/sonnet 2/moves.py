import math

CREAM="#FFF0D9"; PLUM="#2A0F2E"; GOLD="#FFC23D"; CORAL="#FF6B4A"; RED="#B8321F"; PEACH="#FFD9B8"

def pop(f, t, n=9):
    u = max(0.0, min(1.0, (f - t) / n))
    if u <= 0: return 0.0
    return 1 + 2.2*(u-1)**3 + 1.2*(u-1)**2

def eye(k, x, y, r, tx, ty, lid=1.0, white=CREAM, dark=PLUM):
    if r <= 1: return
    if lid < 0.2:
        k.line(x-r, y, x+r, y, max(4, r*0.22), dark if white != CREAM else CREAM)
        return
    k.circle(x, y, r, white)
    dx, dy = tx-x, ty-y
    d = math.hypot(dx, dy) or 1
    k.circle(x+dx/d*r*0.45, y+dy/d*r*0.45, r*0.48, dark)

def pair(k, x, y, r, tx, ty, lid=1.0, **kw):
    eye(k, x-r*1.15, y, r, tx, ty, lid, **kw)
    eye(k, x+r*1.15, y, r, tx, ty, lid, **kw)

# everybody stares: pairs of eyes pop around the words
def stare(k, f, s):
    t = s.at("everybody")
    spots = [(230,330,46),(760,300,56),(520,380,40),(190,1330,52),(540,1390,44),(850,1310,48),(860,520,30),(170,560,30)]
    for i,(x,y,r) in enumerate(spots):
        p = pop(f, t + i*2)
        pair(k, x, y, r*p, 540, 900)

# a T-shirt, big and plain
def shirt_shape(k, cx, cy, z, colour, neck):
    def R(x, y, w, h, turn=0, rnd=0):
        k.rect(cx+x*z, cy+y*z, w*z, h*z, colour, turn=turn, round=rnd*z)
    R(-280,-170, 260,170, turn=-32, rnd=20)
    R(280,-170, 260,170, turn=32, rnd=20)
    R(0, 40, 500, 640, rnd=30)
    if z > 0.05:
        k.circle(cx, cy-285*z, 95*z, neck)

def shirt(k, f, s):
    p = pop(f, s.at("had"), 12)
    if p: shirt_shape(k, 540, 1080, 0.95*p, CORAL, PEACH)

def shirtface(k, f, s):
    shirt_shape(k, 540, 920, 1.25, RED, PEACH)

def door(k, x, y, w, h, open_, frame, dark, leaf):
    k.rect(x, y, w+44, h+44, frame, round=14)
    k.rect(x, y, w, h, dark)
    lw = max(26, w*(1-0.78*open_))
    k.rect(x - w/2 + lw/2, y, lw, h, leaf)
    k.circle(x - w/2 + lw - min(36, lw/2), y+20, min(18, lw/3), GOLD)

def walkers(k, f, s):
    door(k, 760, 1305, 250, 440, min(1,max(0,(f-s.at("time,"))/14)), PLUM, "#5A2B55", CORAL)
    t = s.at("one")
    for i in range(3):
        start = t + i*14
        if f < start: continue
        u = min(1, (f-start)/40)
        x = 170 + u*(760-170)
        bob = abs(math.sin((f-start)*0.55))*18*(1 if u < 1 else 0)
        if u < 1:
            k.circle(x, 1240-bob, 46, PLUM)
            k.rect(x, 1350-bob, 92, 140, CORAL if i==0 else PLUM, round=40)

def inroom(k, f, s):
    for i,x in enumerate([190,420,660,890]):
        p = pop(f, s.at("room")+i*3)
        if p:
            k.circle(x, 1240, 80*p, PLUM)
            pair(k, x, 1230, 22*p, 540, 700)

def asking(k, f, s):
    for i,x in enumerate([250,540,830]):
        p = pop(f, s.t0+i*3)
        pair(k, x, 1280, 56*p, 540, 800, white="#FFFFFF")

def beam(k, x0, y0, x1, y1, w, colour, alpha, n=26):
    for i in range(n+1):
        u = i/n
        k.circle(x0+(x1-x0)*u, y0+(y1-y0)*u, 14 + w*u, colour, alpha)

def spot(k, f, s):
    p = pop(f, s.at("spotlight"), 12)
    if p:
        sway = math.sin((f-s.at("spotlight"))*0.09)*60
        beam(k, 540, 250, 540+sway, 1240, 270*p, GOLD, 0.06)
        k.rect(540, 240, 190, 90, CREAM, round=30)

def person(k, x, y, z, body, head):
    k.circle(x, y-75*z, 48*z, head)
    k.rect(x, y+35*z, 100*z, 130*z, body, round=45*z)

def middle(k, f, s):
    p = pop(f, s.at("middle"), 10)
    if p:
        k.circle(540, 1180, 250*p, GOLD, 0.22)
        k.ring(540, 1180, 250*p, 250*p, 10, GOLD)
        person(k, 540, 1190, 1.5*p, CORAL, CREAM)

def theirs(k, f, s):
    for i,x in enumerate([230,540,850]):
        p = pop(f, s.t0+i*3)
        if p: person(k, x, 1260, 1.0*p, "#7A4A72", CREAM)
    t = s.at("middle")
    u = min(1, max(0,(f-t)/14))
    # you jump into the middle circle of somebody else
    k.ring(540, 1250, 170, 170, 9, GOLD, part=u if u else 0.001)
    if u > 0:
        person(k, 540, 1260 - math.sin(u*math.pi)*90, 1.15*u, CORAL, CREAM)

HOLD = [(210,1150),(540,1270),(870,1150)]

def holding(k, f, s):
    p = pop(f, s.at("spotlight"), 10)
    for i,(x,y) in enumerate(HOLD):
        if p:
            sw = math.sin(f*0.12 + i*2)*110
            beam(k, x+30, y-20, x+30+sw, y-330, 90*p, GOLD, 0.08, 18)
        person(k, x, y+40, 1.0, "#7A4A72", CREAM)
        k.circle(x+40, y+40, 24, GOLD)

def selves(k, f, s):
    t = s.at("themselves")
    u = min(1, max(0,(f-t+6)/12))
    for i,(x,y) in enumerate(HOLD):
        # beams swing from the sky down onto their own head
        tx = x + math.sin(i*2+1.3)*130*(1-u)
        ty = (y-420)*(1-u) + (y-30)*u
        beam(k, x+120*u, y-260*u, tx, ty, 85, GOLD, 0.08, 18)
        person(k, x, y+40, 1.0, "#7A4A72", CREAM)
        pair(k, x, y-37, 15, x, y-200*(1-u)+200*u)

def stain(k, f, s):
    shirt_shape(k, 540, 1140, 0.72, "#FFFFFF", PEACH)
    p = pop(f, s.at("stain"), 8)
    if p:
        for x,y,r in [(590,1130,52),(630,1165,30),(555,1175,24),(665,1105,14)]:
            k.circle(x, y, r*p, "#8A4B22")

def wrong(k, f, s):
    p = pop(f, s.at("wrong"), 8)
    if not p: return
    k.rect(540, 1130, 620*p, 300*p, "#FFFFFF", round=80*p)
    k.rect(400, 1290, 90*p, 90*p, "#FFFFFF", turn=45)
    if p > 0.6:
        k.text("UHHH..." , 540, 1130, 130*min(1,p), RED)

def hair(k, f, s):
    x, y = 540, 1190
    p = pop(f, s.at("haircut"), 8)
    k.circle(x, y, 190, "#F2B184")
    pair(k, x, y-10, 30, x, y-300, white="#FFFFFF")
    k.ring(x, y+100, 60, 24, 12, PLUM, part=0.5)
    if p:
        # a crooked fringe
        for i,h in enumerate([150,95,190,70,140,60,110]):
            k.rect(x-156+i*52, y-205+h*p*0.3, 56, h*p*0.6, PLUM, turn=0)
        k.rect(x, y-190, 370, 70, PLUM, round=35)
        k.line(x+60, y-220, x+130, y-330, 20, PLUM)

def unseen(k, f, s):
    t = s.at("nobody")
    for i,(x,y) in enumerate([(250,1100),(540,1100),(830,1100),(250,1300),(540,1300),(830,1300)]):
        shut = f > t + i*3
        eye_y = y
        if shut:
            for dx in (-52, 52):
                k.line(x+dx-40, eye_y-8, x+dx, eye_y+14, 15, PLUM)
                k.line(x+dx, eye_y+14, x+dx+40, eye_y-8, 15, PLUM)
        else:
            pair(k, x, eye_y, 46, 540, 600, white="#FFFFFF")

def goin(k, f, s):
    o = min(1, max(0,(f-s.at("Walk"))/18))
    door(k, 540, 1140, 330, 560, o, GOLD, "#FFE7B0", CORAL)
    u = min(1, max(0,(f-s.at("in.")-2)/26))
    x = 190 + u*380
    bob = abs(math.sin(f*0.5))*16 if 0 < u < 1 else 0
    person(k, x, 1310-bob, 1.15, CORAL if u < 0.7 else PLUM, CREAM if u < 0.7 else PLUM)

# the same eyes as at the start, all shut now
def rest(k, f, s):
    for i,(x,y,r) in enumerate([(230,340,46),(760,310,56),(520,390,40),(190,1230,52),(540,1330,44),(850,1220,48)]):
        for dx in (-r*1.15, r*1.15):
            k.line(x+dx-r, y, x+dx, y+r*0.45, 14, CREAM)
            k.line(x+dx, y+r*0.45, x+dx+r, y, 14, CREAM)
