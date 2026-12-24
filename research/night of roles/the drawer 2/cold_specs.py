# THE FIFTH KIND, never used before: a recipe told in steps. Six pieces. A = shown to the drawer, B = never shown.
import specs
C = {}
def P(id, what, states, moves, a, b, needs):
    C[id] = {"kind": "recipe", "id": id, "what": what, "states": states, "moves": moves, "A": a, "B": b, "needs": needs}
P("shopping", "the list of ingredients on a sheet of paper", [("blank", "an empty sheet with its title"), ("listed", "every ingredient written with its amount, one a line"), ("ticked", "a tick beside every line"), ("ready", "the sheet shrinks up and a row of small ingredient jars stands under it")],
  "lines appear one after another, ticks draw, jars slide in", {"title": "Banana bread", "items": [["bananas", "3 ripe"], ["eggs", "2"], ["sugar", "1 cup"], ["butter", "100 g"], ["flour", "2 cups"]]},
  {"title": "Grandmother's cardamom buns", "items": [["wholemeal flour", "600 g"], ["lukewarm milk", "3 1/2 dl"], ["butter", "150 g"], ["ground cardamom", "2 teaspoons"], ["sugar", "1 dl"], ["fresh yeast", "50 g"], ["egg", "1"]]}, "p.title = the recipe's name, p.items = [[ingredient, amount], ...] (3 to 8)")
P("bowl", "one mixing bowl seen from the side, cut open so its inside shows: the story's carried thing", [("empty", "an empty bowl"), ("mashed", "a lumpy yellow mash in the bottom, a fork in it"), ("wet", "eggs and liquid added, the bowl half full"), ("batter", "flour folded in: a thick smooth batter, nearly full, a spoon in it"), ("pouring", "the bowl tipped, batter pouring out in a stream")],
  "the level rises, the fork and spoon stir, the bowl tips and pours", {"label": "one bowl"}, {"label": "the big blue bowl"}, "p.label = a short label under the bowl")
P("steps", "a vertical rail of the recipe's steps with a numbered dot each", [("list", "every step with its number, none lit"), ("first", "the first step lit, the others quiet"), ("middle", "the steps up to the middle ticked, the middle one lit"), ("done", "every step ticked")],
  "the light travels down the rail, ticks draw", {"steps": ["Mash", "Mix", "Fold", "Pour", "Bake"]}, {"steps": ["Warm the milk", "Knead the dough", "Let it rise", "Roll and fill", "Twist into knots", "Rise again", "Bake"]}, "p.steps = [step name, ...] (3 to 8)")
P("oven", "a kitchen oven with a window, a temperature and a timer", [("open", "the door open, the oven empty, the temperature set"), ("loaded", "a tin slid inside, the door closed"), ("baking", "orange glow inside, the timer counting down"), ("done", "the timer at 0, a ringing bell, steam")],
  "the door swings, the tin slides in, the glow pulses, the timer counts from the minutes to 0", {"degrees": 180, "minutes": 55, "unit": "C"}, {"degrees": 425, "minutes": 12, "unit": "F"}, "p.degrees, p.unit (C or F), p.minutes = the baking time, the timer shows it")
P("loaf", "one loaf in its tin, later out of it", [("raw", "a tin filled with pale raw batter"), ("risen", "the same loaf risen high and golden over the tin"), ("cooling", "out of the tin on a wire rack, steam rising"), ("sliced", "two slices cut and leaning beside the loaf, the inside seen")],
  "it rises and browns, lifts out of the tin, steam drifts, the knife cuts", {"label": "cool it first"}, {"label": "wait ten minutes before cutting"}, "p.label = a short line under it")
P("card", "the recipe card at the end", [("blank", "an empty card"), ("named", "the recipe's name large on it"), ("facts", "how many it serves and how long it takes, written under the name"), ("stamped", "a round stamp pressed on a corner with the word from p.stamp")],
  "the card drops in, words write, the stamp hits", {"title": "Banana bread", "serves": "serves 8", "time": "1 h 10 min", "stamp": "EASY"}, {"title": "Grandmother's cardamom buns", "serves": "makes 24 buns", "time": "3 h 30 min", "stamp": "SUNDAY"}, "p.title, p.serves, p.time, p.stamp = texts")
specs.ALL.update(C)
def of(): return list(C.values())
