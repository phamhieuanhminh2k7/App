import math
def draw(k, s, t, c):
    # night sky
    k.rect(0, 0, 1000, 1000, "ink", round=60)

    # moon rises as s goes from 0 to 1
    my = -180 - 140*s
    k.circle(300, my, 95, "paper")
    k.circle(340, my - 30, 85, "ink")

    # twinkling stars
    stars = [(-420,-400), (-250,-300), (-60,-420), (110,-290), (430,-110), (-440,-150), (170,-440)]
    for i, (x, y) in enumerate(stars):
        r = 9 + 5*math.sin(t*2 + i*1.7)
        k.circle(x, y, r, "paper")

    # sleeper in a hammock, swaying gently
    sway = 14*math.sin(t*1.3)
    k.line(-450, -190, -340 + sway, -60, 8, "paper")
    k.line(-20, -190, -130 + sway, -60, 8, "paper")
    k.circle(-310 + sway, -90, 48, "paper")
    k.poly([(-350+sway,-65), (-120+sway,-65), (-160+sway,-5), (-235+sway,15), (-310+sway,-5)], "second")

    # floating Z letters
    for i in range(3):
        p = (t*0.35 + i/3) % 1
        x = -270 + 140*p
        y = -160 - 200*p
        w = 18 + 25*p
        k.line(x-w, y-w, x+w, y-w, 10, "paper")
        k.line(x+w, y-w, x-w, y+w, 10, "paper")
        k.line(x-w, y+w, x+w, y+w, 10, "paper")

    # conveyor belt that keeps working
    k.rect(0, 300, 940, 100, "paper", round=50)
    for i in range(7):
        x = -405 + i*135
        k.circle(x, 300, 32, "ink")
        a = t*3
        k.line(x, 300, x + 28*math.cos(a), 300 + 28*math.sin(a), 8, "accent")

    # boxes travel along and get a check mark after the stamper
    for i in range(4):
        x = -390 + ((t*110 + i*220) % 880)
        done = x > 60
        k.rect(x, 195, 110, 110, "third" if done else "second", round=12)
        if done:
            k.line(x-28, 195, x-6, 218, 14, "paper")
            k.line(x-6, 218, x+32, 170, 14, "paper")

    # stamping arm
    press = max(0, math.sin(t*math.pi))
    y = 20 + 90*press*s
    k.rect(60, (y - 70)/2 - 0, 30, y + 70, "accent")
    k.rect(60, y + 20, 140, 50, "accent", round=14)
    k.rect(60, -80, 180, 40, "accent", round=20)

    # finished pile grows
    for i in range(5):
        a = max(0, min(1, s*5 - i))
        if a > 0:
            x = 190 + (i % 3)*100 if i < 3 else 240 + (i-3)*100
            yy = 450 if i < 3 else 385
            k.rect(x, yy, 90*a, 60*a, "third", round=10)
