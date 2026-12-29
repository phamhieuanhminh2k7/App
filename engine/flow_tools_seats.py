# The tools of a workflow split by kind of work (engine/seats.py): every workflow made on the project's page since 29 December 2026 stands on them. Loaded by the last lines of engine/flow_tools.py.
import seats as Z
from flow_tools import tool, CHECKS, BEFORE, THEN, VIEWS, SEEN
RUNS_CODE = True                                                               # the pieces of a kit are code an agent wrote: run in a browser's closed room, without the net
first = lambda out: next((v["text"] if isinstance(v, dict) else v for v in out.values() if v), "")
@tool("seat_watch", "One agent watches the recording piece by piece and writes down what happens at which second", analysis=True)
def seat_watch(job, maker): return Z.watch(job, maker)
@tool("seat_voice", "Google's voice model speaks the instruction, and every word gets its second")
def seat_voice(job, maker): return Z.voice(job, maker)
@tool("seat_lay", "The agent chooses finished pieces from the kit and fills them; code lays them, runs the page, measures where everything stands and films the video with this change", notes=True, faults=True)
def seat_lay(job, maker): return Z.lay(job, maker)
@tool("seat_film", "Films every picture and lays voice, music and sounds: the whole video")
def seat_film(job, maker): return Z.film(job, maker)
# a project exported before 29 December 2026, evening, still names these two: it comes in, and when he trusts it its workflow follows the seats of today (flow_maker.renew)
@tool("seat_find", "The Finder as it stood until 29 December 2026")
def seat_find(job, maker): from flow import Broke; raise Broke("this workflow is from before the Finder was changed. Start the app again, then it follows", True)
VIEWS["seat_found"] = lambda t: t
BEFORE["seat_script"] = Z.script_told; BEFORE["seat_story"] = Z.story_told; BEFORE["seat_plan"] = Z.plan_told; BEFORE["seat_fit"] = Z.fit
CHECKS["seat_script"] = lambda job, out: Z.script_faults(job, first(out))
CHECKS["seat_story"] = Z.story_faults
CHECKS["seat_plan"] = lambda job, out: Z.plan_faults(job, first(out))
# what only code can do with an answer: the approved words into the voice's instruction, stills; the cut; the feedback into the chat
THEN["seat_story"] = Z.story_done; THEN["seat_plan"] = Z.planned; THEN["seat_final"] = lambda job, out, maker: {**out, "tell": out["final"]["text"]} if out.get("final") and out["final"]["text"].strip() else out      # he reads it in the chat, without looking for it
SEEN["seat_film"] = Z.film_seen; SEEN["seat_reference"] = Z.reference_seen
VIEWS["seat_plan"] = Z.plan_view; VIEWS["seat_story"] = Z.story_view; VIEWS["seat_log"] = Z.log_view
