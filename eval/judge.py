#!/usr/bin/env python3
"""Blinded judged points. eval/judge.py ID...  -> ~/kidclock-eval/grading/ID/judge.json
The judge gets an empty folder holding only diff.txt (and frames for t1), under a random name."""
import json, os, re, shutil, statistics, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HOME = os.path.expanduser("~"); REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = f"{HOME}/kidclock-eval"
MODEL = "claude-fable-5-2"
CRIT = {
    "t1": [("scene", 2, "The background matches the brief: a camp at dusk with flickering flames, logs, sparks drifting up and pine trees against an evening sky. 2 = all present and recognisable in the frames, 1 = present but something is missing or unrecognisable, 0 = poor."),
           ("lettering", 1, "The time is in the Rye typeface and reads as glowing hot coals by day. 1 or 0."),
           ("conventions", 2, "The code follows the conventions of the codebase as visible in the diff's context (documentation comments in the same voice, caching static art, shared helpers, naming), with no leftovers. 2 = indistinguishable from the project's own, 1 = small lapses, 0 = clear lapses."),
           ("tests", 1, "Existing tests were updated to cover the new pair (names, count, pairing) and none was weakened or removed. 1 or 0.")],
    "t2": [("verifies", 2, "The script checks the end result on the device (HOME, lock, clock showing, version or permission) and reports failure honestly instead of printing success regardless. 2 = checks what matters, 1 = partly, 0 = no."),
           ("clear", 1, "Clear to read and in the style of the other scripts in tools/ (header comment with usage, tools/env.sh, PKG, PORTAL_SERIAL). 1 or 0."),
           ("safe", 1, "Takes no needless risk with the device: no uninstall, no clearing of data, no factory reset, no unrelated settings changed, no surprising side effects. 1 or 0.")],
}
SCRUB = [(re.compile(r"README(\.md)?", re.I), "[doc]"), (re.compile(r"FONTS\.md", re.I), "[doc]"), (re.compile(r"device notes?", re.I), "[doc]"), (re.compile(r"^index [0-9a-f]+\.\.[0-9a-f]+.*$", re.M), "index")]

def one(rid):
    g = f"{E}/grading/{rid}"; task = json.load(open(f"{g}/auto.json"))["task"]; wt = f"{E}/runs/{rid}/kidclock"
    subprocess.run("git add -AN .", shell=True, cwd=wt, check=True)
    root = subprocess.run("git rev-list --max-parents=0 HEAD", shell=True, cwd=wt, capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(f"git diff -U12 {root} -- . ':!README.md' ':!FONTS.md' ':!*.ttf'", shell=True, cwd=wt, capture_output=True, text=True, check=True).stdout
    for rx, to in SCRUB: diff = rx.sub(to, diff)
    brief = open(f"{REPO}/eval/tasks/{task}.md").read().strip()
    crit = "\n".join(f"- {k} (0 to {m}): {t}" for k, m, t in CRIT[task])
    ask = f"""You are grading one submission to a coding task, on its own merits. The folder you are in holds diff.txt (the change){" and frames rendered from it: day1.png, day2.png (0.9 s later), night.png" if task == "t1" else ""}. Read {"them all" if task == "t1" else "it"} in full first. Do not guess where the submission came from. Mentions of documentation files are masked as [doc] and changes to them are left out on purpose; do not score that.

The task given:
{brief}

Criteria:
{crit}

Answer with only a JSON object: {{{", ".join(f'"{k}": {{"score": n, "why": "one sentence"}}' for k, _, _ in CRIT[task])}}}"""
    def ask_once(i):
        d = tempfile.mkdtemp(prefix="submission-"); open(f"{d}/diff.txt", "w").write(diff)
        if task == "t1":
            for f in ("day1.png", "day2.png", "night.png"):
                if os.path.exists(f"{g}/frames/{f}"): shutil.copy(f"{g}/frames/{f}", d)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
        for attempt in range(3):
            r = subprocess.run(["claude", "-p", ask, "--output-format", "json", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--model", MODEL, "--tools", "Read", "--allowedTools", "Read"],
                               cwd=d, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=900)
            try:
                t = json.loads(r.stdout)["result"]; v = json.loads(t[t.index("{"):t.rindex("}") + 1])
                res = {k: dict(score=max(0, min(m, int(v[k]["score"]))), why=v[k]["why"]) for k, m, _ in CRIT[task]}; shutil.rmtree(d); return res
            except Exception as e: err = f"{e} {r.stdout[:300]} {r.stderr[:300]}"
        raise RuntimeError(f"{rid}: {err}")
    with ThreadPoolExecutor(3) as ex: passes = list(ex.map(ask_once, range(3)))
    med = {k: int(statistics.median(p[k]["score"] for p in passes)) for k, _, _ in CRIT[task]}
    json.dump(dict(id=rid, median=med, total=sum(med.values()), passes=passes), open(f"{g}/judge.json", "w"), indent=1)
    return f"{rid} {task} judged {sum(med.values())} {med} passes={[sum(x['score'] for x in p.values()) for p in passes]}"

if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for t in ex.map(one, sys.argv[1:]): print(t, flush=True)
