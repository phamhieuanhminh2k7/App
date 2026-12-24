import board as B
def L(i, s, e, t, sh): return {"id": i, "start": s, "end": e, "text": t, "shows": sh}
words = {"lines": [L("L1", 0, 3.6, "Here is a right triangle three four five", ["tri", "right_angle", "label_a", "label_b", "label_c"]),
 L("L2", 3.8, 7.4, "Three by three makes nine little squares", ["sq_a", "cells_a", "num_9"]),
 L("L3", 7.6, 11.4, "Four by four makes sixteen little squares", ["sq_b", "cells_b", "num_16"]),
 L("L4", 11.6, 15.4, "The long side holds exactly twenty-five squares", ["sq_c", "cells_c", "num_25"]),
 L("L5", 15.6, 19.4, "So a squared plus b squared is c squared", ["eq_numbers", "eq_letters"])]}
def R(i, l, at, d, w=None): return {"item": i, "line": l, "at": at, "word": w, "dur": d}
draw = {"rows": [R("tri","L1",0,1), R("right_angle","L1",1,.3), R("label_a","L1",1.4,.4), R("label_b","L1",1.9,.4), R("label_c","L1",2.4,.4),
 R("sq_a","L2",3.8,.6), R("cells_a","L2",4.4,.6), R("num_9","L2",None,.4,"nine"),
 R("sq_b","L3",7.6,.6), R("cells_b","L3",8.2,.6), R("num_16","L3",None,.4,"sixteen"),
 R("sq_c","L4",11.6,.8), R("cells_c","L4",12.4,1), R("num_25","L4",None,.4,"twenty-five"),
 R("eq_numbers","L5",15.6,1), R("eq_letters","L5",17,1)]}
accent = {"rows": [{"line":"L3","word":"squares","item":"cells_b","effect":"fill","dur":.5},{"line":"L4","word":"squares","item":"cells_c","effect":"fill","dur":.5},{"line":"L5","word":"c","item":"label_c","effect":"glow","dur":.6}]}
print("good:", B.check_words(words), B.check_draw(draw, words), B.check_accent(accent, words, draw), B.check_picture(words, draw, accent))
print("empty:", len(B.check_words({})), len(B.check_draw({}, words)), len(B.check_accent({}, words, draw)), len(B.check_picture(words, {"rows": []}, {"rows": []})))
