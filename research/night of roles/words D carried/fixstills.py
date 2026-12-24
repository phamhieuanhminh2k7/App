# the three fixes side by side as stills (no film)
import sys, os
HERE = os.path.dirname(os.path.relpath(__file__)) or "."
sys.path.insert(0, HERE); import flow, kin, stage, safe
with safe.heavy("words D: fix stills"):
    P = []
    for run, name, T in (("y1", "as made", [0.8, 9.5, 20.6, 22.0, 23.2, 25.0]), ("fix_blue", "blue", [0.8, 9.5, 20.6, 22.0, 23.2, 25.0]), ("fix_slow", "slower", [0.8, 9.5, 20.6, 22.0, 23.2, 25.0]), ("fix_drop", "dropped", [0.8, 3.0, 4.5, 9.5, 20.6, 25.0])):
        stage._T.clear(); F = kin.Film(f"{HERE}/runs/{run}/score.json")
        P += [(F.picture(round(v * 30), .3, blur=False), f"{name} {v:g}") for v in T]
    kin.sheet(P, 6, f"{HERE}/fixes.png", 216)
