# the cold video on the general floor (design to film/floor, unchanged). The plan is written here by hand-made code: no leader call.
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import specs, cold_specs
J = HERE + "/job"
# one scene a piece: (piece, its words, the word each further state starts on)
SCENES = [
 ("shopping", "Banana bread takes five things. Three ripe bananas, two eggs, sugar, butter and flour.", ["Three", "butter", "flour."]),
 ("bowl", "First mash the bananas. Add the eggs, sugar and butter. Fold in the flour. Pour it into a tin.", ["mash", "Add", "Fold", "Pour"]),
 ("oven", "Bake it at one hundred and eighty degrees for fifty five minutes. Wait for the bell.", ["it", "for", "bell."]),
 ("loaf", "It comes up high and golden. Let it cool on a rack, and only then cut it.", ["high", "cool", "cut"]),
 ("steps", "So remember it. Mash, mix, fold, pour, bake.", ["Mash,", "fold,", "bake."]),
 ("card", "Banana bread. It serves eight and takes an hour and ten minutes. Easy.", ["Banana", "serves", "Easy."])]
def write(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as h: h.write(s if isinstance(s, str) else json.dumps(s, indent=1))
write(J + "/video/script.txt", " ".join(s[1] for s in SCENES))
write(J + "/video/facts.txt", "")
write(J + "/design/design.json", {"frame": [1080, 1920], "font": "Arial, sans-serif", "colours": {"ground": "#1E37D8"}, "least_letter": .0208, "captions": "whole line"})
plan, tables, n = [], {"settings": {}, "rows": {}}, 0
for i, (piece, text, marks) in enumerate(SCENES):
    toks = text.split(); at, k = [], 0
    for m in marks:
        k = toks.index(m, k); at.append(n + k); k += 1
    plan.append(f"{piece} {n} {n + len(toks) - 1} | | | {piece}")
    tables["settings"][str(i + 1)] = {"at": at}; n += len(toks)
write(J + "/out/plan.txt", "\n".join(plan)); write(J + "/out/tables.json", tables)
inputs = {p: cold_specs.C[p]["A"] for p, _, _ in SCENES}
js = "".join(open(f"{HERE}/runs/d_cold/pieces/{p}.js", encoding="utf-8").read() + "\n" for p, _, _ in SCENES)
js += """
(function(){
  const COL = {ground: "#1E37D8", ink: "#12131A", paper: "#F4F1E8", accent: "#FFD23F", second: "#FF6B4A", third: "#8FB4FF"};
  const INPUTS = __INPUTS__;
  for (const name in INPUTS) PIECES[name] = function(call, kit) {
    const id = "thing_" + name, end = call.n === kit.calls.length ? kit.length : kit.t(call.last + 1);
    kit.add(id, name, Object.assign({x: 540, y: 850, w: 960, h: 1100, s: 0, t: 0, col: COL}, INPUTS[name]), call.n === 1 ? 0 : call.t0, {how: "fade", dur: 0.25});
    kit.to(id, {t: end - call.t0}, call.t0, end - call.t0, "linear");
    (call.settings.at || []).forEach((w, k) => { const next = call.settings.at[k + 1], room = (next == null ? end : kit.t(next)) - kit.t(w); kit.to(id, {s: k + 1}, kit.t(w), Math.max(0.25, Math.min(0.7, room * 0.8)), "inout"); });
    if (call.n < kit.calls.length) kit.remove(id, end - 0.2, 0.2);
  };
  PIECES.always.push(function(kit) {
    for (const call of kit.calls) {
      let line = [], from = call.first;
      for (let i = call.first; i <= call.last; i++) {
        line.push(kit.words[i].w);
        if (/[.!?]$/.test(kit.words[i].w) || line.length >= 7 || i === call.last) {
          const to = i + 1 < kit.words.length ? kit.t(i + 1) : kit.length;
          kit.add("cap" + from, "text", {x: 540, y: 1590, text: line.join(" "), size: 58, color: COL.paper, weight: "bold", maxw: 940}, from === 0 ? 0 : kit.t(from), {how: "none"});
          kit.remove("cap" + from, to - 0.02, 0.01);
          line = []; from = i + 1;
        }
      }
    }
  });
})();
""".replace("__INPUTS__", json.dumps(inputs))
write(J + "/pieces.js", js)
