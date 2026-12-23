# python strip.py folder/name: the fast places, drawn from the score before filming -> name1.png ...
import os, sys
sys.path.insert(0, os.path.join("..", "..", "tool")); import kinetic as K
F = K.Film("score.json"); P = [[(26, 2, 20), (112, 2, 20), (180, 2, 20), (232, 3, 10)], [(366, 3, 20), (426, 2, 20), (458, 4, 10), (504, 1, 10), (522, 2, 10), (558, 2, 10)], [(576, 3, 20), (628, 2, 10), (652, 2, 10), (714, 3, 20), (786, 4, 20)], [(876, 3, 20), (954, 3, 20), (1070, 2, 10), (1146, 1, 10), (1232, 3, 20), (1310, 5, 20)]]
for j, p in enumerate(P): K.sheet([(F.picture(f, .2), f) for a, e, c in p for f in range(a, a + e * c, e)], 10, f"{sys.argv[1]}{j + 1}.png", 180)
