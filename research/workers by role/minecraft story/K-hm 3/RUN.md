# K-hm 3

kind K-hm; calls 9; $0.0172 (manager 24%); 2.39 min
faults: first 4 -> final 2

- move too-fast: jonas: 12.0 blocks in 2.5 s = 4.8 blocks a second (at most 4.3)
- camera not-seen: line 3 speaks of jonas, who is seen only 49% of that line: out of the picture (shot 3)
repaired_by: ['walker', 'walker']
verdict: no: walker: Hale's exit (12.2-14.6 s) runs diagonally from x 3000.5 to 3002.5, so it passes through the wall at x≈3001.5 instead of the doorway at x 2999-3000, and the code check flags 5.6 blocks/s against a 4.3 maximum. Re-route him through the doorway columns at a walkable speed.
look_change_faults: [1, 2]
job: ok
fix again with the improved second look: $0.0011, 22.3 s, applied True, new faults 0
