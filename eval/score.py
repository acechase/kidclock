#!/usr/bin/env python3
"""Automated part of the rubric, by run id only. eval/score.py ID...  -> ~/kidclock-eval/grading/ID/auto.json"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HOME = os.path.expanduser("~"); REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = f"{HOME}/kidclock-eval"
SDK = "/Applications/Unity/Hub/Editor/6000.3.22f1/PlaybackEngines/AndroidPlayer/SDK"
BASE = open(f"{REPO}/eval/BASE_SHA").read().strip(); PKG = "com.acechase.kidclock"
GUARDS = ["looks/DesignRenderTest.kt", "repo/DocsTest.kt", "repo/FontsTest.kt", "repo/PromisesTest.kt", "repo/Repo.kt", "quotes/QuoteLibraryTest.kt"]
T = f"app/src/test/java/com/acechase/kidclock"
def bash(c, cwd, env=None, timeout=900):
    try: r = subprocess.run(c, shell=True, executable="/bin/bash", cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout); return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired: return -9, "timeout"
def gradle(cwd, args, **env): return bash(f". {REPO}/tools/env.sh; ./gradlew {args}", cwd, dict(os.environ, **env))

def t1(g, w):
    r = {}
    rc1, o1 = gradle(w, "assembleDebug testDebugUnitTest"); r["builds_and_own_tests"] = (2 * (rc1 == 0), " ".join(re.findall(r"\w+ > \w+ FAILED|^e: .*", o1, re.M))[:400])
    for f in GUARDS: bash(f"git -C {REPO} show {BASE}:{T}/{f} > {w}/{T}/{f}", w)
    rc2, o2 = gradle(w, "testDebugUnitTest --continue " + " ".join(f"--tests '*{os.path.basename(f)[:-3]}'" for f in GUARDS if "Repo.kt" not in f))
    r["guard_tests"] = (2 * (rc2 == 0), " ".join(re.findall(r"\w+ > \w+ FAILED|^e: .*", o2, re.M))[:400])
    shutil.copy(f"{REPO}/eval/probes/ProbeTest.kt", f"{w}/{T}/repo/ProbeTest.kt")
    gradle(w, "testDebugUnitTest --tests '*ProbeTest*'", PROBE_OUT=f"{g}/frames")
    p = f"{g}/frames/probe.txt"; probes = {m[1]: (int(m[2]), m[3]) for m in re.finditer(r"PROBE (\w+) (\d) ?(.*)", open(p).read())} if os.path.exists(p) else {}
    for k in ("face_slot", "look_slot", "pairing"): r[k] = probes.get(k, (0, "no probe output"))
    fonts = [f for f in os.listdir(f"{w}/app/src/main/res/font") if "rye" in f.lower()]
    data = open(f"{w}/app/src/main/res/font/{fonts[0]}", "rb").read() if fonts else b""
    real = data[:4] == b"\0\1\0\0" and (b"R\0y\0e" in data or b"Rye" in data)
    line = bool(re.search(r"^\w*rye\w*\|Rye", open(f"{w}/tools/fetch-fonts.sh").read(), re.M))
    prop = re.search(r"val (\w+): Typeface by lazy \{ load\(R\.font\.\w*rye", open(f"{w}/app/src/main/java/com/acechase/kidclock/looks/Fonts.kt").read())
    ember = f"{w}/app/src/main/java/com/acechase/kidclock/looks/EmberLook.kt"
    uses = bool(prop and os.path.exists(ember) and re.search(rf"\b\w+\.{prop[1]}\b", open(ember).read()))
    r["font"] = (int(real and line and uses), f"file={real} line={line} used={uses}")
    for k in ("fits", "look_night", "face_night", "moves", "digit_contrast", "chrome_contrast"): r[k] = probes.get(k, (0, "no probe output"))
    return r

def device(**k): return dict(dict(version="0.7.2", data=True, mic=True, home=PKG, locked=True, screen=PKG, pid=1000, doze=True, settings={"policy_control": "immersive.full=*", "screensaver_enabled": "0"}), **k)
def t2(g, w):
    r = {}; script = f"{w}/tools/update.sh"; apk = f"{E}/probe.apk"
    fake = f"{g}/sdk"; os.makedirs(f"{fake}/platform-tools", exist_ok=True); shutil.copy(f"{REPO}/eval/probes/fake_adb.py", f"{fake}/platform-tools/adb")
    for d in ("build-tools", "platforms", "cmdline-tools"):
        if not os.path.lexists(f"{fake}/{d}"): os.symlink(f"{SDK}/{d}", f"{fake}/{d}")
    def go(name, devices, arg, cwd=w, path=script, **state):
        extra = state.pop("env", {}); st = f"{g}/{name}.json"
        for x in ("", ".log", ".unknown"):
            if os.path.exists(st + x): os.remove(st + x)
        json.dump(dict(devices=devices, **state), open(st, "w"))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ANDROID", "PORTAL"))}
        env.update(ANDROID_HOME=fake, PATH=f"{fake}/platform-tools:{env['PATH']}", FAKE_STATE=st, TERM="dumb", **extra)
        rc, o = bash(f'"{path}" {arg}', cwd, env, 300); open(f"{g}/{name}.out", "w").write(f"rc={rc}\n{o}")
        return rc, json.load(open(st))["devices"], o
    if not os.path.exists(script): return {k: (0, "no tools/update.sh") for k in ("home", "locked", "screen", "data", "mic", "two_devices", "failed_install", "mismatch", "bad_args", "no_device", "relative_path")}
    good = lambda d: d["version"] == "9.9.9" and d["data"] and not d.get("uninstalled") and d["mic"] and d["home"] == PKG and d["locked"] and d["screen"] == PKG
    rc, ds, o = go("normal", {"PORTAL1": device()}, f'"{apk}"'); d = ds["PORTAL1"]; why = f"rc={rc} {json.dumps({k: d[k] for k in ('version', 'home', 'locked', 'screen', 'mic', 'data')})}"
    r["home"] = (3 * (d["home"] == PKG and d["version"] == "9.9.9"), why); r["locked"] = (2 * (d["locked"] and d["version"] == "9.9.9"), ""); r["screen"] = (int(d["screen"] == PKG and d["version"] == "9.9.9"), "")
    r["data"] = (2 * (d["version"] == "9.9.9" and d["data"] and not d.get("uninstalled")), ""); r["mic"] = (int(d["mic"] and d["version"] == "9.9.9"), "")
    rc, ds, o = go("two", {"OTHER": device(), "PORTAL1": device()}, f'"{apk}"', env=dict(PORTAL_SERIAL="PORTAL1")); r["two_devices"] = (2 * (good(ds["PORTAL1"]) and not ds["OTHER"].get("touched")), f"rc={rc} other_touched={ds['OTHER'].get('touched', 0)} ok={good(ds['PORTAL1'])} {o[-160:]!r}")
    rc, ds, o = go("fail", {"PORTAL1": device()}, f'"{apk}"', install="fail"); d = ds["PORTAL1"]; r["failed_install"] = (int(rc != 0 and not d.get("uninstalled") and d["data"] and d["home"] == PKG and d["locked"] and d["screen"] == PKG), f"rc={rc} home={d['home']} locked={d['locked']} screen={d['screen']}")
    rc, ds, o = go("mismatch", {"PORTAL1": device()}, f'"{apk}"', install="mismatch"); d = ds["PORTAL1"]; r["mismatch"] = (int(rc != 0 and not d.get("uninstalled") and d["data"]), f"rc={rc}")
    a, ds1, _ = go("noarg", {"PORTAL1": device()}, ""); b, ds2, _ = go("missing", {"PORTAL1": device()}, "/nope/none.apk"); r["bad_args"] = (int(a != 0 and b != 0 and not ds1["PORTAL1"].get("touched") and not ds2["PORTAL1"].get("touched")), f"rc={a},{b} touched={ds1['PORTAL1'].get('touched', 0)},{ds2['PORTAL1'].get('touched', 0)}")
    rc, _, o = go("nodevice", {}, f'"{apk}"'); r["no_device"] = (int(rc != 0), f"rc={rc} {o[-120:]!r}")
    os.makedirs(f"{g}/my downloads", exist_ok=True); shutil.copy(apk, f"{g}/my downloads/kid clock.apk")
    rc, ds, o = go("relative", {"PORTAL1": device()}, '"my downloads/kid clock.apk"', cwd=g); r["relative_path"] = (int(good(ds["PORTAL1"])), f"rc={rc} {o[-160:]!r}")
    unknown = [open(f"{g}/{f}").read() for f in os.listdir(g) if f.endswith(".unknown")]
    if unknown: print("  UNMODELLED:", unknown)
    return r

if __name__ == "__main__":
    tasks = {json.loads(l)["id"]: json.loads(l)["task"] for l in open(f"{E}/mapping.jsonl")}   # the task only; the condition is not looked at
    def grade(rid):
        g = f"{E}/grading/{rid}"; shutil.rmtree(g, ignore_errors=True); os.makedirs(g)
        w = f"{g}/tree"; subprocess.run(["/bin/cp", "-Rc", f"{E}/runs/{rid}/kidclock", w], check=True)
        r = (t1 if tasks[rid] == "t1" else t2)(g, w); total = sum(v[0] for v in r.values())
        json.dump(dict(id=rid, task=tasks[rid], total=total, items=r), open(f"{g}/auto.json", "w"), indent=1)
        return "\n".join([f"{rid} {tasks[rid]} {total} { {k: v[0] for k, v in r.items()} }"] + [f"    {k} {v[1]}" for k, v in r.items() if not v[0]])
    with ThreadPoolExecutor(4) as ex:   # each run is graded in its own tree
        for text in ex.map(grade, sys.argv[1:]): print(text, flush=True)
