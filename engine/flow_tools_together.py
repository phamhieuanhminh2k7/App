# The code step at the end of every workflow (engine/together.py): it puts the changes of all agents into one video. Loaded by the last lines of engine/flow_tools.py.
import together
from flow_tools import tool
@tool("film_together", "Code puts the changes of all agents together, with voice, music and sounds: the whole video")
def film_together(job, maker): return together.film(job, maker)
