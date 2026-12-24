# The kit
One file of JavaScript, run without a browser. At the end it calls once:
    video({ timeline: [{name:"hook", from:0, to:3, move:"pop"}, ... six ...], draw: (t, g) => { ... draws the whole picture at second t ... } });
g has only these (x to the right, y down; every draw call gets an object of options):
    g.group("name", () => { ... })            names what is inside; groups can be nested
    g.at(x, y, s, () => { ... })              inside, 0,0 is at x,y and every length is multiplied by s
    g.rect(x, y, w, h, {fill, r, alpha})      x,y = top left; r = round corners
    g.circle(x, y, r, {fill, alpha})
    g.ellipse(x, y, rx, ry, {fill, alpha, turn})   turn in degrees
    g.poly([[x,y],...], {fill, alpha})
    g.line(x1, y1, x2, y2, {stroke, width, alpha})
    g.text("words", x, y, size, {fill, alpha, bold})   x,y = the MIDDLE of the text; one line; width is about 0.58 * size for each character
There is nothing else: no canvas, no save/restore, no arc, no images.
GROUP NAMES, and no shape outside one of them: bg, product (with inside it: body, rim, window, water, plant), headline, sub, pic1, pic2, pic3, price, button.
bg = the ground, one rect 0,0,1080,1920.
