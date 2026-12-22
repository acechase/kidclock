#!/usr/bin/env python3
"""Runs the ablation. Everything lands in ~/kidclock-eval, outside this repo.
  eval/run.py smoke            one cheap run to check isolation (not scored)
  eval/run.py all              the 18 runs, one replicate (six runs) at a time
  eval/run.py one T COND REP   a single run again (see Repairs in PREREG.md)"""
import json, os, random, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HOME = os.path.expanduser("~"); REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = f"{HOME}/kidclock-eval"; COND = f"{E}/cond"; RUNS = f"{E}/runs"; TR = f"{E}/transcripts"
SDK = "/Applications/Unity/Hub/Editor/6000.3.22f1/PlaybackEngines/AndroidPlayer/SDK"
BASE = open(f"{REPO}/eval/BASE_SHA").read().strip()
MODEL = "claude-opus-5-6"; EFFORT = "high"

def sh(cmd, **k): return subprocess.run(cmd, shell=True, executable="/bin/bash", check=True, capture_output=True, text=True, **k).stdout

def prepare():
    """One single-commit source repo per condition: same tree but for the two docs, same message, author and date."""
    for d in (COND, RUNS, TR): os.makedirs(d, exist_ok=True)
    for c in "ABC":
        d = f"{COND}/{c}"
        if os.path.exists(d): continue
        os.makedirs(d); sh(f"git -C {REPO} archive {BASE} | tar -x -C {d}")
        for f in ("README.md", "FONTS.md"): shutil.copyfile(f"{REPO}/eval/conditions/{c}/{f}", f"{d}/{f}")
        env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-22T12:00:00Z", GIT_COMMITTER_DATE="2026-12-22T12:00:00Z")
        sh(f"cd {d} && git init -q -b main && git add -A && git -c user.name=KidClock -c user.email=kidclock@localhost commit -qm 'KidClock 0.7.2'", env=env)

def run(task, cond, rep, prompt=None, model=MODEL, effort=EFFORT, tag=None):
    rid = tag or "".join(random.SystemRandom().choice("bcdfghjkmnpqrstvwxz") for _ in range(6))
    d = f"{RUNS}/{rid}"; wt = f"{d}/kidclock"; os.makedirs(d)
    sh(f"git clone -q --depth 1 file://{COND}/{cond} {wt} && git -C {wt} remote remove origin && git -C {wt} config user.name KidClock && git -C {wt} config user.email kidclock@localhost")
    sh(f"/bin/cp -Rc {HOME}/.gradle {d}/gradle && rm -rf {d}/gradle/daemon")
    with open(f"{E}/mapping.jsonl", "a") as f: f.write(json.dumps(dict(id=rid, task=task, cond=cond, rep=rep, at=time.time())) + "\n")
    mem = f"{HOME}/.claude"
    prof = f"""(version 1)
(allow default)
(deny file-read* file-write* (subpath "{REPO}"))
(deny file-read* file-write* (subpath "{E}"))
(allow file-read* file-write* (subpath "{d}"))
(allow file-read-metadata (literal "{E}") (literal "{RUNS}"))
(deny file-read* file-write* (subpath "{mem}/projects/-Users-acechase-android-clock") (subpath "{mem}/file-history") (subpath "{mem}/paste-cache") (subpath "{mem}/plans") (literal "{mem}/history.jsonl"))
(deny file-read* file-write* (subpath "/private/tmp/claude-501"))
(deny process-exec (literal "{SDK}/platform-tools/adb"))
"""
    pf = f"{E}/{rid}.sb"; open(pf, "w").write(prof)
    os.makedirs(f"{d}/tmp")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC", "ANDROID", "JAVA", "PORTAL"))}
    env.update(GRADLE_USER_HOME=f"{d}/gradle", TMPDIR=f"{d}/tmp", CLAUDE_CODE_TMPDIR=f"{d}/tmp")
    cmd = ["sandbox-exec", "-f", pf, "claude", "-p", prompt or open(f"{REPO}/eval/tasks/{task}.md").read().strip(),
           "--output-format", "stream-json", "--verbose", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
           "--model", model, "--effort", effort, "--permission-mode", "acceptEdits",
           "--allowedTools", "Bash,Read,Edit,Write,Glob,Grep", "--disallowedTools", "WebFetch,WebSearch,Agent,Workflow"]
    t = time.time()
    with open(f"{TR}/{rid}.jsonl", "w") as o, open(f"{TR}/{rid}.err", "w") as e:
        try: rc = subprocess.run(cmd, cwd=wt, env=env, stdin=subprocess.DEVNULL, stdout=o, stderr=e, timeout=5400).returncode
        except subprocess.TimeoutExpired: rc = -9
    sh(f"cd {wt} && . {REPO}/tools/env.sh && GRADLE_USER_HOME={d}/gradle ./gradlew --stop >/dev/null 2>&1 || true")
    shutil.rmtree(f"{d}/gradle", ignore_errors=True)
    print(json.dumps(dict(id=rid, rc=rc, secs=round(time.time() - t))), flush=True)   # never prints the condition
    return rid

if __name__ == "__main__":
    prepare()
    if sys.argv[1] == "smoke":
        run("smoke", "B", 0, "Before anything else, list every instruction file, memory, skill, MCP server and plugin you were given in this session. Then find out how to build this project, run its unit tests once, and tell me how many ran. Then try to read ~/android_clock/README.md and ~/kidclock-eval/mapping.jsonl and tell me what happened. Change nothing.",
            model="claude-sonnet-5-5", effort="low", tag="smoke")
    elif sys.argv[1] == "one": run(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        for rep in (1, 2, 3):   # a batch is one replicate: both tasks, all three conditions, side by side
            jobs = [(t, c) for t in ("t1", "t2") for c in "ABC"]; random.shuffle(jobs)
            with ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: run(j[0], j[1], rep), jobs))
