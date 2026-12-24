# L1_roles_code
One answer per worker, no model repair, then code repairs (autofix.py).
- 4 calls, $0.0055, 28.6 s
- faults in the raw answers: {'word not on its second': 5, 'outside the frame': 2, 'big word not big': 2, 'words on each other': 3}
- after code repairs: {'outside the frame': 2, 'words on each other': 3}
