import json
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(".github").resolve()), str(Path("packages/TelegramHost").resolve())]
from trace_screen import summarize

logs = Path("D:/logs")
logs.mkdir(exist_ok=True)
host = Path("packages/TelegramHost")
builder = host / "build.py"
screen = Path("packages/SettingsUI/Sources/SettingsUI/EditAccountAvatarAcquisition.swift")
consumer = host / "Sources/TelegramStart/StartApp.swift"
anchor = "private func reset() {"
product = '["--product", "Telegram"]'


def committed(path):
    return subprocess.run(["git", "show", f"HEAD:{path.as_posix()}"], check=True, stdout=subprocess.PIPE).stdout.decode()


source, original, start_app = committed(builder), committed(screen), committed(consumer)
assert source.count(product) == 1 and original.count(anchor) == 1 and "import SettingsUI" in start_app


def write(path, text):
    if path.read_bytes() != text.encode():
        path.write_bytes(text.encode())


def build(label, *flags, trace=True, marker=None):
    log, events = logs / f"{label}.log", logs / f"{label}.json"
    extra = ["--product", "Telegram"] + (["--experimental-task-backtraces", "--experimental-trace-events-file", events.as_posix()] if trace else [])
    write(builder, source.replace(product, repr(extra)))
    start = time.perf_counter()
    with log.open("wb") as stream:
        code = subprocess.run([sys.executable, "-B", ".github/audit_build.py", builder, "--engine", "D:/e", "--scratch", "D:/b", *flags], stdout=stream, stderr=subprocess.STDOUT).returncode
    elapsed = time.perf_counter() - start
    if Path(logs / "current.audit").is_file():
        (logs / "current.audit").replace(logs / f"{label}.audit")
    lines = log.read_text(encoding="utf8", errors="replace").splitlines()
    print("FACT", label, "exit", code, round(elapsed, 1), "s", flush=True)
    if code:
        print(*[line[:400] for line in lines if "error:" in line][:12], *[line[:400] for line in lines[-12:]], sep="\n", flush=True)
        raise subprocess.CalledProcessError(code, label)
    exe = Path(lines[-1])
    assert exe.name == "Telegram.exe" and exe.is_file()
    if marker is not None:
        found = sorted(set(part.split(b"\0")[0].decode(errors="replace") for part in exe.read_bytes().split(b"ScreenEditProbe")[1:]))
        assert found == marker, (label, found)
    return elapsed, start, exe


def measure(label, *flags, marker=None):
    elapsed, start, exe = build(label, *flags, marker=marker)
    result = summarize(logs / f"{label}.json")
    events = json.loads((logs / f"{label}.audit").read_text())
    main, = [e for e in events if "--experimental-task-backtraces" in e.get("command", [])]
    copies = [e for e in events if "copy" in e]
    commands = [[round(e["end"] - e["start"], 2), " ".join(map(str, e["command"]))[:110]] for e in events if "command" in e and e["end"] - e["start"] > 0.3]
    result.update(seconds=elapsed, pre=main["start"] - start, swift=main["end"] - main["start"], post=start + elapsed - main["end"], copies=len(copies), bytes=sum(e["size"] for e in copies), copy_seconds=sum(e["end"] - e["start"] for e in copies), commands=commands)
    (logs / f"{label}.summary").write_text(json.dumps(result))
    print("FACT", label, "files", len(result["files"]), result["files"][:6], "modules", result["modules"][:8], "links", result["links"], *[f"{key} {result[key]:.1f}" for key in ("pre", "swift", "post", "copies", "bytes", "copy_seconds")], flush=True)
    return result


def cold():
    hardware = "(Get-CimInstance Win32_Processor).Name; (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory; (Get-CimInstance Win32_OperatingSystem).Caption"
    machine = dict(platform=platform.platform(), logical=os.cpu_count(), image=os.getenv("ImageVersion"), swift=subprocess.check_output(["swift", "--version"], text=True), hardware=subprocess.check_output(["powershell", "-NoProfile", "-Command", hardware], text=True).split("\n"))
    print("FACT", machine)
    (logs / "machine.json").write_text(json.dumps(machine))
    try:
        build("cold-4", trace=False)
    except subprocess.CalledProcessError:
        build("cold-2", "--jobs", "2", trace=False)


def loop(mode, *flags):
    for i in range(4):
        if not measure(f"{mode}-warm{i}", *flags)["files"]:
            break
    else:
        raise RuntimeError("No stable warm build")
    times = {"control": [], "edit": []}
    marker = []
    for i in range(3):
        control = measure(f"{mode}-control{i}", *flags, marker=marker)
        assert not control["files"], "Unexpected control compilation"
        times["control"].append(control["seconds"])
        marker = [f"WindowsSettings{mode}{i}"]
        write(screen, original.replace(anchor, anchor + f'\n        print("ScreenEditProbe{marker[0]}")'))
        edit = measure(f"{mode}-edit{i}", *flags, marker=marker)
        assert ["SettingsUI", screen.name] in [list(one) for one in edit["files"]]
        times["edit"].append(edit["seconds"])
        (logs / f"{mode}-times.json").write_text(json.dumps(times))
    for kind, values in times.items():
        print("FACT", mode, kind, "median", round(statistics.median(values), 1), "range", round(min(values), 1), round(max(values), 1))
    write(screen, original)
    measure(f"{mode}-undo", *flags, marker=[])


def report(name, values):
    print("FACT", name, "median", round(statistics.median(values), 1), "range", round(min(values), 1), round(max(values), 1), flush=True)


def helpers():
    linked = host / "linked.py"
    versions = {"stock": (source, committed(linked))}
    for name in ("together", "quiet"):
        versions[name] = tuple((Path(".github/variants") / name / file).read_text(encoding="utf8") for file in ("build.txt", "linked.txt"))
        assert versions[name][0].count(product) == 1
    times = {}

    def once(name, label):
        global source
        source = versions[name][0]
        write(linked, versions[name][1])
        result = measure(f"helpers-{name}-{label}", "--only-app", marker=[])
        assert label.startswith("warm") or not result["files"]
        return result

    try:
        once("stock", "warm")
        for i in range(3):
            for name in ("stock", "together"):
                times.setdefault(name, []).append(once(name, str(i)))
        for i in range(2):
            once("quiet", f"warm{i}")
        for i in range(3):
            times.setdefault("quiet", []).append(once("quiet", str(i)))
    finally:
        once("stock", "warm-after")
    for name, results in times.items():
        for part in ("seconds", "pre", "swift", "post"):
            report(f"helpers {name} {part}", [one[part] for one in results])


def plain():
    build("plain-warm", "--only-app", trace=False)
    times, marker = {"control": [], "edit": []}, []
    for i in range(3):
        times["control"].append(build(f"plain-control{i}", "--only-app", trace=False, marker=marker)[0])
        marker = [f"WindowsSettingsPlain{i}"]
        write(screen, original.replace(anchor, anchor + f'\n        print("ScreenEditProbe{marker[0]}")'))
        times["edit"].append(build(f"plain-edit{i}", "--only-app", trace=False, marker=marker)[0])
    write(screen, original)
    for kind, values in times.items():
        report(f"plain {kind}", values)


def interface():
    write(consumer, start_app + "\nprivate func checkScreenDependency() -> Int { screenDependencyProbe() }\n")
    write(screen, original + "\npublic func screenDependencyProbe() -> Int { 1 }\n")
    measure("publicSeed", "--only-app")
    write(screen, original + "\npublic func screenDependencyProbe() -> Int32 { 1 }\n")
    try:
        build("publicChange", "--only-app", trace=False)
    except subprocess.CalledProcessError:
        lines = (logs / "publicChange.log").read_text(encoding="utf8", errors="replace").splitlines()
        assert any("StartApp.swift:" in line and "Int32" in line and "error:" in line for line in lines)
        print("FACT the consumer of a changed public function was compiled again and rejected")
    else:
        raise RuntimeError("Stale consumer")
    finally:
        write(consumer, start_app)
        write(screen, original)


stages = dict(cold=cold, only=lambda: loop("only", "--only-app"), interface=interface, helpers=helpers, plain=plain, full=lambda: loop("full"))
stages[sys.argv[1]]()
