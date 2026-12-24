NAME = "slam_huge"
LINE = "one word slams in huge and the picture jolts: the hit of a sentence"
KEYS = {"jolt": ["punch", "shake"]}
ASK = '"jolt": "punch" for a proud hit, "shake" for a blow or a refusal.'
from _base import *
def draw(m, st):
    i = first_stress(st); return poster(m, st, big={"in": "slam"}, camera=[{"do": st["jolt"], "at": ref(m, i)}])
