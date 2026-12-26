import json
import re
from collections import Counter


def summarize(path):
    events = json.loads(path.read_text(encoding="utf-8-sig"))
    tasks = [e for e in events if e.get("cat") == "build" and e.get("ph") == "X"]
    if not tasks:
        raise ValueError("No build tasks")
    files, modules, links, actions = set(), set(), [], Counter()
    for task in tasks:
        name, args = task["name"], task["args"]
        if args["result"] != "success":
            raise ValueError(name)
        actions[name.split(" ", 1)[0]] += 1
        if name.startswith("Compiling ") and ".swift" in name:
            owner = re.search(r"'Compile ([^'\n]+?) \([^)]+\)'", args.get("backtrace", ""))
            if not owner or not name.endswith(".swift"):
                raise ValueError(name)
            files.update((owner[1], f) for f in re.split(r"(?<=\.swift), ", name[10:]))
        if name.startswith("Emitting module for "):
            modules.add(name.removeprefix("Emitting module for "))
        if name.startswith("Link "):
            links.append(name)
    return dict(files=sorted(files), modules=sorted(modules), links=links, actions=actions)
