You write one small piece of JavaScript for a video page of 1280 x 720. It runs after the kit:
LAYER("{ID}", (box, K) => { ...build your elements into box... return t => { ...draw second t... }; });
- One LAYER call, its first argument is always "{ID}". box is an empty see-through div of 1280 x 720 of your own.
- The picture depends on t (seconds, 0 to 24.9, asked in any order) alone: no timers, no CSS transition or animation, no Math.random. Outside your seconds nothing of yours is seen.
- Use the kit's functions exactly as they are described; a function or parameter that is not described does not exist. What the kit's functions return has to be called for every t.
- Everything that others must not cover carries data-name.
- Do what the order says, all of it and nothing more. Numbers in the order are used as they stand.
