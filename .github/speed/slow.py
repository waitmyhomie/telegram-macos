import collections, re, sys
from pathlib import Path
text = re.sub(r"\x1b\[[0-9;]*m", "", Path(sys.argv[1]).read_text("utf-8", "replace"))
found = {}
for file, line, what, took in re.findall(r"([^\s:][^\n:]*(?::[\\/][^\n:]*)?\.swift):(\d+):\d+: warning: ([^\n]*?) took (\d+)ms to type-check", text):
    key = (file.replace("\\", "/").split("/packages/")[-1], int(line), what)
    found[key] = max(found.get(key, 0), int(took))
print("FACT", len(found), "slow places")
for (file, line, what), took in sorted(found.items(), key=lambda i: -i[1])[:120]: print("FACT SLOW", took, f"{file}:{line}", what[:90])
files = collections.Counter()
for (file, line, what), took in found.items():
    if not what.startswith("expression"): files[file] += took
for file, took in files.most_common(40): print("FACT FILE", took, file)
