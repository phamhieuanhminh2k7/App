import json
R = "research/workers by role/among us wave 2/runs"
def led(f):
    rows = [json.loads(l) for l in open(f + "/ledger.jsonl", encoding="utf-8") if l.strip()]
    return {"calls": len(rows), "usd": sum(x["dollars"] for x in rows), "sec": max(x["start"] + x["seconds"] for x in rows) - min(x["start"] for x in rows),
            "haiku": sum(x["dollars"] for x in rows if x["model"] == "haiku"), "sonnet": sum(x["dollars"] for x in rows if x["model"] == "sonnet"), "out": sum(x["out"] for x in rows)}
def run(n):
    way, i = n.split("."); m = led(f"{R}/{n}/make")
    if way == "3":
        b = led(f"{R}/2.{i}/make"); m = {k: m[k] + b[k] for k in m}
    kit = led(f"{R}/kit{i}") if way != "1" else None
    res = json.load(open(f"{R}/{n}/result.json", encoding="utf-8"))
    fx = {k: json.load(open(f"{R}/{n}/fix_{k}/result.json", encoding="utf-8")) for k in "abc"}
    return m, kit, res, fx
if __name__ == "__main__":
    for i in (1, 2):
        for w in range(1, 6):
            m, kit, res, fx = run(f"{w}.{i}")
            tot = m["usd"] + (kit["usd"] if kit else 0)
            print(f"{w}.{i} calls {m['calls']}+{1 if kit else 0} $make {m['usd']:.4f} +kit {tot:.4f} sonnet {m['sonnet']:.3f} haiku {m['haiku']:.4f} min {m['sec']/60:.1f} +kit {(m['sec']+(kit['sec'] if kit else 0))/60:.1f} faults {len(res['faults_first'])}>{len(res['faults_after_models'])}>{len(res['faults_left'])} forced {len(res['forced'])}",
                  " ".join(f"{k}:{'ok' if f['wish_met'] else 'NO'} ${f['dollars']:.4f} {f['clock']:.0f}s f{len(f['faults_left'])} k2+{f['kill2_moved']}" for k, f in fx.items()), res.get("look_changes", ""))
