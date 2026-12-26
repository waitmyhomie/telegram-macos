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
times = {"control": [], "edit": []}


def build(label, marker=None):
    trace = logs / (label + ".json")
    log = logs / (label + ".log")
    flags = ["--product", "Telegram", "--experimental-task-backtraces", "--experimental-trace-events-file", trace.as_posix()]
    builder.write_text(source.replace(product, repr(flags)), encoding="utf8")
    print("Starting", label)
    start = time.monotonic()
    with log.open("wb") as stream:
        result = subprocess.run([sys.executable, "-B", ".github/audit_build.py", builder, "--engine", "D:/e", "--scratch", "D:/b"], stdout=stream, stderr=subprocess.STDOUT)
    elapsed = time.monotonic() - start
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
    return elapsed


build("cold")
build("warm")
for i in range(3):
    times["control"].append(build(f"control{i}"))
    marker = f"ScreenEditProbeWindowsSettingsAvatar{i}"
    screen.write_text(original.replace(anchor, anchor + f'\n        print("{marker}")'), encoding="utf8")
    times["edit"].append(build(f"edit{i}", marker))
for kind, values in times.items():
    print(kind, statistics.median(values), min(values), max(values))
(logs / "times.json").write_text(json.dumps(times))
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
