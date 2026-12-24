# E 2

kind E; calls 11; $0.0429 (manager 79%); 1.23 min
faults: first 14 -> final 13

- words too-many-words: line 1: 6 words in 2.1 s
- words too-many-words: line 2: 8 words in 2.2 s
- words too-many-words: line 3: 8 words in 2.2 s
- words too-many-words: line 4: 8 words in 2.7 s
- words too-many-words: line 5: 6 words in 2.0 s
- words too-many-words: line 6: 8 words in 2.8 s
- words too-many-words: line 7: 8 words in 2.2 s
- move in-block: pip is inside a block (dirt at 3008,-60,2) at second 0.0, standing at (3008.5,2.5)
- move in-block: mara is inside a block (dirt at 3002,-60,2) at second 0.0, standing at (3002.5,2.5)
- move in-block: jonas is inside a block (dirt at 2992,-60,1) at second 0.0, standing at (2992.5,1.5)
- move in-block: hale is inside a block (stone_bricks at 3000,-60,11) at second 0.0, standing at (3000.5,11.5)
- camera not-seen: line 5 speaks of hale, who is seen only 40% of that line: hidden behind a block (shot 4)
- camera not-seen: line 7 speaks of hale, who is seen only 34% of that line: hidden behind a block (shot 6)
repaired_by: ['timing', 'movement', 'cinema']
verdict: no: map: Clear the raised grass blocks at y=-60 along everyone's paths (near z=1, 2 and 7) so all four walk on flat ground instead of starting or passing inside blocks.
look_change_faults: [11, 13]
job: ok
fix: $0.0012, 16.7 s, looked movement, applied True, new faults 0
