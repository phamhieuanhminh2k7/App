# The general code tools of a film made of layers (28 December 2026): every workflow made on the page where a finished video is taken apart stands on them. What they do: engine/layered.py. Loaded by the last lines of engine/flow_tools.py.
# "says": what the one who designs a workflow is told about a tool (engine/flow_maker.py, its catalogue); a tool without it is not offered there.
import layered as Y
from flow_tools import tool, TOOLS, CHECKS, BEFORE
RUNS_CODE = True                                                               # the layers are code an agent wrote: run in a browser's closed room, without the net
def says(i, reads, gives, text): TOOLS[i]["says"] = {"reads": reads, "gives": gives, "text": text}
@tool("film_read", "Reads the given footage: every picture, every spoken word with its second, where the faces are; and the other pictures and clips that were given")
def film_read(job, maker): return Y.read(job, maker)
says("film_read", "the footage (a given video), and, when there are any, a given list of further pictures and clips", "one text: the footage read", "Needed first whenever the person gives footage. The words, faces and stills in it reach every agent that reads what it gives.")
@tool("film_voice", "The voice service speaks the script in one take, and every word gets its second: a film with a narrator and no footage")
def film_voice(job, maker): return Y.voice(job, maker)
says("film_voice", "the script (a text; its first lines may be 'Voice: Puck' and 'Style: how it is spoken'), and a given list of pictures and clips", "one text: the voice, word by word", "Needed first when a narrator nobody sees speaks and no footage is given. Costs voice credits.")
@tool("film_cut", "Cuts the footage to the passages an agent chose; the words move along")
def film_cut(job, maker): return Y.cut(job, maker)
says("film_cut", "the footage read, and the passages an agent chose (does: choose)", "one text: the footage cut", "When the finished video uses only parts of what was filmed. Every agent after it reads this instead of the footage read.")
@tool("film_person", "Cuts the person out of the footage, picture by picture, so that things can stand behind him")
def film_person(job, maker): return Y.person(job, maker)
says("film_person", "the footage read, or the footage cut", "one text: the person cut out", "Only when something stands behind the person or he stands on another ground. About a third of a second for each picture of the film. Agents that place the person, or things behind him, read what it gives.")
@tool("film_layer", "One agent makes one thing the viewer sees, as a layer over the whole film; code runs it, measures it and writes down where it stands", notes=True, faults=True)
def film_layer(job, maker): return Y.layer(job, maker)
@tool("film_join", "All layers together: stills of every moment, and what code found")
def film_join(job, maker): return Y.join(job, maker)
says("film_join", "the assignments, and the change log of every agent that makes a layer", "one list: the stills", "Always, before the reviewer.")
@tool("film_make", "Films every picture and lays the sound under it: the finished video")
def film_make(job, maker): return Y.film(job, maker)
says("film_make", "what the reviewer says, the stills, and the chosen sounds when an agent chooses any", "one video: the finished film; if wanted one list (a picture a second)", "Always the last.")
BEFORE["film_called"] = Y.called; BEFORE["film_sounds"] = Y.sounds_told
def first(job, out): return next((v["text"] if isinstance(v, dict) else v for v in out.values() if v), "")
CHECKS["film_plan"] = lambda job, out: Y.plan_faults(job, first(job, out))
CHECKS["film_passages"] = lambda job, out: Y.cut_faults(job, first(job, out))
CHECKS["film_sounds"] = lambda job, out: Y.sound_faults(job, first(job, out))
