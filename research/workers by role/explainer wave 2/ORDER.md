# The order (the same for every run)

A 62 second upright video (1080 x 1920) that explains HOW A FRIDGE MOVES HEAT OUT, drawn by code with the
drawing kit. The picture must explain it with the sound off: a viewer SEES the parts, how they are connected, what flows,
what gets hot and cold, and where the heat goes. Big, full pictures: the main thing fills most of the width; no tiny things,
no empty half screens, nothing piled on anything. Subtitles come by themselves at y 1385 to 1515: nothing of yours there.

The narrator, with the seconds of each line (the picture ACTS every line in its own seconds):
1. 0.2-3.5  "Your fridge does not make cold. It moves heat out."
2. 3.9-7.7  "Inside, a warm bowl of soup gives its heat to the air."
3. 8.1-12.0  "A thin coolant runs through pipes and carries that heat away."
4. 12.4-16.5  "It enters the cold coil inside the fridge as a freezing spray."
5. 16.9-21.2  "The spray drinks up heat from the inside air and boils into gas."
6. 21.5-26.2  "The compressor, the humming box at the bottom, squeezes that gas hard."
7. 26.5-30.0  "Squeezed gas gets hot, much hotter than your kitchen."
8. 30.4-34.8  "So in the black coil on the back, heat leaks out into the room."
9. 35.1-38.3  "Losing heat, the gas turns back into a liquid."
10. 38.7-41.5  "Then it squirts through a very narrow tube."
11. 41.9-45.3  "Its pressure drops, and it turns freezing cold again."
12. 45.7-49.8  "Round and round it goes, carrying heat from inside to outside."
13. 50.2-54.2  "When inside is cold enough, the thermostat stops the compressor."
14. 54.6-57.9  "When it warms up, the thermostat starts it again."
15. 58.2-61.4  "That is why the back of your fridge feels warm."

The parts, and their names. Every part is drawn inside its own named group `g.at({ id: "NAME" }, g => { ... })`, and each
name is used only for that part:
fridge (the cabinet, cut open), food (the warm bowl of soup inside), thermostat, evaporator (the cold coil inside),
compressor (the humming machine at the bottom), condenser (the black hot coil on the back), valve (the very narrow tube),
coolant (what flows inside the pipes), heat (the heat shown moving, going out).
compressor is the MAIN part of the machine.
Colour meanings, the same everywhere: cold = blue, hot = orange-red, heat = orange arrows or waves.
At most 10 short labels of 1 to 3 words, never the words the subtitle shows at that moment, at least 44 high.
