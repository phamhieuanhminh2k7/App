import json, os
D = os.path.dirname(os.path.abspath(__file__))
M = {"socket": [[16.7, 19.1, "wait"], [25.5, 30.8, "wait"], [34.0, 35.8, "wait"], [38.5, 41.0, "dead"], [42.4, 45.0, "dead"], [52.6, 61.8, "wait"], [62.6, 65.4, "wait"], [75.6, 78.9, "dead"], [82.7, 85.4, "wait"], [89.4, 91.4, "wait"], [96.7, 99.0, "wait"], [105.9, 108.2, "dead"]],
 "keri": [[113, 124, "work"], [125.6, 128.5, "wait"], [133, 160, "work"], [268, 271, "work"], [303, 327, "work"], [328.5, 333.5, "work"], [337, 345, "work"], [418, 449, "work"], [454, 464, "work"], [630, 642, "work"], [645, 656, "work"], [676, 708, "work"], [767, 792, "work"], [797, 806, "work"], [809, 826, "work"], [829, 889, "work"], [892, 905, "work"], [970, 986, "work"], [990, 1003, "work"], [1012, 1046, "work"], [1050, 1062, "work"], [1074, 1088, "work"], [1111, 1115.5, "wait"], [1118, 1126, "wait"]],
 "keri 9916": [[9.5, 17.6, "wait"], [19.1, 39.3, "wait"], [41.1, 49.9, "wait"]], "keri 264d": [[8.1, 58.3, "wait"]], "keri d9d6": [[37.5, 46.3, "wait"], [49.0, 55.1, "wait"]], "socket 67e6": [[15.1, 19.0, "work"], [23.2, 30.9, "work"], [34.4, 38.7, "wait"]], "socket 94ca": [[15.5, 17.3, "dead"], [24.5, 26.2, "dead"]]}
for k, v in M.items(): json.dump(v, open(os.path.join(D, k + ".json"), "w"))
print(sum(map(len, M.values())), "stretches;", sum(x[2] == "wait" for v in M.values() for x in v), "waits")
