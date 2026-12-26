import re
import sys
from pathlib import Path

warning = re.compile(r"^(.+?):(\d+):(\d+): warning: (.+?) took (\d+)ms to type-check")

def collect(lines):
    found = {}
    for line in lines:
        match = warning.match(re.sub(r"\x1b\[[0-9;]*m", "", line.strip()))
        if not match:
            continue
        path, row, col, description, ms = match.groups()
        path = re.sub(r"^(?:[A-Za-z]:)?/d/t/|^[A-Za-z]:/t/", "", path.replace("\\", "/"))
        kind = "EXPRESSION" if description.startswith("expression") else "BODY"
        if not path.endswith(".swift"):
            kind = "GENERATED_" + kind
        key = (kind, path, int(row), int(col), description)
        found[key] = max(found.get(key, 0), int(ms))
    return found

if __name__ == "__main__":
    with Path(sys.argv[1]).open(encoding="utf-8", errors="replace") as log:
        found = collect(log)
    for category in sorted({k[0] for k in found}):
        rows = [(ms, *key[1:]) for key, ms in found.items() if key[0] == category]
        print("FACT COUNT", category, len(rows))
        for ms, path, row, col, description in sorted(rows, reverse=True):
            print("FACT", category, ms, f"{path}:{row}:{col}", description)
