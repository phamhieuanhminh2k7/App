NAME = "number_hero"
LINE = "a spoken number stands giant as digits, what it means stands under it"
KEYS = {"figure": "digits like 42 or 1,000 or 1/4", "number_word": "word number"}
ASK = '"number_word": the number of the word that is the number; "figure": that number written in digits. The number word must be the stress and stand alone on its line.'
from _base import *
def draw(m, st):
    st = alone(st, st["number_word"]); return poster(m, st, figure=(st["number_word"], st["figure"]))
