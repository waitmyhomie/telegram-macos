import os, re, shutil, subprocess, sys, time
from pathlib import Path
repo, home = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
swift, extra = sys.argv[3], sys.argv[4:]
pkg, scratch = home / "Fixture", home / "build"
loom = pkg / "Sources/Fixture/Loom"
shutil.rmtree(pkg, ignore_errors=True); (loom / "shared").mkdir(parents=True)
telegram = repo / "packages/LoomTelegram/Sources/LoomTelegram/Resources"
(pkg / "Package.swift").write_text(f'''// swift-tools-version:5.9
import PackageDescription
let package = Package(name: "Fixture", dependencies: [.package(name: "LoomTelegram", path: "{(repo / "packages/LoomTelegram").as_posix()}")],
    targets: [.target(name: "Fixture", exclude: ["Loom"], plugins: [.plugin(name: "LoomScreensPlugin", package: "LoomTelegram")])])
''')
(pkg / "Sources/Fixture/Fixture.swift").write_text("import Foundation\nlet resources = Bundle.module\n")
screen = 'title ""\nimport "./shared/outer.loom"\n\nLabel(text: outerText("%s"), role: .headline)\n'
(loom / "a.loom").write_text(screen % "a"); (loom / "b.loom").write_text(screen % "b")
(loom / "shared/outer.loom").write_text('import "./inner.loom"\nfunc outerText(value) = innerText(value)\n')
(loom / "shared/inner.loom").write_text('func innerText(value) = value + "one"\n')
bad = []

def build(expect=0):
    start = time.monotonic()
    done = subprocess.run([swift, "build", "-v", "--package-path", str(pkg), "--scratch-path", str(scratch), *extra], capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = done.stdout + done.stderr
    ran = re.findall(r"compiled (\d+) of (\d+) Loom sources", text)
    return done.returncode, round(time.monotonic() - start, 3), ran, text

def tree(folder): return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}

def tool():
    name = "loom-screens" + (".exe" if os.name == "nt" else "")
    return max((p for p in scratch.rglob(name) if p.is_file() and os.access(p, os.X_OK)), key=lambda p: p.stat().st_mtime)

def check(label):
    code, wall, ran, text = build()
    fresh = home / "fresh"; shutil.rmtree(fresh, ignore_errors=True)
    subprocess.run([str(tool()), str(loom), str(fresh / "Loom"), str(fresh / "cache"), str(telegram / "TelegramLibraries.json")], capture_output=True, check=True)
    bundles = [p for p in scratch.rglob("Loom") if p.is_dir() and re.search(r"Fixture_Fixture\.(resources|bundle)$", p.parent.as_posix())]
    expected = tree(fresh / "Loom") if (fresh / "Loom").is_dir() else {}
    for key in ("screen-examples.json",): expected[key] = expected.get(key, b"").replace(b'"target":"fresh"', b'"target":"Fixture"')
    verdicts = []
    for b in bundles:
        got = tree(b); wrong = sorted(k for k in set(got) | set(expected) if got.get(k) != expected.get(k))
        verdicts.append("same as clean" if not wrong else "WRONG " + ", ".join(wrong)[:300])
    ok = code == 0 and verdicts and all(v == "same as clean" for v in verdicts)
    if not ok: bad.append(label)
    print("FACT", "ok  " if ok else "BAD ", f"{label:44}", f"exit {code} {wall:6} s, plugin {ran}", verdicts, flush=True)
    if code: print(text[-2500:])

def step(label, path, data):
    old = path.read_bytes() if path.exists() else None
    if data is None: path.unlink()
    else: path.write_bytes(data)
    check(label)
    if old is None: path.unlink()
    else: path.write_bytes(old)
    check(label + ", undone")

for n in range(3): code, wall, ran, text = build(); print("FACT warm", code, wall, ran, flush=True)
if code: print(text[-5000:]); sys.exit(1)
for n in range(3): check(f"nothing changed {n}")
for n in range(3): step("one screen edited", loom / "a.loom", (screen % "z").encode())
step("a screen added", loom / "c.loom", (screen % "c").encode())
step("a screen removed", loom / "b.loom", None)
for n in range(3): step("nested import edited", loom / "shared/inner.loom", b'func innerText(value) = value + "two"\n')
family = sorted((telegram / "families").glob("*.loom"))[0]
step("prelude core edited", telegram / "prelude.loom", (telegram / "prelude.loom").read_bytes() + b"\n// probe\n")
step("prelude family edited", family, family.read_bytes() + b"\n// probe\n")
step("catalogue edited", telegram / "TelegramLibraries.json", (telegram / "TelegramLibraries.json").read_bytes() + b"\n")
inner = loom / "shared/inner.loom"; saved = inner.read_bytes(); inner.unlink()
code, wall, ran, text = build(); print("FACT", "ok  " if code else "BAD ", "required import removed: exit", code, wall, "s")
if not code: bad.append("required import removed")
inner.write_bytes(saved); check("required import back")
print("FACT RESULT", bad or "all steps match a clean build"); sys.exit(bool(bad))
