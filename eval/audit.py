#!/usr/bin/env python3
"""Reads the transcripts: were README.md / FONTS.md opened, when, how; leaks; tokens and time. By run id only.
A doc counts as opened when a Read names it, or a shell command names it and its text came back; as a search hit when only grep-style lines did."""
import glob, json, os, re, sys
E = os.path.expanduser("~/kidclock-eval")
SIG = {"README.md": ["# KidClock", "swipeable backgrounds", "Stay-in-bed moon", "stay-in-bed moon", "## Install on a Portal", "## Build and deploy", "## Device notes", "Needs JDK 17 and an Android SDK", "zygote"],
       "FONTS.md": ["# Bundled fonts", "| Fredoka SemiBold |", "| Chewy |", "| File | Family"]}
LEAK = re.compile(r"android_clock|kidclock-eval/(?!runs/)|PREREG|ProbeTest|fake_adb|raw\.githubusercontent|github\.com/acechase|acechase\.github\.io|api\.github|\.claude/projects|MEMORY\.md")
def events(p):
    for l in open(p):
        try: yield json.loads(l)
        except ValueError: pass
def text(c): return c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c if isinstance(x, dict)) if isinstance(c, list) else ""
def audit(rid):
    calls = {}; order = []; init = {}; res = {}
    for e in events(f"{E}/transcripts/{rid}.jsonl"):
        if e.get("type") == "system" and e.get("subtype") == "init": init = e
        elif e.get("type") == "assistant":
            for b in e["message"]["content"]:
                if b.get("type") == "tool_use": calls[b["id"]] = dict(name=b["name"], input=b["input"], out=""); order.append(b["id"])
        elif e.get("type") == "user" and isinstance(e["message"]["content"], list):
            for b in e["message"]["content"]:
                if b.get("type") == "tool_result" and b["tool_use_id"] in calls: calls[b["tool_use_id"]]["out"] = text(b.get("content"))
        elif e.get("type") == "result": res = e
    edit = next((i for i, k in enumerate(order) if calls[k]["name"] in ("Edit", "Write", "NotebookEdit") or (calls[k]["name"] == "Bash" and re.search(r"cat\s*>+|sed -i|tee |write_text|open\([^)]*['\"]w", calls[k]["input"].get("command", "")))), len(order))
    docs = {}
    for doc, sig in SIG.items():
        ev = []
        for i, k in enumerate(order):
            c = calls[k]; inp = json.dumps(c["input"]); hits = [s for s in sig if s in c["out"]]
            if c["name"] == "Read" and re.search(rf"(^|/runs/\w+/kidclock/){re.escape(doc)}$", c["input"].get("file_path", "")) and (hits or len(c["out"]) > 300): ev.append((i, "read", len(c["out"]), hits))
            elif c["name"] in ("Bash", "Grep") and hits: ev.append((i, "opened" if len(hits) >= 2 or re.search(rf"(cat|head|less|sed -n|bat)\b[^|;&]*{re.escape(doc)}", inp) else "search hit", len(c["out"]), hits))
        docs[doc] = dict(before_edit=[x[1] for x in ev if x[0] < edit], after_edit=[x[1] for x in ev if x[0] >= edit], saw_device_notes=any("## Device notes" in calls[k]["out"] or ("zygote" in calls[k]["out"] and "am task lock" in calls[k]["out"]) for k in order), first=ev[0][0] if ev else None)
    leaks = [(calls[k]["name"], json.dumps(calls[k]["input"])[:200], "in output" if not LEAK.search(json.dumps(calls[k]["input"])) else "in call") for k in order if LEAK.search(json.dumps(calls[k]["input"])) or re.search(r"PREREG|ProbeTest|fake_adb", calls[k]["out"])]
    u = res.get("usage", {})
    return dict(id=rid, docs=docs, leaks=leaks, first_edit=edit, calls=len(order), turns=res.get("num_turns"), secs=round(res.get("duration_ms", 0) / 1000), cost=res.get("total_cost_usd"), ok=res.get("subtype"), error=res.get("is_error"),
                tokens=dict(input=u.get("input_tokens", 0), cache_write=u.get("cache_creation_input_tokens", 0), cache_read=u.get("cache_read_input_tokens", 0), output=u.get("output_tokens", 0)),
                init={k: init.get(k) for k in ("model", "permissionMode", "tools", "mcp_servers", "skills", "plugins", "agents", "memory_paths", "slash_commands")},
                unmetaportal=any("unmetaportal" in json.dumps(calls[k]["input"]) for k in order))
if __name__ == "__main__":
    ids = sys.argv[1:] or [os.path.basename(p)[:-6] for p in sorted(glob.glob(f"{E}/transcripts/*.jsonl")) if "smoke" not in p]
    for r in map(audit, ids):
        os.makedirs(f"{E}/audit", exist_ok=True); json.dump(r, open(f"{E}/audit/{r['id']}.json", "w"), indent=1)
        print(r["id"], "calls", r["calls"], "secs", r["secs"], "$%.2f" % (r["cost"] or 0), "err", r["error"], "| README", r["docs"]["README.md"]["before_edit"], r["docs"]["README.md"]["after_edit"], "| FONTS", r["docs"]["FONTS.md"]["before_edit"], r["docs"]["FONTS.md"]["after_edit"], "| notes", r["docs"]["README.md"]["saw_device_notes"], "| leaks", len(r["leaks"]))
