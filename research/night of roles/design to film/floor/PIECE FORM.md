THE FORM OF A PIECE FILE (plain browser JavaScript, no imports, no modules, no network, no timers, no Math.random):
The page has one table of THINGS with a timeline. A piece never draws by itself and never loops over time: it SCHEDULES things and their changes, once, at load. The floor moves, draws, checks and films them.
  PIECES.always.push(function(kit){ ... });            // runs once, first: ground, captions, rows that are always there
  PIECES["Name of the ability"] = function(call, kit){ ... };   // runs once per call of that ability, in the order of the calls
call = {n, name, first, last (word numbers), t0, t1 (seconds), target (text from the leader), idea, settings (the worker's JSON), row (the small letters written for this call), top (true if it lies on another call)}
kit.W, kit.H (frame), kit.length (seconds), kit.words [{i,w,s,e}], kit.head {key: value}, kit.facts [[id, ...columns]], kit.calls (all), kit.assets, kit.font, kit.look
kit.t(i) = second word i begins; kit.end(i) = second it ends. A change that belongs to a word starts at kit.t(i).
kit.add(id, kind, props, atSecond, {how: "fade"|"pop"|"drop"|"draw"|"none", dur})   a new thing. Adding an id that is still on screen changes that thing instead.
kit.to(id, props, atSecond, dur, ease)      ease: "inout" (default) | "out" | "in" | "linear" | "spring" | "back". Numbers, "#rrggbb" colours and arrays of numbers glide; other values switch at half.
kit.remove(id, atSecond, dur)               fades out and ends it
kit.has(id[, at]), kit.get(id[, at]) -> props (without `at`: after everything scheduled so far), kit.ids(prefix[, at]) -> ids alive
kit.fault("sentence")                        say what you cannot do for a call (never fail silently)
kit.measure(text, size) -> width in px
Kinds and their props (all take a = opacity 0..1, z = layer, scale, rot in degrees, clip [x,y,w,h]):
  rect {x,y,w,h,r,fill,stroke,lw,dash:[..]}      circle {x,y,r,fill,stroke,lw}
  line {x,y,x2,y2,color,lw,part 0..1,dash}       poly {pts:[[x,y],..],fill,stroke,lw,part,open}
  text {x,y,text,size(px),color("#rrggbb"),align:"center"|"left"|"right",weight("bold"/"900"),font,outline("#rrggbb"),olw,maxw(wraps),strike 0..1,strikeColor,
        num (a number that glides, so it counts; dec decimals, pre, suf) instead of text}      y is the middle of the line.
  Any thing may carry pin: [parentId, point], dx, dy: its x,y then follow the parent's `project(props, point)` at every moment.
Your own kind, when these are not enough (a map, a figure):  KINDS.name = { draw(ctx, p, kit){ canvas 2d, frame pixels }, box(p){ return [x0,y0,x1,y1] }, project(p, point){ return [x,y] } };  everything that changes must be a prop (so it can glide); `draw` must give the same picture for the same props.
Continuity: what stays on screen from one call to the next is the SAME thing id, moved with kit.to; never remove and add it again. Before a call changes something, read where it is with kit.get.
Ids: stable and telling ("value", "unit12", "person40", "pile_a").
Rules checked on every frame afterwards: no text over text; nothing of text outside the frame; no text under 1.6% of the height; no empty screen; nothing still longer than 3 s unless meant; no jump (something far from where it was 0.1 s ago); no word of the script missing from the screen if the kind shows captions. Old things must be moved or removed when a new call needs their room.
