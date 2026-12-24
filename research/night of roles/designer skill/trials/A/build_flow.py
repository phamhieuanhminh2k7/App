import json,os,sys
here=os.path.dirname(os.path.abspath(__file__))
R=lambda i,n,t,k:{"id":i,"name":n,"type":t,"kind":k,"gate":False}
res=[R("script","The script","variable","text"),R("voice","The voice","made","sound"),R("seconds","Seconds of the words","made","list"),
R("units","The text in numbered units","made","list"),R("card","The object's card","made","text"),R("plan","The plan","made","list"),
R("ladder","Values and true sizes","made","list")]
for a,b in [("words","words"),("object","the object"),("beside","neighbours"),("ride","rides and grounds"),("marks","marks")]:
    res+= [R("order_"+a,"Order: "+b,"made","list"),R("table_"+a,"Table: "+b,"made","list"),R("found_"+a,"Remarks: "+b,"made","list")]
res+=[R("faults","Faults found by code","made","list"),R("scene","The built film, frame by frame","made","list"),R("film","The film","made","video")]
END=' Check your answer against every rule before you give it. Answer only with the table, no other word.'
def tool(i,n,t,reads,gives,does): return {"id":i,"name":n,"kind":"tool","model":None,"tool":t,"exists":"unknown","does":does,"reads":reads,"steps":[{"works":[does],"gives":gives}],"instructions":"","crew":None}
def one(i,n,m,reads,gives,ins,fixed=None):
    a={"id":i,"name":n,"kind":"one","model":m,"tool":None,"reads":reads,"steps":[{"works":["Read your order","Fill the table","Check it against every rule"],"gives":gives}],"instructions":ins,"crew":None}
    if fixed:a["fixed"]=fixed
    return a
def crew(i,n,reads,gives,ins,jobs): return {"id":i,"name":n,"kind":"crew","model":"haiku","tool":None,"reads":reads,"steps":[{"works":["One helper for each part, side by side"],"gives":gives}],"instructions":ins,"crew":{"rule":"one subagent per part","jobs":jobs}}
A=[]
A.append(tool("voice_maker","Voice maker","voice",["script"],["voice","seconds"],"Has the script spoken by the voice service, or takes the user's recording; gives the second each word starts and ends."))
A.append(tool("unit_cutter","Unit cutter","cut_units",["script","seconds"],["units"],"Numbers every word; cuts at full stops, colons and pauses over 0.2 s; one line a unit: number, first word, last word, text, pause after."))
A.append(one("leader","Leader","opus",["units"],["card","plan"],
"""You plan ONE short film in which one drawn object acts out a spoken text. You have the look, the planning sheet and the catalogue of agents. You choose what each moment shows; others set sizes, places and seconds.
First read the whole text. Decide in this order: the one object; the one word on which the largest change happens; what from the start returns at the end; which moments get nothing but words.
Give the CARD, five lines: `object: <name on it, at most 2 words>` | `form: slab/vessel/crowd/strip/block` | `start: <value> <unit>` | `step: <times or plus> <value>` | `largest: <word number>`. Give `step: none` if nothing grows.
Then the PLAN, one line a call: `<agent name> <first word number> <last word number> <at most 6 words: what>`. More than one agent may share the same words. Word setter needs no line; it always works.
For a known thing beside the object write its name and real size with unit, for instance `<name> <size><unit>`; add `unsure` if you do not know it for certain. Do no arithmetic: write step numbers, not values.
Rules: every state an agent leaves must be one the next takes over. One Holder in the film. One return at least. No agent twice running unless the object is one step further. Nothing shown before its sentence.
If something the text needs is not in the catalogue write `missing: <what>` and plan the words alone there.
Check your plan against every rule before you give it. Answer only with the card, an empty line, and the plan.""",["LOOK.md","CATALOGUE.txt","SHEET.txt"]))
A.append(tool("order_splitter","Order splitter","split_plan",["units","card","plan"],["ladder","order_words","order_object","order_beside","order_ride","order_marks"],"Checks the plan (names, word numbers, states join); computes each step's value from the card; puts object and neighbours in one unit; marks a false size claim; writes one order per worker with the words of each moment and the moment before and after."))
A.append(one("word_setter","Word setter","haiku",["order_words"],["table_words"],
"""You decide how the spoken words stand on screen. One row for each moment of your order: `moment | lines | stress | home | place`.
lines: the words in order, `/` between lines, at most 4 words a line and 4 lines. Leave no word out, change none.
stress: the number of ONE word, or `none`. The verb that acts, the value or the thing; in a line that turns on not, only or still, that word. Never a joining word. At least one moment in three is `none`.
home: for each word that names the thing in the picture `<word number>=object` or `<word number>=neighbour`, else `line`. Your order says which things are there. A word with a home on a thing is not in lines.
place: `above`, `below` or `both`. `both` only if the moment has two halves. Keep the place of the moment before when its words go on.
A word may come onto its thing earlier than it is spoken only if your order says `early`."""+END))
A.append(one("object_worker","Object worker","haiku",["order_object","ladder"],["table_object"],
"""You lead the ONE object through the whole film. One row for each line of your order: `line | act | word | times | label | leaves`.
act: fold_over, split_stack, stretch, shrink, grow, tilt_to_edge, turn_back, squash_rebound, rock, flood, turn_up, still.
word: the number of the word ON which the act starts: the verb if there is one, else the value, else the first word. It may also be later than the line's first word.
times: 1 to 4, how often the act happens inside this line.
label: `name`, `value`, `step` or `none`. The label stays the same kind until the order changes it.
leaves: words_only, object_centre, object_line, object_small, object_left, object_and_neighbour, number_alone or flooded. It must be the state the next line takes over.
Two rows running may have the same act only if the step is higher. A line marked `hold` is always `still`, and nothing starts until the word after it."""+END))
A.append(crew("neighbour_worker","Neighbour worker",["order_beside","ladder"],["table_beside"],"One helper for each known thing that stands beside the object.",[{"name":"one neighbour","text":
"""You describe ONE known thing that will stand beside an object. One row: `line | shape | name | word | from | touching`.
shape: `bar` for tall things, `block` for boxes, `disc` for round bodies, `capsule` for long rounded things.
name: the thing's name exactly as spoken, at most 2 words.
word: the number of the word that names it; if your order says `early`, the first word of the comparison.
from: `side` or `below`. touching: `yes` if the words say as big as, else `no`.
Do not write a size. If your order marks the size `unsure`, end the row with `unsure`."""+END}]))
A.append(one("ride_worker","Ride worker","haiku",["order_ride","ladder"],["table_ride"],
"""You set the rides: the camera pulls back while the object grows. One row for each ride: `line | from step | to step | start word | arrive word | ground | border`.
from step and to step: copy them from your order.
start word: the first word of the sentence that jumps. arrive word: the last word before the comparison or the place is named; it may be the same as the start word.
ground: `blue`, `deep` or `night`, never one that lies before the ground of the row above. border: `flat`, `curved` or `none`.
If the sentence names a place, add `opens on <word number of the place>`."""+END))
A.append(crew("mark_worker","Mark worker",["order_marks"],["table_marks"],"One helper for each kind of mark that the order holds.",[
{"name":"word that acts","text":"""One spoken word becomes a body that touches the object. One row: `line | word | act | starts on | ends on`.
word: the number of the word that names who or what acts. act: `press`, `bend`, `fly_off`, `lean` or `drop`. Two acts may follow each other as two rows; the second starts later than the first.
starts on, ends on: word numbers. It may end later than its own moment, at the word that says what happened to it."""+END},
{"name":"running mark","text":"""A short mark runs through the picture. One row: `line | mark | way | starts on | ends on`.
mark: at most 3 signs, taken from what the object does at each step in your order. way: `left` or `right`. starts on: the word that names what never stops. ends on: the last word of the sentence."""+END},
{"name":"strike","text":"""Wrong answers are struck out. One row for each: `line | word | starts on`.
word: the number of the refused word, never the word not. starts on: the first word AFTER the refused one."""+END},
{"name":"divided ground","text":"""Lines divide the ground behind the words. One row for each round: `line | round | starts on`.
round: 1, 2, 3 ... at most 5. starts on: a word number, each later than the one before; the word for the principle has a round of its own."""+END}]))
for k,w,rules in [("words","word table","every word is there once in order; one stress a moment at most; no joining word stressed; a word that names a thing in the picture has its home on it"),
("object","object table","the act does what the sentence's verb says; it starts on that verb or value; the last act is one step further than the step named before it"),
("beside","neighbour table","the name is the spoken one; the shape fits the thing; the word number is the one that names it"),
("ride","ride table","the ride starts on the first word of its sentence; the ground never goes back; the place opens on its own word"),
("marks","mark table","the acting word is the one that acts in the sentence; the mark belongs to what the object does; only refused words are struck")]:
    A.append(one("review_"+k,"Reviewer: "+w,"haiku",["order_"+k,"table_"+k],["found_"+k],f"You check the {w} against its order. Rules: {rules}. For each broken rule one row: `line | rule in 3 words | what it should be`. Judge only these rules, not taste, not seconds, not sizes. If nothing is broken answer `clean`."+END))
tabs=["table_"+k for k in("words","object","beside","ride","marks")]; fnd=["found_"+k for k in("words","object","beside","ride","marks")]
A.append(tool("table_checker","Table checker","check_tables",["units","card","plan","ladder"]+tabs+fnd,["faults"],"The table checks of DESIGN.md over all tables together, the largest change and the hold included; adds the reviewers' rows; names the worker each fault belongs to."))
A.append(tool("builder","Builder","build_scene",["seconds","card","ladder","faults"]+tabs,["scene"],"Sends each fault once to its worker (one round), then computes every place, size, second, colour and handover and runs the frame checks. A row still wrong becomes the plain thing: the words alone, the object still."))
A.append(tool("filmer","Filmer","film",["scene","voice"],["film"],"Draws every frame with the pieces, joins the voice, gives a sheet of 6 stills."))
flow={"name":"One object acts it out","resources":res,"agents":A}
ids={r["id"] for r in res}; made=set()
for a in A:
    assert set(a["reads"])<=ids,a["id"]
    for r in a["reads"]: assert r=="script" or r in made,(a["id"],r)
    for s in a["steps"]:
        for g in s["gives"]: assert g in ids and g not in made; made.add(g)
assert made==ids-{"script"},ids-made
json.dump(flow,open(os.path.join(here,"flow.json"),"w",encoding="utf8"),indent=1,ensure_ascii=False)
print(len(A),"agents",len(res),"resources, wired")
import re
bad=r"\b(paper|sheet of|fold(s|ed|ing)?|moon|finger|hands?|building|earth|space|millimet\w+|seven|forty|thirty|twenty-three|tired|nothing,|everything|doubl\w+|tenth|layers|thousand|million)\b"
for f in("CATALOGUE.txt","SHEET.txt","LOOK.md","flow.json"):
    for n,l in enumerate(open(os.path.join(here,f),encoding="utf8"),1):
        m=re.findall(bad,l,re.I)
        for x in re.finditer(bad,l,re.I): print("LEAK?",f,n,x.group(0),"|",l[max(0,x.start()-30):x.end()+20].strip())
