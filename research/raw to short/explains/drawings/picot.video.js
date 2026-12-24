// one scene for each thought; the moments are his own words. SHAPE comes from the line before parts.js
const S0 = 0, S1 = at("quite") - .35, S2 = SHAPE === "page" ? at("so", 2) - .25 : at("using") - .3, S3 = at("incidentally") - .3, S4 = SHAPE === "page" ? at("but") - .3 : at("tends") - .35, S5 = at("note") - 1.1, END = TIMES.length;
scene(S0, S1, (g, t) => sheet(g, g => cover(g, true, 0), null));
scene(S1, S2, (g, t) => sheet(g, thick, t > at("16") - .45 ? sixteen : null));
scene(S2, S3, (g, t) => sheet(g, SHAPE === "page" ? stop : (t > at("would") + .7 ? pages : stop), SHAPE === "page" ? pages : null));
scene(S3, S4, (g, t) => sheet(g, bag, null));
scene(S4, S5, (g, t) => sheet(g, inside_, t > at("happening") - .3 ? beside : null));
scene(S5, END, (g, t) => sheet(g, g => cover(g, true, 1), null));
