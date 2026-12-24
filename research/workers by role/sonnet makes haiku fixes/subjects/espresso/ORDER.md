# The order (the same for every run)

A 59 second upright video (1080 x 1920) that explains HOW AN ESPRESSO MACHINE PUSHES WATER THROUGH COFFEE, drawn by code with the
drawing kit. The picture must explain it with the sound off: a viewer SEES the parts, how they are connected, what flows,
what gets hot, and where the water goes. Big, full pictures: the main thing fills most of the width; no tiny things,
no empty half screens, nothing piled on anything. Subtitles come by themselves at y 1385 to 1515: nothing of yours there.

The narrator, with the seconds of each line (the picture ACTS every line in its own seconds):
1. 0.2-4.4  "Your coffee machine does not just pour. It pushes water very hard."
2. 4.8-7.6  "Cold water waits in the tank at the back."
3. 8.0-11.3  "A small pump pulls it out and squeezes it forward."
4. 11.7-16.1  "It shoves it into the boiler, a metal pot with a heating coil."
5. 16.4-19.8  "The coil glows and the water gets close to boiling."
6. 20.2-24.3  "A thermostat watches the heat and switches the coil off and on."
7. 24.7-27.6  "Too hot, and your coffee would taste burnt."
8. 28.0-32.3  "Then the hot water leaves the boiler and rushes down a thin pipe."
9. 32.7-35.7  "It hits the basket of ground coffee from above."
10. 36.1-40.3  "The coffee is packed tight, so the water has to fight through."
11. 40.7-43.8  "That pressure pulls out the flavour and the oils."
12. 44.2-47.4  "Dark coffee drips through and falls into your cup."
13. 47.8-50.5  "In about half a minute the cup is full."
14. 50.9-54.3  "Then the pump stops, and the whole pipe goes quiet."
15. 54.7-58.2  "That is why your machine hums while the coffee pours."

The parts, and their names. Every part is drawn inside its own named group `g.at({ id: "NAME" }, g => { ... })`, and each
name is used only for that part:
machine (the coffee machine, cut open), tank (the water tank at the back), pump (the small pump), boiler (the metal pot with the heating coil),
thermostat, basket (the basket of ground coffee), cup (the cup the coffee falls into),
water (what flows inside the pipes), heat (the heat shown).
pump is the MAIN part of the machine.
Colour meanings, the same everywhere: cold water = blue, hot = orange-red, coffee = brown, heat = orange arrows or waves.
At most 10 short labels of 1 to 3 words, never the words the subtitle shows at that moment, at least 44 high.
