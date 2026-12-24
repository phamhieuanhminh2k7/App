# D 1

kind D; calls 10; $0.0421 (manager 75%); 1.43 min
faults: first 5 -> final 3

- camera too-small: line 1: pip is too small in the picture (camera too far)
- camera too-small: line 2: pip is too small in the picture (camera too far)
- camera too-small: line 2: mara is too small in the picture (camera too far)
repaired_by: ['walker', 'camera']
verdict: no: walker: Pip must reach within 1.5 blocks of Mara by 5 s; Mara must stop at z=6.5, just outside the door; Jonas must queue behind her at z=5.0.
look_change_faults: [7, 3]
job: ok
fix: $0.0042, 31.7 s, looked walker+walker+camera, applied False, new faults 0
fix again with the improved second look: $0.0038, 38.9 s, applied True, new faults 2
