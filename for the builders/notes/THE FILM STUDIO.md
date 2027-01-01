# The film studio, in plain words

Made on 1 January 2027. For how it works inside: [THE FILM STUDIO, TECHNICAL.md](THE%20FILM%20STUDIO,%20TECHNICAL.md).

## What it is
A program of your own that films scenes with the look of Minecraft. No game is opened. An agent writes one short text: who stands where, what each one does at which second, and where the camera stands. The studio makes two films out of it: a grey draft, and the finished one.

The agent picks by name, it does not draw or write code. Four lines of such a text:

```
crowd archers 800 in -34,6 34,40 facing=n
HENRY: walk to 0,-3 17-19 ; face shame ; fist_on_chest @20.6
duel WILL KNIGHT struck_down @66.2
cam waist of HENRY front-right low 50mm
```

In words: 800 archers stand there; the king walks, looks ashamed, strikes his chest at second 20.6; Will strikes the knight down at second 66.2; the camera sees the king from the waist up, from the front right, low, with a long lens.

## How a film is made in it
This is the way real film studios work, moved to your app. They change things while it is cheap, and film last.

| In a real studio | In yours | Who |
|---|---|---|
| The script | the script | Writer |
| The sound comes first, the pictures follow it | the voices give every second | Voices |
| The director's plan: scenes, then shots | the Assignments | Allocator |
| Rehearsal with stand-ins, a rough grey film | the grey draft: who stands where, which camera | Animator |
| Someone watches for mistakes | code checks: hidden faces, jumps between shots, feet that slide, faces under the subtitles | nobody, it is free |
| Filming | the finished film | the program |
| Filming one shot again | only the shot that changed is filmed again | the program |
| The list of what happened when | the change log, to the hundredth of a second | the program |

## What is ready to pick

| | |
|---|---|
| People | the characters of your project, and soldiers of 37 armies from the Romans to today |
| Faces | each face exists once; the mouths move with the voice by themselves |
| Movements | more than 100, most of them recorded from real people; also riding with a levelled lance, and a wall, a roof and a charge of shields |
| Fights | blow and answer made for each other: caught, parried, struck down, thrown, and so on |
| Many | a crowd, two lines that shove, a fight of hundreds, a rain of arrows, riders who break into a line of men and throw them back, a cloud of gas that crawls over the field, an army that breaks and runs, an army on the march |
| Words in the picture | signs in a dark box with a coloured edge, one colour for each side, in four sizes, one at a time |
| Places | roads, woods, hills, trenches, rivers, houses, walls, craters |
| Cameras | how much one sees, from which side, how high, which lens, how it moves |
| Hours | dawn, morning, noon, golden, dusk, night, grey, storm, smoke |

Only what the camera sees is made. A man who stands outside the picture is not clothed, not moved and not drawn.

## When the voice comes later
The pictures are filmed on planned seconds: for each line it is known who speaks, how long, and how much room is left. When the real voice is laid in, the computer films again only the shots in which somebody speaks, so that the mouths fit. No agent works for that. (Tried with the grey draft, not yet with a finished film.)

## The light
It is the shader look your shorts have now, built with my own code: a warm low sun with long shadows, cool shade, haze with sun rays, soft clouds, steel that shines, puddles that mirror. Nothing was copied out of the shader pack. An agent picks the hour and where the sun stands.

## What four films told (the night of 1 January 2027)
- **Four war shorts were made in it at the same time**, between 70 and 91 scenes each. All stand in the project "War shorts".
- **What the scenes cost:** about 13,000 to 15,000 credits for a whole film. In the game such a film had cost 30,000. So it costs half, not a tenth: that goal is not reached yet.
- **Not good yet:** blows are often filmed from too far away, and some small gestures do not exist, like a cough or a hand that slowly lets go.

## What can come later without starting again
- **Real lighting.** Lamps that an agent moves for one scene. All light is decided in one place of the program; people, places and cameras stay as they are.
- **Other kinds of animation.** A Roblox player is another body with the same joints, so the movements work on it too.
- **Other kinds of documentary.** War is only in the people and the fights. Crowds, places, cameras and light know nothing about it.
- **Other block pictures.** They lie apart from the program, in `D:\App data\Studio\packs`. Another folder there gives another look.

## Before you sell it
- The block pictures are Mojang's. They must be exchanged.
- Part of the recorded movements may be used in films that are sold, but the movement files themselves may not be sold on. Two collections want their names in your credits.

The list with every source is in the technical file.
