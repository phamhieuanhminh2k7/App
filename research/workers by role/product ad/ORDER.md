# The order (the same for every run)
Make a 20.0 second upright product ad (1080 wide, 1920 high) for a made-up product, as code. Motion graphics only: flat shapes and words. No sound.

THE PRODUCT: SIPPO, a self-watering plant pot. Price: $24.
It is drawn as simple shapes: a pot BODY, a RIM on top of the body, a narrow WINDOW in the front of the body that shows the water level (WATER inside the window), and a small PLANT standing in the pot (stem and leaves).

THE VIDEO, six moments in this order, together exactly 0.0 to 20.0, no gap, no overlap:
1. hook  (2 to 3.5 s): the product appears, the name SIPPO, one short line that makes a plant owner stop.
2. p1    (at least 3 s): selling point "waters itself for 30 days" (the headline says "30 days"). A moving picture shows 30 days passing.
3. p2    (at least 3 s): selling point "a window shows the water" (the headline says "window"). A moving picture shows the level being read.
4. p3    (at least 3 s): selling point "no battery, no plug" (the headline says "no battery" or "no plug"). A moving picture shows that nothing has to be plugged in.
5. price (at least 2 s): the price $24, large.
6. end   (at least 2.5 s): the name SIPPO, the price $24, and a button with a call to act.

RULES (code checks each of them at every tenth of a second):
- The product is on screen in every moment, at least 350 high (plant included), and looks the same everywhere: the same shapes, proportions and colours for body, rim, window and plant. It may be moved and made bigger or smaller as a whole; only the water level may change.
- Words: at least 44 high. Every piece of text stays fully on screen for at least 0.6 s plus 1 s for every 14 of its characters. The price is written $24 everywhere, the name SIPPO everywhere. No other numbers about price.
- Nothing leaves the frame at any time (entrances start inside the frame). Keep everything inside x 40..1040 and y 80..1840.
- Product, headline, sub line, the pictures, the price and the button never lie on one another. (Only the button's own words lie on the button.)
- Each moment enters with a MOVE: one of rise (comes up), drop (comes down), slide_left (moves leftward into place), slide_right, pop (grows), fade (only gets visible). Two neighbouring moments never use the same move. The move is the one the moment's headline really makes in its first 0.4 s (in price the price itself, in end the button).
- Colours: exactly these, nothing else: CREAM #F6F1E7 (ground), INK #1F2A24, TERRA #C8643C, LEAF #3E8E55, WATER #3B86C8.
