D = "research/night of roles/whole road story/kit"
look0 = open("research/workers by role/among us wave 3/runs/3/v2/look.js", encoding="utf-8").read()
a = "figure(ctx, e.colour, { t, state: 'kill' });"; assert a in look0; look = look0.replace(a, "figure(ctx, e.colour, { t, state: e.state || 'kill' });")
open(D + "/pieces.js", "w", encoding="utf-8").write("const LOOK = (function(){ var module={exports:{}};\n" + look + "\n;return module.exports })();\n" + open(D + "/render.js", encoding="utf-8").read())
