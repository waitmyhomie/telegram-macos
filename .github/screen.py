from trace_screen import summarize
import os
import platform
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

logs = Path("D:/logs")
logs.mkdir(exist_ok=True)
host = Path("packages/TelegramHost")
builder = host / "build.py"
screen = Path("packages/SettingsUI/Sources/SettingsUI/EditAccountAvatarAcquisition.swift")
original = screen.read_text(encoding="utf8")
anchor = "private func reset() {"
assert original.count(anchor) == 1
source = builder.read_text(encoding="utf8")
product = '["--product", "Telegram"]'
assert source.count(product) == 1


def build(label, marker=None, only=False):
    trace = logs / (label + ".json")
    log = logs / (label + ".log")
    flags = ["--product", "Telegram", "--experimental-task-backtraces", "--experimental-trace-events-file", trace.as_posix()]
    builder.write_text(source.replace(product, repr(flags)), encoding="utf8")
    print("Starting", label)
    start = time.perf_counter()
    with log.open("wb") as stream:
        result = subprocess.run([sys.executable, "-B", ".github/audit_build.py", builder, "--engine", "D:/e", "--scratch", "D:/b", *(["--only-app"] if only else [])], stdout=stream, stderr=subprocess.STDOUT)
    elapsed = time.perf_counter() - start
    (logs / "current.audit").replace(logs / (label + ".audit"))
    lines = log.read_text(encoding="utf8", errors="replace").splitlines()
    if result.returncode:
        print(*[line[:400] for line in lines if "error:" in line][:12], *[line[:400] for line in lines[-15:]], sep="\n")
        result.check_returncode()
    exe = Path(lines[-1])
    assert exe.name == "Telegram.exe" and exe.is_file()
    if marker:
        assert marker.encode() in exe.read_bytes(), label
    print(label, elapsed, trace.stat().st_size)
    return elapsed, start


def measure(label, only, marker=None):
    elapsed, start = build(label, marker, only)
    result = summarize(logs / (label + ".json"))
    events = json.loads((logs / (label + ".audit")).read_text())
    main, = [e for e in events if "--experimental-task-backtraces" in e.get("command", [])]
    copies = [e for e in events if "copy" in e]
    result.update(seconds=elapsed, pre=main["start"] - start, swift=main["end"] - main["start"], post=start + elapsed - main["end"], copies=len(copies), bytes=sum(e["size"] for e in copies), copy_seconds=sum(e["end"] - e["start"] for e in copies))
    (logs / (label + ".summary")).write_text(json.dumps(result))
    print(label, len(result["files"]), result["modules"][:10], result["links"], result["copies"], result["copy_seconds"])
    return result


metadata = dict(platform=platform.platform(), cpu=platform.processor(), cores=os.cpu_count(), image=os.getenv("ImageVersion"), swift=subprocess.check_output(["swift", "--version"], text=True), hardware=subprocess.check_output(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name; (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"], text=True))
(logs / "machine.json").write_text(json.dumps(metadata))
build("cold")
for mode, only in [("full", False), ("only", True), ("reuse", False), ("reuseOnly", True)]:
    if mode == "reuse":
        source = source.replace("import argparse", "import argparse\nimport filecmp")
        source = source.replace("shutil.copy2", "copy_changed").replace("dirs_exist_ok=True", "dirs_exist_ok=True, copy_function=copy_changed").replace('{"dirs_exist_ok": True}', '{"dirs_exist_ok": True, "copy_function": copy_changed}')
        source = source.replace("def copy_swift_runtime(output):", """
def copy_changed(src, dst):
    target = Path(dst)
    if target.is_dir():
        target = target / Path(src).name
    if target.is_file() and filecmp.cmp(src, target, shallow=False):
        return str(target)
    return shutil.copy2(src, target)


def copy_swift_runtime(output):""")
        compile(source, str(builder), "exec")
    for i in range(4):
        if not measure(f"{mode}-warm{i}", only)["files"]:
            break
    else:
        raise RuntimeError("No stable warm build")
    times = {"control": [], "edit": []}
    for i in range(3):
        control = measure(f"{mode}-control{i}", only)
        assert not control["files"], "Unexpected control compilation"
        times["control"].append(control["seconds"])
        marker = f"ScreenEditProbeWindowsSettingsAvatar{mode}{i}"
        screen.write_text(original.replace(anchor, anchor + f'\n        print("{marker}")'), encoding="utf8")
        edit = measure(f"{mode}-edit{i}", only, marker)
        assert ("SettingsUI", screen.name) in edit["files"]
        times["edit"].append(edit["seconds"])
    for kind, values in times.items():
        print(mode, kind, statistics.median(values), min(values), max(values))
    (logs / (mode + "-times.json")).write_text(json.dumps(times))
consumer = host / "Sources/TelegramStart/StartApp.swift"
with consumer.open("a", encoding="utf8") as file:
    file.write("\nprivate func checkScreenDependency() -> Int { screenDependencyProbe() }\n")
with screen.open("a", encoding="utf8") as file:
    file.write("\npublic func screenDependencyProbe() -> Int { 1 }\n")
build("publicSeed")
screen.write_text(screen.read_text(encoding="utf8").replace("screenDependencyProbe() -> Int { 1 }", "screenDependencyProbe() -> Int32 { 1 }"), encoding="utf8")
try:
    build("publicChange")
except subprocess.CalledProcessError:
    diagnostic = (logs / "publicChange.log").read_text(encoding="utf8", errors="replace")
    assert any("StartApp.swift:" in line and "Int32" in line and "error:" in line for line in diagnostic.splitlines())
    print("Consumer detected incompatible return type")
else:
    raise RuntimeError("Stale consumer")
