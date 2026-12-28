The piece is finished; change nothing in it any more. The next films of this kind will be made by a team instead of you: one orchestrator who plans the film and says which agent works at which moment, and under him agents with ONE kind of work each. They are good but smaller models, they have never seen your page, and each answers with code in one go. Hand down to them what you learnt, as files in the folder `handed down/` (tool write):

1. `works.json`: the agents this kind of film needs, a JSON list of 4 to 6: {"id": small letters, "name", "work": one line for the orchestrator, what it makes and when it is needed, "z": a number (the layer order, larger is nearer to the viewer), "after": the ids of those whose finished places it has to know before it begins}. Split by kind of work, never by moment. The man at the microphone and everything that is footage may be one work or two. No agent for planning, reviewing or filming; the passages from one moment to the next must belong to somebody.

2. `kit.js`: what they build with. One global object `K` with the functions out of your page, made general: no word, no second and no place of this piece in them. An agent's answer is a file that runs after kit.js and looks like this:
   LAYER("its id", (box, K) => { /* builds its elements into box, an empty 1280 x 720 div of its own at its z */ return t => { /* called for every picture, t in seconds; may be async */ }; });
   An agent may call LAYER several times, with a third argument z when a part of its work lies elsewhere in the order. Everything it puts on the screen that others must not cover carries data-name="..." on its element, and your functions do that by themselves. Functions that show something should take from and to in seconds and do arriving, standing and leaving by themselves, so that a simple film is almost only calls. Functions that load clips keep their pictures in few images and wait for them.

3. `kit.md`: the only thing they read about the kit, so it has to be complete: for every function what one sees, every parameter with its unit, default and sensible range, and ONE example call in a ```js block that runs as it stands inside a LAYER body (box, K and t-functions as above). Keep it short enough to be read by everybody at each call.

4. `style.md`: what has to be the same through the whole film, in numbers: colours, letters and sizes, places, speeds, light, grain. For everybody.

5. `<id>.md` for each agent of works.json: its skill. How this work is done well, step by step; what went wrong when you did it and what cured it; what it must know from the orchestrator before it can begin; how it can tell that its work is good. General for this kind of film; examples may name things of this piece as examples.

Then answer in at most ten lines: what you left out of the kit because it cannot be made general, and what you think a smaller model will get wrong first.
