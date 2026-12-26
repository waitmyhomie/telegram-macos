import glob, json, os, shutil, subprocess, sys, time
from threading import Event, Thread
here = os.getcwd().replace('\\', '/')
app = sys.argv[1]
W = lambda n: ['--wait', str(n)]
C = lambda x, y, n=3: ['--hover', f'{x},{y}', *W(1), '--click', f'{x},{y}', *W(n)]


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,width,height,duration,nb_frames:stream_side_data=rotation', '-of', 'json', path], capture_output=True, text=True)
    return ' '.join(r.stdout.split())[:600] + r.stderr[:200]


def watch(temp, stop, seen):
    start = None
    while not stop.wait(0.1):
        for path in glob.glob(temp + '/edited_video*'):
            try:
                size = os.stat(path).st_size
            except OSError:
                continue
            start = start or time.time()
            if not seen or seen[-1][1:] != (os.path.basename(path)[13:17], size):
                seen.append((round(time.time() - start, 1), os.path.basename(path)[13:17], size))


def busy():
    r = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-Process Telegram,Media* -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + '=' + [Math]::Round($_.CPU,1) }"], capture_output=True, text=True)
    return ' '.join(r.stdout.split())


def look(name, film, *steps):
    root, temp = f'{here}/roots/{name}', f'{here}/temp/{name}'
    os.makedirs(temp)
    env = dict(os.environ, TEMP=temp.replace('/', '\\'), TMP=temp.replace('/', '\\'), TMPDIR=temp)
    cmd = [app, '--root', root, '--sample', here + '/media', '--day', '--size', '1100x800', '--open', 'chat.screen', '--peer', '7770002' if film else '7770001', '--wait', '6',
           *(['--key', 'ctrl-v', *W(5), *W(10)] if film else W(6)), *steps, *W(2), *W(2), '--shot', f'{here}/shots/{name}.png', '--tree', f'{here}/shots/{name}.json']
    if film: subprocess.run(['powershell', '-NoProfile', '-Command', f"Set-Clipboard -Path '{os.path.abspath('media/' + film)}'"], check=True)
    stop, seen, loads = Event(), [], []
    thread = Thread(target=watch, args=(temp, stop, seen))
    thread.start()
    with open(f'{here}/shots/{name}.log', 'w+', encoding='utf8', errors='replace') as out:
        p, began = subprocess.Popen(cmd, env=env, stdout=out, stderr=out), time.time()
        while p.poll() is None and time.time() - began < 240:
            time.sleep(5)
            if seen and len(loads) < 14:
                loads.append(busy())
        code = hex(p.poll() & 0xffffffff) if p.poll() is not None else 'timeout'
        p.kill()
        out.seek(0)
        log = out.read()
    stop.set()
    thread.join()
    print(f'FACT === {name} exit {code}')
    print('FACT    growth', seen[:120])
    for l in loads: print('FACT    cpu', l)
    for line in [l for l in log.splitlines() if l.strip() and 'no such table' not in l][-10:]:
        print('FACT    log', line[:260])
    for base in (temp, root):
        for folder, _, files in os.walk(base):
            for f in files:
                path = os.path.join(folder, f)
                size = os.path.getsize(path)
                with open(path, 'rb') as h:
                    head = h.read(12)
                if head[4:8] == b'ftyp' or f.startswith('edited_video'):
                    print('FACT    film', os.path.relpath(path, here).replace('\\', '/')[-110:], size, probe(path))
                    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-frames:v', '1', f'{here}/shots/{name}-frame.png'])
                    if f.startswith('edited_video') or 'media' in folder:
                        shutil.copy(path, f'{here}/shots/{name}-{len(os.listdir("shots"))}.mp4')
    try:
        tree = json.load(open(f'shots/{name}.json', encoding='utf8'))
        print('FACT    texts', [str(e['text'])[:30] for e in tree if e.get('text')][-25:])
    except Exception as e:
        print('FACT    no tree', repr(e))
    sys.stdout.flush()


os.makedirs('shots', exist_ok=True)
edit = ['--hover', '550,403', *W(2)] + C(663, 463, 12)
trim = ['--mouse-down', '907,662', '--mouse-drag', '800,662', '--mouse-drag', '700,662', '--mouse-up', '700,662', *W(4)]
trim_start = ['--mouse-down', '193,662', '--mouse-drag', '300,662', '--mouse-drag', '430,662', '--mouse-up', '430,662', *W(4)]
mute, done, send = C(210, 612), C(750, 722, 12), C(678, 516, 15)
def spot(name, id, across=0.5):
    left = top = 0
    found = None
    for e in json.load(open(f'shots/{name}.json', encoding='utf8')):
        if e.get('id') == 'modal.container':
            left, top = e['frame'][:2]
        elif e.get('id') == id and e.get('frame'):
            x, y, w, h = e['frame']
            found = (round(left + x + w * across), round(top + y + h / 2))
    print('FACT    spot', name, id, found, flush=True)
    return found


def run(name, *steps):
    try:
        look(name, 'video.mp4', *edit, *steps)
        return True
    except Exception as e:
        print('FACT', name, repr(e)[:300], flush=True)


tools, paint, quality, finish = C(575, 724, 8), C(525, 724, 8), C(625, 724, 4), [*C(750, 722, 45), *W(45)]
run('tools-open', *tools)
run('paint-open', *paint)
run('quality-open', *quality)
run('quality-key', *quality, '--key', 'down', *W(1), '--key', 'down', *W(1), '--key', 'return', *W(4), *finish)
at, ok = spot('tools-open', 'slider.saturation', 0.06), spot('tools-open', 'done')
if at and ok:
    run('tools-done', *tools, *C(*at, 4), *C(*ok, 6), *finish)
stroke = ['--mouse-down', '300,250', '--mouse-drag', '450,300', '--mouse-drag', '650,420', '--mouse-up', '650,420', *W(3)]
ok = spot('paint-open', 'done')
if ok:
    run('paint-done', *paint, *stroke, *C(*ok, 6), *finish)
