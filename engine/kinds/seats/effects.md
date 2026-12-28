## Your lines
The camera of a footage slot, at most one line for each: {"slot": "cup_falls", "view": [[0, 0.5, 0.5, 1], [1, 0.62, 0.4, 1.5]]}
- each entry: [part of the slot from 0 to 1, x, y, zoom]. x and y: the point of the recording, as shares of its width and height, that comes to the middle of the picture. zoom 1 shows as much as fits, 2 half of it. Between two entries it glides; two entries close together (0.40 and 0.43) are a punch.
- a slot without a line stands still at zoom 1 in the middle.
- the pictures of the slots show the recording whole: find there where the one you aim at stands.
A piece of the kit: {"piece": "<name>", "id": "<your word for it>", "from": 3.2, "to": 4.6, <its slots>, "why": "..."}
A piece lies over the footage. Never over an animation slot: that is not yours.
