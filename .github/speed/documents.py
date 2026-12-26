import json, os, re, shutil, statistics, subprocess, sys, time
from pathlib import Path

root, package, scratch, runs = Path.cwd(), sys.argv[1], sys.argv[2], int(sys.argv[3])
extra = sys.argv[4:]
logs = Path("logs"); logs.mkdir(exist_ok=True)
telegram = Path("packages/LoomTelegram/Sources/LoomTelegram")
folder = next(Path("packages", package, "Sources").glob("*/Loom"))
document = sorted(folder.glob("*.loom"))[0]
suffix = ".exe" if os.name == "nt" else ""
results = []

def fact(*parts): print("FACT", *parts, flush=True)

def build(label):
    command = ["swift", "build", "-v", "--package-path", f"packages/{package}", "--scratch-path", scratch, *extra]
    log = logs / (re.sub(r"[^a-z0-9]+", "-", label.lower()) + ".txt")
    start = time.monotonic()
    with open(log, "wb") as out: code = subprocess.call(command, stdout=out, stderr=subprocess.STDOUT)
    wall = time.monotonic() - start
    text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text("utf-8", "replace"))
    compiled = re.findall(r"compiled (\d+) of (\d+) Loom sources", text)
    kinds = {}
    for line in text.splitlines():
        kind = re.match(r"(?:\[\d+/\d+\] )?([A-Z][A-Za-z]+)[ :]", line)
        if kind: kinds[kind[1]] = kinds.get(kind[1], 0) + 1
    row = dict(label=label, code=code, wall=round(wall, 2), tool=len(compiled), recompiled=sum(int(a) for a, _ in compiled), sources=sum(int(b) for _, b in compiled), kinds=kinds)
    results.append(row); Path("logs/results.json").write_text(json.dumps(results, indent=1))
    fact(json.dumps(row))
    return row

def edited(name, path, tail):
    original = path.read_bytes()
    rows = []
    for n in range(runs):
        path.write_bytes(original + tail)
        rows.append(build(f"{name} edit {n}"))
        path.write_bytes(original)
        rows.append(build(f"{name} undo {n}"))
    summary(name, rows)

def summary(name, rows):
    walls = [r["wall"] for r in rows]
    fact("SUMMARY", name, f"median {statistics.median(walls):.2f} s, range {min(walls):.2f}-{max(walls):.2f}, n={len(walls)}, documents", sorted({r["recompiled"] for r in rows}), "tool runs", sorted({r["tool"] for r in rows}))

for n in range(4):
    first = build(f"warm {n}")
    if first["code"]: fact("warm failed"); print(Path(f"logs/warm-{n}.txt").read_text("utf-8", "replace")[-6000:])
if first["code"]: sys.exit(1)
summary("nothing changed", [build(f"noop {n}") for n in range(runs)])
edited("one document", document, b"\n")
edited("library catalogue, whitespace", telegram / "Resources/TelegramLibraries.json", b"\n")
edited("one prelude family, comment", sorted((telegram / "Resources/families").glob("*.loom"))[0], b"\n// probe\n")
edited("private line in LoomTelegram", telegram / "DesignGuide.swift", b"\nprivate let buildSpeedProbe = 0\n")

tools = [p for p in Path(scratch).rglob("loom-screens" + suffix) if p.is_file() and "dSYM" not in str(p) and os.access(p, os.X_OK)]
fact("tools", [str(t) for t in tools])
tool = max(tools, key=lambda p: p.stat().st_mtime).resolve()
work = Path(scratch).resolve() / "direct"; shutil.rmtree(work, ignore_errors=True)
folders = [f for f in sorted(Path("packages").glob("*/Sources/*/Loom")) if any(f.glob("*.loom"))]
catalog = telegram / "Resources/TelegramLibraries.json"

def every(label):
    total, count, slow = 0.0, 0, []
    for f in folders:
        name = f.parent.name
        start = time.monotonic()
        done = subprocess.run([tool, f.resolve(), work / name / "Loom", work / name / "cache", catalog.resolve()], capture_output=True, text=True, encoding="utf-8", errors="replace")
        spent = time.monotonic() - start; total += spent; slow.append((round(spent, 2), name))
        found = re.search(r"compiled (\d+) of", done.stdout); count += int(found[1]) if found else 0
        if done.returncode: fact("  failed", name, done.stderr[-300:])
    fact("DIRECT", label, f"{total:.2f} s in {len(folders)} folders, {count} documents compiled, slowest", sorted(slow, reverse=True)[:5])
    return total

def direct(label, prepare):
    times = []
    for n in range(runs): prepare(n); times.append(every(f"{label} {n}"))
    fact("SUMMARY direct", label, f"median {statistics.median(times):.2f} s, range {min(times):.2f}-{max(times):.2f}")

original = catalog.read_bytes()
direct("from nothing", lambda n: shutil.rmtree(work, ignore_errors=True))
direct("nothing changed", lambda n: None)
direct("catalogue whitespace", lambda n: catalog.write_bytes(original + b"\n" * (n + 1)))
catalog.write_bytes(original)
direct("tool written again, same bytes", lambda n: os.utime(tool))
