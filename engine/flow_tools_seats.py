# The tools of a workflow split by kind of work (engine/seats.py): every workflow made on the project's page since 29 December 2026 stands on them. Loaded by the last lines of engine/flow_tools.py.
import seats as Z
from flow_tools import tool, CHECKS, BEFORE, VIEWS
RUNS_CODE = True                                                               # the pieces of a kit are code an agent wrote: run in a browser's closed room, without the net
first = lambda out: next((v["text"] if isinstance(v, dict) else v for v in out.values() if v), "")
@tool("seat_watch", "One agent watches the recording piece by piece and writes down what happens at which second", analysis=True)
def seat_watch(job, maker): return Z.watch(job, maker)
@tool("seat_voice", "The voice service speaks the script in one take, and every word gets its second")
def seat_voice(job, maker): return Z.voice(job, maker)
@tool("seat_cut", "Cuts the recording exactly as the Allocator planned it")
def seat_cut(job, maker): return Z.cut(job, maker)
@tool("seat_person", "Cuts the person out of the picture, so that things can stand behind him")
def seat_person(job, maker): return Z.person(job, maker)
@tool("seat_lay", "The agent chooses finished pieces from the kit and fills them; code lays them, runs the page and measures where everything stands", notes=True, faults=True)
def seat_lay(job, maker): return Z.lay(job, maker)
@tool("seat_film", "Films every picture and lays voice, music and sounds: the finished video")
def seat_film(job, maker): return Z.film(job, maker)
@tool("seat_find", "Looks on the internet for what the project does not have; a second model looks at each file; code brings it into the materials and lays it")
def seat_find(job, maker): import finds; return finds.find(job, maker)
BEFORE["seat_script"] = Z.script_told; BEFORE["seat_slots"] = Z.plan_told; BEFORE["seat_fit"] = Z.fit
CHECKS["seat_script"] = lambda job, out: Z.script_faults(job, first(out))
CHECKS["seat_slots"] = lambda job, out: Z.plan_faults(job, first({g: v for g, v in out.items() if g == "slots"} or out))
VIEWS["seat_slots"] = Z.slots_view; VIEWS["seat_log"] = Z.log_view; VIEWS["seat_found"] = Z.found_view
