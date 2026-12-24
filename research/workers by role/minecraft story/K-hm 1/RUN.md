# K-hm 1

kind K-hm; calls 10; $0.014 (manager 35%); 2.53 min
faults: first 9 -> final 6

- set block-unknown: unknown block id minecraft:oak_wall_sign[facing=north]
- move in-block: pip is inside a block (grass_block at 3010,-60,14) at second 0.0, standing at (3010.5,14.5)
- move in-block: mara is inside a block (grass_block at 3002,-60,14) at second 0.0, standing at (3002.5,14.5)
- move in-block: jonas is inside a block (grass_block at 3008,-60,18) at second 0.0, standing at (3008.5,18.5)
- move in-block: hale is inside a block (bricks at 2998,-60,4) at second 0.0, standing at (2998.5,4.5)
- camera not-seen: line 3 speaks of jonas, who is seen only 47% of that line: out of the picture (shot 3)
repaired_by: ['builder', 'narrator', 'walker']
verdict: no: walker: Jonas's path clips through pip at 8.4 s, since pip stands at (3003.5,14.5) while Jonas walks past. Reroute Jonas so he queues behind Mara without touching pip.
look_change_faults: [6, 6]
job: ok
fix again with the improved second look: $0.001, 21.1 s, applied True, new faults 0
