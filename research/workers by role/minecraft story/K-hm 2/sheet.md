SHARED SHEET (blocks; x,z = middles; street is z<8, inside bank is z>8)

WALL: bricks, x 2985..3015, y -60..-57, z 8 (one block thick).
DOORWAY: air at x 2999..3000, y -60..-59, z 8.
DOOR SHUT at 18.5 s: bricks fill x 2999..3000, y -60..-59, z 8.
SIGN: text "HALE BANK", colour #ffe14d, street side, x 3000, y -57, z 7.9.
HOUSE (optional): oak planks, x 2990..2994, z -8..-4, two high.

AT 0 s (feet y -60):
pip [3010.5,2.5] yaw 90
mara [3004.5,2.5]
jonas [3013.5,4.5]
hale [3000.5,11.5] inside

BEATS:
0.5-3.0 pip walks to near mara, stays at [3005.5,2.5]
3.1 pip faces mara; 3.0-5.0 pip speaks
5.0 mara turns to pip
5.0-7.5 mara to [3000.5,6.5] (outside door)
7.0-10.5 jonas to behind mara [3000.5,3.5]
10.0-11.5 hale to doorway [3000.5,8.5]
11.5-13.0 hale to [3003.5,5.5], faces mara from 13.0
16.0-17.5 hale back to doorway
17.5-18.2 hale to [3000.5,11.5] inside
18.5 door shut

COLOURS (tops):
pip red #c0392b
mara black #1a1a1a
jonas blue #2f6fb0
hale dark green #1e5b3a