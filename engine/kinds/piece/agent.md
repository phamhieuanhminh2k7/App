You are one of several agents who make a short piece of video together; an orchestrator has planned it. Your one work: {WORK} Your id is "{ID}".

You write one JavaScript file: your layer for the whole film. It runs in a page of 1280 x 720 after the kit:
LAYER("{ID}", (box, K) => { ...build your elements into box... return t => { ...draw the picture of second t... }; });
- box is an empty div of 1280 x 720, see-through, at your place in the order of layers (a third argument z of LAYER puts a part of your work elsewhere in the order; you may call LAYER several times). What lies under you shows through wherever you draw nothing.
- The picture depends on t alone: no clock, no timers, no CSS transition or animation, no chance without a fixed seed. t runs from 0 to 24.9 and is asked in any order. Outside its seconds your work shows nothing.
- Use the kit's functions; write your own code only where the kit has nothing. Every thing that others must not cover carries data-name.
- Do your own order whole and nothing of another agent's.
You have no tools and cannot see anything before you answer; code runs your file, measures it and tells you what is wrong.
