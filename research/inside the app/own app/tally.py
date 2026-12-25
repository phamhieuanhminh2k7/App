# tokens, dollars a minute, notes, rounds and the feeling of videos 5 and 6, from the app's own diary and the videos' files
import collections, glob, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
for v in ("he_survives_any_fall", "this_guy_eats_16_kilos_of_steak"):
    t = collections.Counter(); calls = collections.Counter(); last = {}
    for f in sorted(glob.glob("logs/*.jsonl")):
        for l in open(f, encoding="utf-8", errors="replace"):
            if v not in l or '"flow job"' not in l: continue
            d = json.loads(l); u = d.get("tokens")
            if not u or not d.get("step") or "~" in d["step"]: continue
            now = (u["new"] + u["read"], u["out"]); was = last.get(d["step"], (0, 0)); again = now[0] >= was[0] and now[1] >= was[1] and d.get("mode") and u["read"] > 5000
            a, b = (now[0] - was[0], now[1] - was[1]) if again and now[0] > was[0] * 1.2 else now; last[d["step"]] = now; t["in"] += a; t["out"] += b; calls[d["step"].split(".")[0]] += 1
    r = json.load(open(f"projects/{v}/flow.json", encoding="utf-8"))["run"]; S = r["steps"]; m = f"projects/{v}/flow/mc/measures.json"; m = json.load(open(m, encoding="utf-8")) if os.path.isfile(m) else {}; c = sum(s["credits"] for s in S.values()); L = m.get("length_s")
    print(f"\n## {v}: {r['state']}, {c:.0f} credits, {(t['in'] + t['out']) / 1e6:.2f} million tokens ({t['in'] / 1e6:.2f} read, {t['out'] / 1e6:.2f} written), {sum(calls.values())} calls" + (f"; a minute of video: {c / 1000 / L * 60:.2f} dollars, {(t['in'] + t['out']) / 1e6 / L * 60:.2f} million tokens" if L else ""))
    print("| Agent | Calls | Credits | Minutes |\n|---|---|---|---|")
    for i in dict.fromkeys(k.rsplit(".", 1)[0] for k in S): K = [k for k in S if k.rsplit(".", 1)[0] == i]; print(f"| {i} | {calls[i]} | {sum(S[k]['credits'] for k in K):.0f} | {sum(S[k]['seconds'] for k in K) / 60:.1f} |")
    print("Notes:", [(x["on"], x["text"]) for x in r["notes"]]); print("Asked:", [(x["step"], x["to"], x["state"], x["text"][:200]) for x in r["requests"]]); print("Sent back:", [(x["by"], x["to"], len(x["problems"])) for x in r["went_back"]]); print("Measured:", {k: q for k, q in m.items() if k != "colours"})
    for g in ("measures", "verdict"):
        F = sorted(glob.glob(f"projects/{v}/flow/{g}/v*.json"), key=os.path.getmtime)
        if F: print(g, os.path.basename(F[-1]), json.load(open(F[-1], encoding="utf-8"))["text"][:2500])
