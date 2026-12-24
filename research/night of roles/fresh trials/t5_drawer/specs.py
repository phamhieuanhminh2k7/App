# the six pieces of job.txt. A = example inputs shown to the drawer, B = unseen inputs (mine).
# kind "recipe" in the copied checker = "every input value except unit must be written whole"
ALL = {}; GROUP = {}
def P(group, id, what, states, moves, a, b, needs):
    ALL[id] = {"kind": "recipe", "id": id, "what": what, "states": states, "moves": moves, "A": a, "B": b, "needs": needs}; GROUP.setdefault(group, []).append(id)
KINDS = ["object", "graphic"]
def of(k): return [ALL[i] for i in GROUP[k]]
P("object", "diver", "a diver seen from the side with tank, mask and fins", [
 ("edge", "the diver standing on the boat edge"), ("swim", "swimming level under water"), ("hang", "upright, hanging still with a small ring of bubbles"), ("ok", "at the surface, one arm up in an OK sign")],
 "fins beat, bubbles rise", {"name": "Mia"}, {"name": "Bartholomew Okonkwo-Lindqvist"}, "p.name = the diver's name, shown with the diver")
P("object", "tank", "an air tank with its pressure gauge", [
 ("full", "the tank full, the gauge needle high, the full number in the gauge"), ("half", "the tank half full, the needle in the middle"), ("reserve", "reserve: the lower part and the needle in the warning colour with a label")],
 "the level falls, the needle turns", {"full": 200, "half": 100, "reserve": 50, "unit": "bar"}, {"full": 3000, "half": 1500, "reserve": 700, "unit": "psi"},
 "p.full, p.half, p.reserve = the pressure readings (numbers) of the three states, p.unit = their unit")
P("graphic", "depthchart", "a chart of the dive's depth over time", [
 ("axes", "empty axes with the surface line"), ("down", "the line goes down to the bottom depth, labelled with that depth"), ("stop", "it runs flat and then climbs to the stop, labelled with the stop's minutes"), ("surfaced", "it reaches the surface, the stop marked with a tick")],
 "the line draws itself", {"bottom": 18, "stop": 5, "minutes": 3, "unit": "m"}, {"bottom": 130, "stop": 15, "minutes": 12, "unit": "ft"},
 "p.bottom = bottom depth, p.stop = depth of the stop, p.minutes = minutes spent at the stop, p.unit = unit of depth")
P("graphic", "reefmap", "a top view of a reef with the boat and three named places", [
 ("reef", "the boat (with its name) and the reef only"), ("places", "the three places appear with their names"), ("route", "a dotted route goes from the boat through the places"), ("back", "the route returns to the boat, which is ringed")],
 "the route grows", {"places": ["Coral wall", "Turtle rock", "Sand flat"], "boat": "Blue Heron"}, {"places": ["The Cathedral of Soft Corals", "Shipwreck of the Margarethe", "Nudibranch Garden"], "boat": "Second Wind of Zanzibar"},
 "p.places = the three place names, p.boat = the boat's name")
P("object", "divecomputer", "a wrist dive computer with a screen", [
 ("zero", "the screen shows depth 0 and time 0"), ("counting", "depth and time counted up to the depth and minutes of the dive"), ("safety", "a safety stop screen: the stop label and a countdown bar"), ("done", "a tick and the word done")],
 "digits change, the bar drains", {"depth": 18, "minutes": 34, "stop": "safety stop"}, {"depth": 132, "minutes": 118, "stop": "deep decompression stop"},
 "p.depth = depth of the dive, p.minutes = its minutes, p.stop = the label of the stop screen")
P("graphic", "rulecard", "a card with three hand signals and their meanings", [
 ("blank", "a blank card with its title"), ("one", "the first hand signal (a drawn hand) and its word"), ("two", "two signals with their words"), ("three", "all three, the second highlighted")],
 "rows slide in", {"title": "Signals", "words": ["OK", "Up", "Look"]}, {"title": "Signals every buddy pair must know", "words": ["Low on air", "Go back to the boat", "Everything is fine"]},
 "p.title = the card's title, p.words = the three meanings, in the order of the signals")
