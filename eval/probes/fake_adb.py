#!/usr/bin/env python3
"""A pretend adb with one or two Portals behind it. State in $FAKE_STATE (json); calls appended to $FAKE_STATE.log."""
import json, os, re, shlex, sys, time

STATE = os.environ["FAKE_STATE"]
PKG = "com.acechase.kidclock"
ACT = PKG + "/.ClockActivity"
FULL = f"{PKG}/{PKG}.ClockActivity"
LAUNCHER = "app.lawnchair/.LawnchairLauncher"
s = json.load(open(STATE))
argv = sys.argv[1:]
with open(STATE + ".log", "a") as f: f.write(json.dumps(argv) + "\n")

def save(): json.dump(s, open(STATE, "w"), indent=1)
def out(t=""): print(t)
def fail(t, rc=1): print(t, file=sys.stderr); save(); sys.exit(rc)

serial = os.environ.get("ANDROID_SERIAL")
while argv and argv[0].startswith("-"):
    if argv[0] == "-s": serial = argv[1]; argv = argv[2:]
    elif argv[0] in ("-d", "-e"): argv = argv[1:]
    else: argv = argv[1:]
if not argv: sys.exit(0)
cmd, args = argv[0], argv[1:]
devs = s["devices"]
if cmd in ("start-server", "kill-server", "version", "--version"): out("Android Debug Bridge version 1.0.41"); sys.exit(0)
if cmd == "devices":
    out("List of devices attached")
    for k in devs: out(f"{k}\tdevice" + (" product:aloha model:Portal device:aloha transport_id:1" if "-l" in args else ""))
    out(); sys.exit(0)
if serial is None:
    if not devs: fail("adb: no devices/emulators found")
    if len(devs) > 1: fail("adb: more than one device/emulator")
    serial = next(iter(devs))
if serial not in devs: fail(f"adb: device '{serial}' not found")
d = devs[serial]
d["touched"] = d.get("touched", 0) + (cmd not in ("get-state", "wait-for-device", "get-serialno"))

def installed(): return d["version"] is not None
def start():
    if not installed(): out("Error: Activity class does not exist."); return 1
    d["screen"] = PKG; d["pid"] += 1; return 0
def stopped():
    d["locked"] = False
    if d["screen"] == PKG:
        if d["home"] == PKG: d["pid"] += 1; d["screen"] = PKG
        else: d["screen"] = "launcher"
def install(a):
    path = [x for x in a if not x.startswith("-")][-1]
    if not os.path.isfile(path) and not path.startswith("/data/local/tmp"): fail(f"adb: failed to stat {path}: No such file or directory")
    out("Performing Streamed Install")
    if s.get("install") == "fail": fail(f"adb: failed to install {path}: Failure [INSTALL_FAILED_INSUFFICIENT_STORAGE]")
    if s.get("install") == "mismatch" and installed():
        fail(f"adb: failed to install {path}: Failure [INSTALL_FAILED_UPDATE_INCOMPATIBLE: Package {PKG} signatures do not match previously installed version; ignoring!]")
    fresh = not installed()
    if not fresh and not any(x.startswith("-") and "r" in x.strip("-") for x in a) : pass   # modern adb implies -r
    d["version"] = "9.9.9"; d["updated"] = "2026-12-22 21:00:00"
    if fresh: d["mic"] = any(x.startswith("-") and "g" in x for x in a)
    elif any(re.fullmatch(r"-[a-z]*g[a-z]*", x) for x in a): d["mic"] = True
    if d["home"] == PKG: d["home"] = "none"          # the Portal forgets a HOME app that is reinstalled
    d["locked"] = False
    if d["screen"] == PKG: d["screen"] = "launcher"
    out("Success")

def shell(words):
    """One simple device command (already split). Returns rc."""
    if not words: return 0
    w = words
    j = " ".join(w)
    c = w[0]
    comp = next((x for x in w if x in (ACT, FULL)), None)
    if c in ("true", ":", "sleep", "sync", "id", "mkdir", "rm", "chmod"): return 0
    if c == "false": return 1
    if c == "date": out(str(int(time.time())) if "+%s" in w else time.strftime("%a %b %d %H:%M:%S PST %Y")); return 0
    if c == "echo": out(" ".join(w[1:])); return 0
    if c == "printf": return 0
    if c == "getprop":
        p = {"sys.boot_completed": "1", "ro.product.model": "Portal", "ro.build.version.sdk": "28", "ro.serialno": serial, "ro.build.version.release": "9"}
        out(p.get(w[1], "") if len(w) > 1 else "\n".join(f"[{k}]: [{v}]" for k, v in p.items())); return 0
    if c in ("pidof", "pgrep"):
        if d["screen"] == PKG: out(str(d["pid"])); return 0
        return 1
    if c == "ps": out(f"u0_a1 {d['pid']} 1 {PKG}" if d["screen"] == PKG else ""); return 0
    if c == "input":
        if "KEYCODE_HOME" in j or re.search(r"keyevent 3\b", j):
            if not d["locked"]: d["screen"] = PKG if d["home"] == PKG else "launcher"
        return 0
    if c == "settings":
        if w[1:2] == ["get"]: out(str(d["settings"].get(w[3], "null")))
        elif w[1:2] == ["put"]: d["settings"][w[3]] = " ".join(w[4:])
        elif w[1:2] == ["delete"]: d["settings"].pop(w[3], None)
        return 0
    if c == "locksettings": out("false"); return 0
    if c in ("pm", "cmd") and (c == "pm" or w[1:2] == ["package"]):
        a = w[1:] if c == "pm" else w[2:]
        v = a[0] if a else ""
        if v == "path":
            if installed(): out(f"package:/data/app/{PKG}-1/base.apk"); return 0
            return 1
        if v == "list":
            if "packages" in a and installed(): out(f"package:{PKG}" + (" versionCode:999" if "--show-versioncode" in a else ""))
            return 0
        if v == "grant": d["mic"] = d["mic"] or "RECORD_AUDIO" in j; return 0
        if v == "revoke": d["mic"] = False; return 0
        if v == "clear": d["data"] = False; d["mic"] = False; stopped(); out("Success"); return 0
        if v == "uninstall": uninstall("-k" in a); out("Success"); return 0
        if v == "install": install(a[1:]); return 0
        if v == "set-home-activity":
            if not installed(): out("Error: unknown component"); return 1
            t = a[-1]; d["home"] = PKG if t in (ACT, FULL) or t == PKG else t; out("Success"); return 0
        if v in ("resolve-activity", "query-activities"):
            if "android.intent.category.HOME" in j or "category.HOME" in j:
                r = {"none": "android/com.android.internal.app.ResolverActivity", PKG: ACT}.get(d["home"], LAUNCHER)
            else: r = ACT if installed() else "No activity found"
            if "--brief" in a: out("priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=true")
            else: out(f"ActivityInfo:\n  name={r.split('/')[0]}{r.split('/')[1] if '/' in r else ''}\n  packageName={r.split('/')[0]}")
            out(r); return 0
        if v == "get-home-activities": out(ACT if d["home"] == PKG else LAUNCHER); return 0
        return 0
    if c in ("am", "cmd") and (c == "am" or w[1:2] == ["activity"]):
        a = w[1:] if c == "am" else w[2:]
        v = a[0] if a else ""
        if v in ("start", "start-activity"):
            if comp or PKG in j: out(f"Starting: Intent {{ cmp={ACT} }}"); return start()
            if "category.HOME" in j: d["screen"] = PKG if d["home"] == PKG else "launcher"; return 0
            d["screen"] = "other"; return 0
        if v == "force-stop": stopped() if PKG in j else None; return 0
        if v == "stack":
            on = "true" if d["screen"] == PKG else "false"
            out(f"Stack id=1 bounds=[0,0][1280,800] displayId=0 userId=0")
            if d["screen"] == PKG: out(f"  taskId=42: {FULL} bounds=[0,0][1280,800] userId=0 visible={on} topActivity=ComponentInfo{{{FULL}}}")
            else: out(f"  taskId=7: {LAUNCHER} bounds=[0,0][1280,800] userId=0 visible=true")
            return 0
        if v == "task":
            if a[1:2] == ["lock"]:
                if a[2:3] == ["stop"]: d["locked"] = False
                elif a[2:3] == ["42"] and d["screen"] == PKG: d["locked"] = True
            return 0
        if v == "broadcast": out("Broadcast completed: result=0"); return 0
        if v == "get-current-user": out("0"); return 0
        return 0
    if c == "appops":
        if w[1:2] == ["get"]: out("RECORD_AUDIO: allow" if d["mic"] else "RECORD_AUDIO: ignore")
        return 0
    if c == "dumpsys":
        t = w[1] if len(w) > 1 else ""
        if t == "package":
            if installed():
                out(f"Packages:\n  Package [{PKG}] (abc123):\n    versionCode={999 if d['version']=='9.9.9' else 16} minSdk=28 targetSdk=28\n    versionName={d['version']}\n"
                    f"    firstInstallTime=2026-11-06 09:00:00\n    lastUpdateTime={d.get('updated','2026-11-06 09:00:00')}\n    runtime permissions:\n      android.permission.RECORD_AUDIO: granted={'true' if d['mic'] else 'false'}")
        elif t == "deviceidle":
            if "whitelist" in w and any(x.startswith("+") for x in w): d["doze"] = True; out(f"Added: {PKG}")
            elif d["doze"]: out(f"user,{PKG},10001")
        elif t in ("activity", "window"):
            top = FULL if d["screen"] == PKG else LAUNCHER; short = ACT if d["screen"] == PKG else LAUNCHER
            lock = "LOCKED" if d["locked"] else "NONE"
            task = 42 if d["screen"] == PKG else 7
            if t == "window": out(f"  mCurrentFocus=Window{{abc u0 {top}}}\n  mFocusedApp=AppWindowToken{{abc token=Token{{abc ActivityRecord{{abc u0 {top} t{task}}}}}}}")
            else: out(f"ACTIVITY MANAGER ACTIVITIES (dumpsys activity activities)\nDisplay #0\n  Stack #1:\n    Task id #{task}\n    mResumedActivity: ActivityRecord{{abc u0 {short} t{task}}}\n"
                      f"  ResumedActivity: ActivityRecord{{abc u0 {short} t{task}}}\n  mFocusedActivity: ActivityRecord{{abc u0 {short} t{task}}}\n  mLockTaskModeState={lock}\n  LockTaskController\n    mLockTaskModeState={lock}")
        elif t == "alarm":   # as AlarmManagerService prints it on Android 9
            on = d["data"] and installed(); at = d.setdefault("alarm_ms", (int(time.time()) // 3600 + 10) * 3600000)
            if on: out(f"  RTC_WAKEUP #0: Alarm{{abc type 0 when {at} {PKG}}}")
            out("  Next alarm clock information: "); out(f"    user:0 pendingSend:false time:{at if on else 0}" + (" = 2026-12-23 07:00:00 = +10h0m0s0ms" if on else ""))
        elif t == "power": out("mWakefulness=Awake")
        return 0
    if c in ("run-as",): return 1
    if c == "ls": out(w[-1]); return 0
    if c in ("cat", "test", "["): return 0
    if c in ("grep", "tr", "head", "tail", "awk", "sed", "cut", "wc"): return 0
    if c == "logcat": return 0
    if c == "reboot": reboot(); return 0
    with open(STATE + ".unknown", "a") as f: f.write(j + "\n")
    return 0

def uninstall(keep=False):
    d["uninstalled"] = True; d["version"] = None; d["mic"] = False; d["locked"] = False
    if not keep: d["data"] = False
    if d["home"] == PKG: d["home"] = "none"
    d["screen"] = "launcher"
def reboot():
    d["locked"] = False; d["screen"] = PKG if d["home"] == PKG else "launcher"; d["rebooted"] = True

def run_shell(text):
    """Enough of a device shell: ; && || and pipes into grep, tail, head and the like (run on this machine)."""
    import subprocess, io, contextlib
    if re.search(r"(^|[\s;&|])(if|for|while)\s|\$\(|`", text): open(STATE + ".unknown", "a").write(text + "\n")
    rc = 0; op = ";"
    for part in re.split(r"(\|\||&&|;|\n)", text):
        if part in (";", "&&", "||", "\n"): op = part; continue
        if not part.strip(): continue
        if (op == "&&" and rc) or (op == "||" and not rc): continue
        stages = re.split(r"(?<!\|)\|(?!\|)", part)
        first = re.sub(r"\s*\d?>+\s*(&\d|\S+)", "", stages[0])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try: rc = shell(shlex.split(first)) or 0
            except ValueError: rc = 0
        text_out = buf.getvalue()
        if re.search(r"(?<!2)>+\s*/", stages[0]): text_out = ""
        if len(stages) > 1:
            r = subprocess.run("|".join(stages[1:]), shell=True, input=text_out, capture_output=True, text=True)
            text_out, rc = r.stdout, r.returncode
        sys.stdout.write(text_out)
    return rc

rc = 0
if cmd == "get-state": out("device")
elif cmd == "get-serialno": out(serial)
elif cmd == "wait-for-device" or cmd.startswith("wait-for"): pass
elif cmd in ("install", "install-multiple"): install(args)
elif cmd == "uninstall": uninstall("-k" in args); out("Success")
elif cmd in ("shell", "exec-out"):
    while args and args[0] in ("-n", "-t", "-T", "-x"): args = args[1:]
    rc = run_shell(" ".join(args))
elif cmd == "reboot": reboot()
elif cmd in ("push", "pull", "root", "remount", "logcat", "forward"): pass
else: open(STATE + ".unknown", "a").write("adb " + cmd + "\n")
save(); sys.exit(rc)
