import json
import runpy
import shutil
import subprocess
import sys
import time
from pathlib import Path

script = Path(sys.argv.pop(1)).resolve()
sys.path.insert(0, str(script.parent))
events = []
run = subprocess.run
copy = shutil.copyfile


def command(*args, **kwargs):
    argv = args[0] if args else kwargs["args"]
    start = time.perf_counter()
    try:
        return run(*args, **kwargs)
    finally:
        events.append(dict(start=start, end=time.perf_counter(), command=argv))


def transfer(src, dst, **kwargs):
    start = time.perf_counter()
    result = copy(src, dst, **kwargs)
    events.append(dict(start=start, end=time.perf_counter(), copy=str(src), destination=str(dst), size=Path(dst).stat().st_size))
    return result


subprocess.run = command
shutil.copyfile = transfer
try:
    sys.argv[0] = str(script)
    runpy.run_path(str(script), run_name="__main__")
finally:
    Path("D:/logs/current.audit").write_text(json.dumps(events, default=str))
