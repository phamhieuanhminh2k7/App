# THE TWELVE PIECES, three each of four unlike kinds. A = the inputs the drawer is shown. B = inputs it NEVER sees (does it really take them?).
ALL = {}
def P(kind, id, what, states, moves, a, b, needs):
    ALL[id] = {"kind": kind, "id": id, "what": what, "states": states, "moves": moves, "A": a, "B": b, "needs": needs}
ON = "p.label = a short label shown with the thing"
# 1. a carried thing with five states
P("carried", "candle", "one candle on a small dish, the story's carried thing", [
 ("new", "a tall new candle, not lit"), ("lit", "the same candle, tall, with a flame and a glow"), ("half", "lit, half as tall, wax drips down its sides"),
 ("stub", "a short stub in a wide pool of wax, a small flame"), ("out", "the stub, flame gone, a curl of smoke rising")], "height shrinks, wax pools, flame flickers, smoke rises",
 {"label": "night 3"}, {"label": "the 41st winter"}, ON)
P("carried", "bridge", "one bridge over a river gap between two banks, the story's carried thing", [
 ("gap", "two banks, water between them, nothing across"), ("pillar", "one stone pillar stands in the water"), ("pillars", "three pillars stand in the water"),
 ("deck", "a road deck lies on the pillars from bank to bank"), ("truck", "a truck drives on the finished deck and stands near the middle")], "pillars rise from the water, the deck slides out, the truck rolls in",
 {"label": "1932"}, {"label": "two years late"}, ON)
P("carried", "piggy", "one piggy bank, the story's carried thing", [
 ("empty", "a piggy bank with a coin slot, a window in its side shows it is empty"), ("coins", "coins drop into the slot, a few lie inside"),
 ("half", "the window shows it half full of coins"), ("full", "stuffed full to the top, the pig bulges"), ("broken", "cracked open, coins spilled around it on the floor")], "coins fall, the level rises, it swells, it cracks and coins roll out",
 {"label": "$10"}, {"label": "$4,500,000"}, ON)
# 2. a chart piece that takes numbers
P("chart", "bars", "an upright bar chart of the given items", [
 ("axis", "the floor line and the names of the items, no bars yet"), ("grown", "one bar per item, heights in true proportion, its value above it"),
 ("biggest", "the biggest bar in the accent colour"), ("alone", "the other bars fade back and the biggest one's value is written large")], "bars grow up, values count up, the others dim",
 {"items": [["Rent", 1200], ["Food", 450], ["Car", 300], ["Fun", 150]], "unit": "$"},
 {"items": [["Grandparents", 3], ["Dogs", 41000], ["Fish", 12], ["Parrots", 9000], ["Cats", 26000], ["Mice", 800]], "unit": ""}, "p.items = [[name, value], ...] (2 to 7 of them, any sizes), p.unit = a prefix for values")
P("chart", "ring", "a thick ring that shows one share of a whole", [
 ("empty", "an empty pale ring, the label under it"), ("filled", "the ring filled to the share, the percent counting up in its middle"),
 ("apart", "the filled slice pulls a little out of the ring"), ("beside", "the ring small at the left, the percent very large at the right, the label under the percent")], "the arc sweeps, the number counts, the slice pulls out, the ring shrinks aside",
 {"percent": 62, "label": "goes to rent"}, {"percent": 4, "label": "of the day spent outdoors by a city office worker"}, "p.percent = 0..100, p.label = what the share is of")
P("chart", "line", "a line chart over years", [
 ("axes", "two axes with the first and last year written"), ("half", "the line drawn over the first half of the years"),
 ("full", "the line drawn to the last year"), ("marked", "a big dot on the last point with its value written beside it")], "the line draws itself left to right, the dot lands",
 {"points": [[2000, 12], [2004, 15], [2008, 22], [2012, 21], [2016, 34], [2020, 48]], "unit": ""},
 {"points": [[1901, 9800000], [1915, 9100000], [1929, 9400000], [1943, 6000000], [1957, 5200000], [1971, 3900000], [1985, 2100000], [1999, 1900000], [2013, 700000]], "unit": ""}, "p.points = [[year, value], ...] (3 to 12), p.unit = a prefix for values")
# 3. a figure that walks and acts
FIG = "p.name = the person's name, written on a small tag over the head; report().anchors.feet = [x, y] of the point between the feet"
P("figure", "courier", "one courier (cap, shirt, trousers) who brings a parcel to a door", [
 ("walking", "walks in from the left carrying a parcel, mid step"), ("door", "stands at the door at the right, parcel in both arms"), ("down", "bends and the parcel is on the ground by the door"),
 ("knock", "stands upright, one fist on the door, small knock marks"), ("leaving", "walks away to the left without the parcel, the parcel still at the door")], "legs step, arms carry, the body bends, the fist knocks",
 {"name": "Sam"}, {"name": "Alexandrina"}, FIG)
P("figure", "cook", "one cook (tall hat, apron) who fetches an ingredient from a shelf and adds it to a pot on a stove", [
 ("stirring", "stands at the pot at the left, stirring with a spoon"), ("going", "walks right toward a shelf with jars"), ("taking", "reaches up and takes the jar with the label off the shelf"),
 ("back", "walks back to the pot holding the jar"), ("adding", "tips the jar over the pot, grains fall, steam rises")], "legs step, arm stirs, arm reaches, jar tips, steam rises",
 {"name": "Ana", "label": "salt"}, {"name": "Bartholomew", "label": "cardamom"}, FIG + "; p.label = what is in the jar, written on the jar")
P("figure", "student", "one student who comes to a desk with a book, reads, dozes and has an idea", [
 ("coming", "walks in from the left holding a book"), ("sitting", "sits on a chair at a desk with a lamp"), ("reading", "sits bent over the open book"),
 ("asleep", "head down on the desk on folded arms, small z letters"), ("idea", "sits up straight, eyes open, a lit bulb over the head")], "legs step, the body sits, the head drops and lifts, the bulb pops",
 {"name": "Mira"}, {"name": "Konstantin"}, FIG)
# 4. a map piece with places
MAP = "p.places = [[name, x, y, ...], ...] with x, y from 0 to 1 inside the map (0,0 = top left); report().anchors = {name: [x, y] in frame px} for every place, at the point where it is drawn"
P("map", "route", "a map of land and water with places and a route through them in the given order", [
 ("land", "the land with a dot at every place, no names"), ("named", "every dot has its name beside it"),
 ("route", "a thick line runs through the places in the given order"), ("arrived", "a small truck stands at the last place")], "names appear, the line draws itself, the truck drives along it",
 {"places": [["Port", .15, .75], ["Mill", .35, .45], ["Ford", .62, .55], ["Town", .8, .2]]},
 {"places": [["Johannesburg", .82, .15], ["Bloemfontein", .5, .5], ["Cape Town", .1, .9]]}, MAP)
P("map", "sides", "a map of regions, one region around each place, each region belonging to side 0 or side 1", [
 ("plain", "all regions pale, a name in each"), ("first", "the regions of side 0 take the accent colour"),
 ("both", "the regions of side 1 take the second colour"), ("counted", "a large count for each side appears above the map")], "colour spreads over the regions, numbers count",
 {"places": [["North", .5, .12, 0], ["West", .15, .5, 0], ["East", .84, .45, 1], ["Center", .5, .5, 1], ["South", .45, .86, 0]], "sideNames": ["Blue Party", "Red Party"]},
 {"places": [["Aster", .12, .15, 1], ["Borough", .55, .1, 1], ["Cold Harbour", .86, .3, 0], ["Dunmore", .3, .55, 1], ["Eastleigh", .7, .65, 0], ["Fenwick", .2, .88, 1], ["Greystone", .8, .9, 1]], "sideNames": ["Yes", "No"]},
 "p.places = [[name, x, y, side], ...] (side 0 or 1; x, y from 0 to 1), p.sideNames = [name of side 0, name of side 1]; report().anchors = {name: [x, y] frame px}")
P("map", "zoom", "a map with places; the view goes to one of them", [
 ("whole", "the whole land with every place as a named dot"), ("pin", "a pin drops on the focus place"),
 ("near", "the view has zoomed in so the focus place is in the middle and large"), ("distance", "a dashed line from the focus to the second place with the distance written on it")], "the pin drops, the view zooms, the dashed line draws",
 {"places": [["Home", .25, .65], ["School", .6, .35], ["Lake", .8, .75]], "focus": "Home", "other": "School", "distance": "4 km"},
 {"places": [["Observatory", .85, .1], ["Lighthouse", .12, .2], ["Old Mill", .5, .5], ["Station", .2, .85], ["Quarry", .9, .85]], "focus": "Quarry", "other": "Lighthouse", "distance": "1,240 km"},
 "p.places = [[name, x, y], ...], p.focus and p.other = names of places, p.distance = text; report().anchors = {name: [x, y] frame px, where each is now drawn}")
KINDS = ["carried", "chart", "figure", "map"]
def of(kind): return [p for p in ALL.values() if p["kind"] == kind]
