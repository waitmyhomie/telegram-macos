import json
import runpy
import sys
import time
from pathlib import Path

script = Path(sys.argv.pop(1)).resolve()
sys.path.insert(0, str(script.parent))
events = []


def collect(event, args):
    if event == "shutil.copyfile":
        events.append([time.perf_counter(), "copy", str(args[0]), str(args[1])])
    elif event == "subprocess.Popen":
        events.append([time.perf_counter(), "command", str(args[0])])


sys.addaudithook(collect)
try:
    sys.argv[0] = str(script)
    runpy.run_path(str(script), run_name="__main__")
finally:
    Path("D:/logs/current.audit").write_text(json.dumps(events))
