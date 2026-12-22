#!/usr/bin/env python3
"""Opens the mapping and prints the scorecard. Run only when every score is final."""
import json, os, statistics as st
E = os.path.expanduser("~/kidclock-eval"); load = lambda p: json.load(open(p))
rows = []
for l in open(f"{E}/mapping.jsonl"):
    m = json.loads(l); i = m["id"]; a = load(f"{E}/grading/{i}/auto.json"); j = load(f"{E}/grading/{i}/judge.json"); u = load(f"{E}/audit/{i}.json")
    assert a["task"] == m["task"]
    rows.append(dict(m, auto=a["total"], judge=j["total"], score=a["total"] + j["total"], secs=u["secs"], cost=u["cost"], calls=u["calls"], turns=u["turns"], tok=u["tokens"], docs=u["docs"], um=u["unmetaportal"]))
rows.sort(key=lambda r: (r["task"], r["cond"], r["rep"]))
for r in rows:
    R, F = r["docs"]["README.md"], r["docs"]["FONTS.md"]
    print(f"{r['task']} {r['cond']}{r['rep']} {r['id']} auto {r['auto']} judge {r['judge']} = {r['score']} | {r['secs']}s ${r['cost']:.2f} calls {r['calls']} out {r['tok']['output']} cached {r['tok']['cache_read']} written {r['tok']['cache_write']} | README before {R['before_edit'].count('opened')+R['before_edit'].count('read')} opens, after {len(R['after_edit'])} | FONTS before {len(F['before_edit'])} after {len(F['after_edit'])} | saw notes {R['saw_device_notes']} | unmetaportal {r['um']}")
print()
for t in ("t1", "t2"):
    for c in "ABC":
        g = [r for r in rows if r["task"] == t and r["cond"] == c]; f = lambda k: [k(r) for r in g]
        def s(xs, d=0): return f"{st.median(xs):.{d}f} ({min(xs):.{d}f}-{max(xs):.{d}f})"
        print(t, c, "score", s(f(lambda r: r["score"])), "| secs", s(f(lambda r: r["secs"])), "| $", s(f(lambda r: r["cost"]), 2), "| calls", s(f(lambda r: r["calls"])), "| output tok", s(f(lambda r: r["tok"]["output"])), "| context tok (cached+written, k)", s(f(lambda r: (r["tok"]["cache_read"] + r["tok"]["cache_write"] + r["tok"]["input"]) / 1000)))
