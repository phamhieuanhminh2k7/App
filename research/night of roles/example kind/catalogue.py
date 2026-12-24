# The catalogue: every scene piece as a small agent. ONE line each for the orchestrator. FIELDS = the fixed form of settings a worker fills.
# ground: "footage" (the speaker's room) or "page" (the light page). on = the number of the word on which a thing is seen to happen.
AGENTS = {
 "talk":           ("footage", "the speaker, the words one by one under or beside him; nothing else (code does it, costs nothing)", {}),
 "punch_in":       ("footage", "the same camera closer: the speaker bigger, words small; for a turn or a hard truth (code, costs nothing)", {}),
 "word_behind":    ("footage", "one giant word stands BEHIND the speaker; for the one word the sentence shouts", {"word": "str"}),
 "big_word":       ("page", "the light page with one huge serif word and the small words round it; for a named idea that has no thing", {}),
 "words_beside":   ("footage", "the words stacked beside his head, the carrying word slanted; for a thought worth reading", {}),
 "face_brackets":  ("footage", "four corner brackets snap round his face with a short label; for 'me' being looked at, singled out", {"label": "str", "on": "w"}),
 "pop_tags":       ("footage", "1 to 3 small white tags pop up round his head; for short answers, choices, questions", {"tags": "list:text,on:1:3"}),
 "counting_card":  ("footage", "a card beside his face with one number that counts from A to B, red bar when it falls; for money, days, pages, a thing that grows or runs out", {"label": "str", "from": "num", "to": "num", "unit": "str", "on": "w"}),
 "tick_list":      ("page", "a list whose boxes tick one by one as said; for 2 to 6 jobs, questions or steps", {"items": "list:text,on:2:6"}),
 "name_badges":    ("page", "1 or 2 hanging name badges flip in with a role on each; for who somebody is", {"roles": "list:text,on:1:2"}),
 "flow_drawing":   ("page", "three round nodes joined by one blue line build A then B then C; for how something passes on", {"nodes": "list:label,on,obj:3:3"}),
 "head_labels":    ("footage", "3 to 8 labels joined to his head by drawn curves; for everything that runs through one person", {"labels": "list:text,on:3:8"}),
 "speaker_page":   ("page", "the speaker cut out, black and white, on the light page, a giant blue word behind his head; for what he IS", {"word": "str"}),
 "speaker_crowd":  ("footage", "blue copies of the speaker crowd in behind him; for many of himself, unlimited people", {"count": "num"}),
 "speaker_army":   ("footage", "rows of grey figures (or things) stand behind him with a giant number; for a large team or amount behind him", {"obj": "obj", "number": "str", "on": "w"}),
 "one_object":     ("page", "one grey clay object stands on the page under or beside one huge word, and does one act; for ONE named thing", {"obj": "obj", "act": "act", "on": "w"}),
 "object_row":     ("page", "2 to 5 of one grey object in a row with a huge number; for a counted group", {"obj": "obj", "count": "num", "number": "str", "on": "w"}),
 "giant_tiny":     ("page", "one huge object beside tiny ones, with a giant number; for too much against too little", {"big_obj": "obj", "small_obj": "obj", "number": "str", "on": "w"}),
 "shape_of_many":  ("page", "many tiny grey figures form one shape (infinity, arrow up, question mark, circle); for endless, everyone, again and again", {"shape": "shape", "on": "w"}),
 "tangle_arrow":   ("page", "a tangled scribble draws itself, then pulls out into one straight blue arrow to a word; for confusion becoming clear", {"word": "str", "on": "w"}),
 "phone_playing":  ("page", "a phone with the speaker playing in it, a word on each side; for the viewer, a call, a screen", {"left_word": "str", "right_word": "str", "on": "w"}),
 "still_place":    ("footage", "a dim place full of one object fills the screen, words on top; for where the work happens, or an empty place", {"obj": "obj"}),
}
OBJECTS = {"standing-man": "one man", "standing-woman": "one woman", "group-of-three": "three people", "crowd": "a crowd", "army-in-rows": "many people in rows",
           "infinity-of-people": "infinity sign of people", "office-tower": "a tall office tower", "pile-of-paper": "a high pile of paper", "name-badge": "a name badge",
           "phone-blank-screen": "a phone", "desk-with-computer": "a desk with computer and chair", "coin-stacks": "stacks of coins", "light-bulb": "a light bulb"}
TRANSITIONS = {"cut": "hard cut", "flash": "a white block flashes", "blur": "the new picture comes out of blur", "whip": "the old picture flies out left, the new one flies in from the right"}
PLACES = ("top", "left", "right", "bottom")
ACTS = ("none", "fall", "rise", "grow", "shake", "shrink")
SHAPES = ("infinity", "arrow", "question", "circle")
def one_liners(): return "\n".join(f"- {k} [{g}]: {line}" for k, (g, line, f) in AGENTS.items())
