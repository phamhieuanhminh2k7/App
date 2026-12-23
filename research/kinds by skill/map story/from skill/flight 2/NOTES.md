# Notes: the flight over the top of the world

**Good:** the flat-map opening works: a dashed line crosses the Pacific, then the globe turns and the route climbs over the pole. The counters (15,349 and 17,250 km) land on their words. The make step refused nothing and reads back 1,377 pictures, with 0 faults left.

**Weak:** frames 41 to 43 are nearly the same globe with the same arc, so the last 4 seconds are dead. The pole view makes the return route look like a horizontal line. The back route is drawn only as far as the pole; the Asian side of it is not shown, because the camera cannot see it. The Pacific route is not drawn at all: the facts file calls that sketch "from memory", so I used a label and the number instead. The drawn short route is 15,339 km against the sourced 15,349 (under a tenth). "87 N" comes from a search summary.

**Where the skill guessed or failed:** the skill does not say that a flat line may cross 180 degrees; I used unwrapped longitudes (286) and it worked. `make.py` must run from the app's folder and waited about 15 minutes for another job's heavy lock (`detour`). I kept a generator, `make_film.js`, beside the film.

**Wrong turns:** a globe at 13,000 km cut the endpoints; a camera move onto the pole with a tilt of 25 left the tip behind the globe; the first flat camera made the map too small.
