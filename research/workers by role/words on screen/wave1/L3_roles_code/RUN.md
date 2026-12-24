# L3_roles_code
One answer per worker, no model repair, then code repairs (autofix.py).
- 4 calls, $0.0065, 36.4 s
- faults in the raw answers: {'word not on its second': 4, 'big word not big': 4, 'outside the frame': 1, 'words on each other': 2}
- after code repairs: {'outside the frame': 1, 'words on each other': 2}
